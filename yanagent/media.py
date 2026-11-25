"""附件导入、文本提取、图片校验及独立语音服务，不复用聊天供应商密钥。"""

import base64
import hashlib
import hmac
import io
import json
import os
import re
import time
import uuid
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlencode

from yanagent.workspace_paths import make_directories, locked_path, WorkspaceError, within
from yanagent.errors import RequestValidationError
from yanagent.network import SafeHttp
from yanagent.content_blocks import validate_blocks
from yanagent.tools.manager import ToolHandlerError


class MediaService:
    """按完整身份、会话和工作区快照保存本应用导入的附件。"""

    def __init__(self, workspaces, config_store, *, http=None):
        """附件存于应用数据目录，不接受客户端任意绝对路径。"""
        self.workspaces, self.config_store = workspaces, config_store
        self.base = workspaces.base / 'attachments'
        self.http = http or SafeHttp(timeout=25)

    def directory(self, session):
        """会话名只参与哈希，不直接组成磁盘路径。"""
        if type(session) is not str or not session.strip() or len(session) > 256:
            raise RequestValidationError(reason='invalid', field='session_id')
        return self.base / hashlib.sha256(session.encode()).hexdigest()[:32]

    def import_data(self, session, name, data, mime=''):
        """导入有限字节，先验证文件格式，再独占保存正文和描述。"""
        if type(name) is not str or not name or len(name) > 200 or any(c in name for c in '\\/\r\n\x00') or type(data) is not bytes or not 0 < len(data) <= 8 * 1024 * 1024:
            raise RequestValidationError(reason='invalid', field='attachments')
        suffix = Path(name).suffix.lower()
        if suffix in {'.png', '.jpg', '.jpeg', '.webp'}:
            from PIL import Image
            try:
                with Image.open(io.BytesIO(data)) as image:
                    if image.width * image.height > 16_000_000 or image.format not in {'PNG', 'JPEG', 'WEBP'}:
                        raise ValueError()
                    image.load()
                    image.thumbnail((2048, 2048))
                    buffer = io.BytesIO()
                    image.convert('RGB').save(buffer, format='JPEG', quality=90)
                    data, mime = buffer.getvalue(), 'image/jpeg'
                    block = {'type': 'image', 'mime_type': mime, 'data': base64.b64encode(data).decode()}
            except (OSError, ValueError, Image.DecompressionBombError):
                raise RequestValidationError(reason='invalid', field='attachments') from None
            kind = 'image'
        elif suffix in {'.wav', '.mp3', '.m4a', '.webm', '.ogg'}:
            mime = {'.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4', '.webm': 'audio/webm', '.ogg': 'audio/ogg'}[suffix]
            kind, block = 'audio', None
        else:
            mime, kind = 'text/plain', 'file'
            try:
                if suffix == '.pdf':
                    from pypdf import PdfReader
                    reader = PdfReader(io.BytesIO(data))
                    if reader.is_encrypted or len(reader.pages) > 50:
                        raise ValueError()
                    text = '\n'.join(page.extract_text() or '' for page in reader.pages[:10])
                    truncated = len(reader.pages) > 10
                elif suffix == '.docx':
                    with zipfile.ZipFile(io.BytesIO(data)) as archive:
                        if sum(item.file_size for item in archive.infolist()) > 8 * 1024 * 1024:
                            raise ValueError()
                        xml = archive.read('word/document.xml')
                        if b'<!DOCTYPE' in xml or b'<!ENTITY' in xml:
                            raise ValueError()
                        text = '\n'.join(node.text or '' for node in ET.fromstring(xml).iter() if node.tag.endswith('}t'))
                    truncated = False
                else:
                    if len(data) > 512 * 1024 or b'\x00' in data:
                        raise ValueError()
                    text, truncated = data.decode('utf-8'), False
                if not text.strip():
                    raise ValueError()
                block = {'type': 'file', 'name': name, 'text': text[:50000], 'truncated': truncated or len(text) > 50000}
            except Exception:
                raise RequestValidationError(reason='unsupported', field='attachments') from None
        try:
            validate_blocks([block] if block else [])
        except ValueError:
            raise RequestValidationError(reason='too_large', field='attachments') from None
        root = str(self.workspaces.root(session))
        directory = make_directories(self.directory(session))
        with locked_path(directory, directory=True):
            if len(list(directory.iterdir())) >= 128:
                raise RequestValidationError(reason='too_large', field='attachments')
        identifier = uuid.uuid4().hex
        metadata = {'id': identifier, 'name': name, 'type': kind, 'mime': mime, 'size': len(data), 'root': root, 'block': block}
        with locked_path(directory, directory=True):
            for filename, content in ((identifier + '.bin', data), (identifier + '.json', json.dumps(metadata, ensure_ascii=False).encode())):
                with open(directory / filename, 'xb') as handle:
                    handle.write(content)
        return self.public(session, metadata)

    def public(self, session, record):
        """返回附件 ID 和有时限的单文件预览地址，不暴露存储路径或图片 Base64。"""
        expires = int(time.time()) + 3600
        token = self.token(session, record['id'], expires)
        url = '/api/attachments/preview?' + urlencode({'session': session, 'id': record['id'], 'expires': expires, 'token': token})
        return {'status': 'success', 'id': record['id'], 'attachment_id': record['id'], 'name': record['name'],
                'file_path': record['id'], 'file_name': record['name'], 'file_type': 'image' if record['type'] == 'image' else 'file',
                'type': record['type'], 'mime_type': record['mime'], 'size': record['size'], 'preview_url': url, 'url': url}

    def token(self, session, identifier, expires):
        """预览凭证绑定会话、当前工作区和本进程，防止跨会话或换根复用。"""
        value = json.dumps([session, identifier, expires, str(self.workspaces.root(session))]).encode()
        return hmac.new(self.workspaces.access_token.encode(), value, hashlib.sha256).hexdigest()

    def load(self, session, identifier):
        """读取自身附件描述，文件名只接受固定长度随机 ID。"""
        if type(identifier) is not str or not re.fullmatch('[0-9a-f]{32}', identifier):
            raise WorkspaceError()
        directory = self.directory(session)
        with locked_path(directory / (identifier + '.json')) as fd:
            record = json.loads(os.read(fd, 12 * 1024 * 1024))
        if record['root'] != str(self.workspaces.root(session)):
            raise WorkspaceError()
        return record

    def preview(self, session, identifier, expires, token):
        """核验只读签名后返回已导入字节，禁止任意磁盘文件读取。"""
        if not time.time() < expires <= time.time() + 3605 or not hmac.compare_digest(token, self.token(session, identifier, expires)):
            raise WorkspaceError()
        record = self.load(session, identifier)
        with locked_path(self.directory(session) / (identifier + '.bin')) as fd:
            data = os.read(fd, 8 * 1024 * 1024 + 1)
        return record, data

    def resolve(self, session, attachments):
        """仅解析本会话已经导入的附件，客户端不能直接注入模型内容块或本地路径。"""
        if attachments in (None, []):
            return [], []
        if type(attachments) is not list or len(attachments) > 4:
            raise RequestValidationError(reason='invalid', field='attachments')
        blocks, public = [], []
        for attachment in attachments:
            if type(attachment) is not dict:
                raise WorkspaceError()
            if attachment.get('file_type') == 'workspace_ref':
                target = within(self.workspaces.root(session), attachment.get('file_path'))
                with locked_path(target) as fd:
                    data = os.read(fd, 8 * 1024 * 1024 + 1)
                attachment = self.import_data(session, target.name, data)
            record = self.load(session, attachment.get('attachment_id', attachment.get('id', attachment.get('file_path'))))
            if not record['block']:
                raise RequestValidationError(reason='unsupported', field='attachments')
            blocks.append(record['block'])
            public.append(self.public(session, record))
        try:
            validate_blocks(blocks)
        except ValueError:
            raise RequestValidationError(reason='too_large', field='attachments') from None
        return blocks, public

    async def transcribe(self, name, data):
        """向独立配置的兼容 ASR 接口发送用户录音，不使用聊天密钥。"""
        options = self.config_store.load().web_options
        if not options.get('audio_api_key') or not options.get('audio_api_base'):
            raise ToolHandlerError('请先在联网与多模态设置中配置语音接口地址和 Key。')
        if len(data) > 8 * 1024 * 1024 or not re.fullmatch(r'[\w.-]{1,100}', name):
            raise WorkspaceError()
        boundary = 'yanagent' + uuid.uuid4().hex
        body = (f'--{boundary}\r\nContent-Disposition: form-data; name="model"\r\n\r\n{options.get("asr_model") or "whisper-1"}\r\n'
                f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\nContent-Type: application/octet-stream\r\n\r\n').encode() + data + f'\r\n--{boundary}--\r\n'.encode()
        response = await self.http.request(options['audio_api_base'].rstrip('/') + '/audio/transcriptions', method='POST',
            headers={'Authorization': 'Bearer ' + options['audio_api_key'], 'Content-Type': 'multipart/form-data; boundary=' + boundary}, body=body, limit=512*1024)
        if response.status != 200:
            raise ToolHandlerError(f'语音识别返回 HTTP {response.status}。')
        text = json.loads(response.body).get('text')
        if type(text) is not str or len(text) > 50000:
            raise ToolHandlerError('语音识别响应无效。')
        return {'status': 'success', 'text': text}

    async def speech(self, session, text):
        """调用独立 TTS 接口，将真实音频按附件保存并返回播放器链接。"""
        options = self.config_store.load().web_options
        if not options.get('audio_api_key') or not options.get('audio_api_base'):
            raise ToolHandlerError('请先配置语音接口地址和 Key。')
        if type(text) is not str or not 0 < len(text) <= 4000:
            raise WorkspaceError()
        response = await self.http.request(options['audio_api_base'].rstrip('/') + '/audio/speech', method='POST',
            headers={'Authorization': 'Bearer ' + options['audio_api_key'], 'Content-Type': 'application/json'},
                body=json.dumps({'model': options.get('tts_model') or 'tts-1', 'voice': options.get('tts_voice') or 'alloy', 'input': text, 'response_format': 'mp3'}).encode())
        if response.status != 200 or 'audio/' not in response.headers.get('content-type', ''):
            raise ToolHandlerError(f'语音合成未返回有效音频，HTTP {response.status}。')
        return {'status': 'success', 'audio_url': self.import_data(session, 'speech.mp3', response.body)['url']}
