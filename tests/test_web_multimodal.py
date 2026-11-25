"""P06-05 公网边界、搜索/浏览器、附件/语音与供应商内容块验收。"""

import asyncio
import base64
import io
import json
import os
import socket
import tempfile
import threading
import time
import unittest
import zipfile
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from PIL import Image
from app import create_server
from yanagent.chat import YanAgentApplication
from yanagent.config import AppConfig, ConfigStore, MASKED_SECRET
from yanagent.content_blocks import validate_blocks
from yanagent.context import estimate_message_tokens
from yanagent.contracts import Message, ToolCall, ModelReply, ContractValidationError
from yanagent.debug_log import _trace_value
from yanagent.errors import ConfigurationError, RequestValidationError
from yanagent.media import MediaService
from yanagent.models import FakeProvider
from yanagent.models.openai_compatible import OpenAICompatibleProvider
from yanagent.models.native import NativeProvider
from yanagent.network import SafeHttp, WebResponse, public_target
from yanagent.sessions import SessionStore, RunStore
from yanagent.storage import Database
from yanagent.tools import ToolPermissionContext, ToolConfirmationResult
from yanagent.tools.manager import ToolHandlerError
from yanagent.tools.web import WebTools
from yanagent.workspace_paths import WorkspaceError


def image_bytes():
    """生成完全人工的测试图片，不读取用户图片。"""
    buffer = io.BytesIO()
    Image.new('RGB', (32, 24), 'red').save(buffer, format='PNG')
    return buffer.getvalue()


class FixtureHttp:
    """返回本地夹具字节，保存请求用于检验凭据隔离和协议。"""

    def __init__(self, responses):
        """初始化固定响应或按 URL/请求回调。"""
        self.responses, self.calls = responses, []

    async def request(self, url, **kwargs):
        """不联网地返回响应，允许模拟时间和外层取消。"""
        self.calls.append((url, kwargs))
        return self.responses(url, kwargs) if callable(self.responses) else self.responses


class PublicNetworkTests(unittest.IsolatedAsyncioTestCase):
    """真实本机 HTTP 只通过测试注入解析器开放，生产策略继续禁止。"""

    def setUp(self):
        """创建能响应重定向/大文件/慢速流的本机夹具。"""
        self.closed = threading.Event()
        closed = self.closed
        class Handler(BaseHTTPRequestHandler):
            """为网络取消与重定向提供可观测测试端点。"""
            def log_message(self, *args):
                """静默常规访问，避免噪音。"""
            def do_GET(self):
                """按 URL 生成有限或慢速测试响应。"""
                if self.path == '/redirect':
                    self.send_response(302); self.send_header('Location', 'http://127.0.0.1/private'); self.end_headers(); return
                self.send_response(200); self.send_header('Content-Type', 'text/plain; charset=utf-8'); self.end_headers()
                try:
                    if self.path == '/slow':
                        for _ in range(30):
                            self.wfile.write(b'x'); self.wfile.flush(); time.sleep(0.03)
                    else:
                        self.wfile.write(b'x' * 2000)
                except OSError:
                    closed.set()
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        """释放本机监听和处理线程。"""
        self.server.shutdown(); self.server.server_close(); self.thread.join()

    def resolve_fixture(self, url):
        """仅 example.test 映射本机测试端口，其他仍走生产验证。"""
        parsed = urlsplit(url)
        if parsed.hostname != 'example.test':
            return public_target(url)
        return parsed, 'example.test', self.server.server_port, '127.0.0.1'

    async def test_reject_private_schemes_credentials_and_dns_mixture(self):
        """私网/映射 IPv6/凭据/非公网 DNS 均不可通过。"""
        for url in ('file:///etc/passwd', 'http://127.0.0.1/a', 'http://[::1]/', 'http://169.254.169.254/',
                    'https://user:pass@example.com/', 'http://example.com:8080/', 'http://[::ffff:127.0.0.1]/'):
            with self.subTest(url=url), self.assertRaises(ToolHandlerError):
                public_target(url)
        records = [(socket.AF_INET, socket.SOCK_STREAM, 6, '', (value, 443)) for value in ['8.8.8.8', '127.0.0.1']]
        with patch('yanagent.network.socket.getaddrinfo', return_value=records), self.assertRaises(ToolHandlerError):
            public_target('https://example.test/')

    async def test_size_limit_and_redirect_to_private_fail(self):
        """大正文和公开页面跳转私网都失败，不跟随内网地址。"""
        http = SafeHttp(resolver=self.resolve_fixture)
        with self.assertRaises(ToolHandlerError):
            await http.request('http://example.test/large', limit=100)
        with self.assertRaises(ToolHandlerError):
            await http.request('http://example.test/redirect')

    async def test_cancel_closes_real_slow_response(self):
        """取消后服务端可观察连接关闭，后台不继续读完整流。"""
        http = SafeHttp(resolver=self.resolve_fixture)
        task = asyncio.create_task(http.request('http://example.test/slow'))
        await asyncio.sleep(0.12)
        task.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await task
        self.assertTrue(await asyncio.to_thread(self.closed.wait, 2))


class WebMediaTests(unittest.IsolatedAsyncioTestCase):
    """真实附件文件和 SQLite，搜索/供应商响应使用明确夹具。"""

    def setUp(self):
        """建立临时独立应用和实际默认工具目录。"""
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.config = ConfigStore(self.root / 'config.json', environ={})
        self.config.save({'api_base': 'https://example.invalid/v1', 'api_key': 'chat-secret', 'model': 'fake', 'permission_mode': 'allow'})
        self.database = Database(data_dir=self.root / 'data', environ={})
        self.sessions = SessionStore(self.database, user_id='local', agent_id='default')
        self.app = YanAgentApplication(self.config, session_store=self.sessions,
            run_store=RunStore(self.database, user_id='local', agent_id='default'), provider_factory=lambda _: FakeProvider([ModelReply(content='附件已收到')]))
        self.media, self.web = self.app.media, self.app.web_service
        self.context = ToolPermissionContext(allowed_scopes={'workspace'}, workspace=str(self.app.workspaces.root('s')),
            user_id='local', agent_id='default', session_id='s', run_id='r', confirmation_ui_available=True)

    async def asyncTearDown(self):
        """关闭本测试浏览器再清理临时目录。"""
        await self.web.close_loop()
        self.temp.cleanup()

    async def execute(self, name, arguments, approved=True):
        """通过生产权限与上下文入口执行，不直接绕过 handler。"""
        async def confirm(request):
            """模拟明确的批准/拒绝决定。"""
            return ToolConfirmationResult(request.request_id, 'approved' if approved else 'rejected')
        return await self.app.tool_manager.execute(ToolCall(str(time.monotonic_ns()), name, arguments), permission_mode='allow', permission_context=self.context, confirmation_handler=confirm)

    async def test_search_rss_contains_sources_and_timestamp(self):
        """搜索结果保留真实来源字段，抓取时间不冒充报价时间。"""
        xml = b'<rss><channel><item><title>Gold reference</title><link>https://example.com/quote</link><description>Fixture quote</description><pubDate>sample date</pubDate></item></channel></rss>'
        self.web.http = FixtureHttp(WebResponse('https://www.bing.com/', 200, {}, xml))
        result = await self.execute('web_search', {'query': 'gold price today'})
        data = json.loads(result.content)
        self.assertEqual(data['results'][0]['url'], 'https://example.com/quote')
        self.assertIn('fetched_at', data)
        self.assertIn('不等于报价', data['notice'])
        self.assertNotIn('chat-secret', str(self.web.http.calls))

    async def test_search_tavily_uses_own_key_and_time_range(self):
        """搜索凭据独立，时间范围和结果数确实进入服务请求。"""
        self.config.save({'web_options': {'search_provider': 'tavily', 'tavily_api_key': 'search-secret'}})
        self.web.http = FixtureHttp(WebResponse('https://api.tavily.com/search', 200, {}, b'{"results":[]}'))
        result = await self.execute('web_search', {'query': 'example', 'time_range': 'week', 'limit': 2})
        self.assertFalse(result.is_error)
        _, kwargs = self.web.http.calls[0]
        self.assertEqual(kwargs['headers']['Authorization'], 'Bearer search-secret')
        self.assertEqual(json.loads(kwargs['body'])['time_range'], 'week')
        self.assertNotIn('chat-secret', str(kwargs))
        await self.execute('web_search', {'query': 'general reference'})
        self.assertNotIn('time_range', json.loads(self.web.http.calls[-1][1]['body']))

    async def test_search_failures_are_not_claimed_as_success(self):
        """无效 RSS、限流、缺独立 Key 返回工具错误。"""
        for body, status in [(b'not rss', 200), (b'<html>captcha</html>', 429), (b'<!DOCTYPE rss>', 200)]:
            self.web.http = FixtureHttp(WebResponse('https://example.com', status, {}, body))
            self.assertTrue((await self.execute('web_search', {'query': 'example'})).is_error)
        self.config.save({'web_options': {'search_provider': 'tavily'}})
        self.assertTrue((await self.execute('web_search', {'query': 'example'})).is_error)

    async def test_fetch_extracts_html_and_links_without_script(self):
        """HTML 提取正文与链接，脚本不能混进正文。"""
        self.web.http = FixtureHttp(WebResponse('https://example.com/page', 200, {'content-type': 'text/html; charset=utf-8'},
            '<title>标题</title><script>secret()</script><p>今日示例</p><a href="/source">来源</a>'.encode()))
        result = json.loads((await self.execute('web_fetch', {'url': 'https://example.com/page'})).content)
        self.assertEqual(result['title'], '标题')
        self.assertNotIn('secret()', result['content'])
        self.assertEqual(result['links'], ['https://example.com/source'])

    async def test_download_denied_then_new_file_and_no_overwrite(self):
        """下载必须批准、禁止根外和覆盖，输出包含文件散列。"""
        self.web.http = FixtureHttp(WebResponse('https://example.com/a', 200, {}, b'fixture download'))
        args = {'url': 'https://example.com/a', 'path': 'download.bin'}
        self.assertTrue((await self.execute('download_file', args, False)).is_error)
        self.assertEqual(self.web.http.calls, [])
        result = await self.execute('download_file', args)
        self.assertFalse(result.is_error, result.content)
        target = Path(self.context.workspace) / 'download.bin'
        self.assertEqual(target.read_bytes(), b'fixture download')
        self.assertTrue((await self.execute('download_file', args)).is_error)
        self.assertTrue((await self.execute('download_file', {**args, 'path': '../escape'})).is_error)
        self.assertFalse(list(target.parent.glob('.yanagent-download-*')))

    async def test_upload_text_and_docx_extract_real_content(self):
        """文本与 DOCX 导入实际文件块，正文不会被当作系统消息。"""
        text = self.media.import_data('s', 'demo.py', 'print("你好")'.encode())
        blocks, _ = self.media.resolve('s', [text])
        self.assertIn('你好', blocks[0]['text'])
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w') as archive:
            archive.writestr('word/document.xml', '<w:document xmlns:w="urn:test"><w:t>你好文档</w:t></w:document>')
        document = self.media.import_data('s', 'demo.docx', buffer.getvalue())
        self.assertEqual(self.media.resolve('s', [document])[0][0]['text'], '你好文档')

    async def test_real_pdf_text_and_empty_scanned_pdf_failure(self):
        """实际 PDF 页面能提取文字；空白/无文字 PDF 明确不假装识别。"""
        from pypdf import PdfWriter
        from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
        writer = PdfWriter(); page = writer.add_blank_page(width=200, height=200)
        font = DictionaryObject({NameObject('/Type'): NameObject('/Font'), NameObject('/Subtype'): NameObject('/Type1'), NameObject('/BaseFont'): NameObject('/Helvetica')})
        page[NameObject('/Resources')] = DictionaryObject({NameObject('/Font'): DictionaryObject({NameObject('/F1'): writer._add_object(font)})})
        stream = DecodedStreamObject(); stream.set_data(b'BT /F1 12 Tf 20 100 Td (Hello PDF) Tj ET')
        page[NameObject('/Contents')] = writer._add_object(stream)
        buffer = io.BytesIO(); writer.write(buffer)
        record = self.media.import_data('s', 'hello.pdf', buffer.getvalue())
        self.assertIn('Hello PDF', self.media.resolve('s', [record])[0][0]['text'])
        writer = PdfWriter(); writer.add_blank_page(width=100, height=100); buffer = io.BytesIO(); writer.write(buffer)
        with self.assertRaises(RequestValidationError):
            self.media.import_data('s', 'scan.pdf', buffer.getvalue())

    async def test_attachment_scope_preview_tampering_and_root_change(self):
        """随机 ID 仍绑定会话/身份/工作区，签名不可换文件或过期使用。"""
        record = self.media.import_data('s', 'demo.txt', b'example')
        with self.assertRaises((WorkspaceError, OSError)):
            self.media.resolve('other', [record])
        from urllib.parse import parse_qs
        query = parse_qs(urlsplit(record['preview_url']).query)
        expires = int(query['expires'][0]); token = query['token'][0]
        self.assertEqual(self.media.preview('s', record['id'], expires, token)[1], b'example')
        with self.assertRaises(WorkspaceError):
            self.media.preview('s', record['id'], expires, 'bad')
        with self.assertRaises(WorkspaceError):
            self.media.preview('s', record['id'], 0, token)
        self.app.workspaces.create('s', 'another')
        with self.assertRaises(WorkspaceError):
            self.media.resolve('s', [record])

    async def test_image_is_validated_and_maps_to_three_protocols(self):
        """导入真实人工图片并检查 OpenAI/Claude/Gemini 出站结构。"""
        record = self.media.import_data('s', 'demo.png', image_bytes())
        blocks, _ = self.media.resolve('s', [record])
        message = Message('user', '描述图片', metadata={'content_blocks': blocks})
        config = self.config.load()
        payload = OpenAICompatibleProvider(config)._payload([message], [], False)
        self.assertTrue(payload['messages'][0]['content'][1]['image_url']['url'].startswith('data:image/jpeg;base64,'))
        for vendor in ['claude', 'gemini']:
            _, _, payload = NativeProvider(replace(config, model_provider=vendor)).request([message], [], False)
            if vendor == 'claude':
                self.assertEqual(payload['messages'][0]['content'][1]['source']['type'], 'base64')
            else:
                self.assertEqual(payload['contents'][0]['parts'][1]['inlineData']['mimeType'], 'image/jpeg')
        self.assertGreater(estimate_message_tokens(message), 4096)
        self.assertNotIn(blocks[0]['data'], str(_trace_value({'image_url': {'url': blocks[0]['data']}})))
        self.assertNotIn('token=secret', str(_trace_value({'preview_url': '/preview?token=secret'})))

    async def test_reject_fake_image_unknown_block_and_raw_client_blocks(self):
        """不接受仅后缀像图片、未知块、错误角色或客户端伪造本机路径。"""
        with self.assertRaises(RequestValidationError):
            self.media.import_data('s', 'bad.png', b'not image')
        for block in [{'type': 'unknown'}, {'type': 'image', 'mime_type': 'image/svg+xml', 'data': 'x'}]:
            with self.assertRaises(ValueError): validate_blocks([block])
        with self.assertRaises(ContractValidationError):
            Message('assistant', '', metadata={'content_blocks': [{'type': 'text', 'text': 'x'}]})
        with self.assertRaises(WorkspaceError):
            self.app.prepare_chat({'session_id': 's', 'message': 'read', 'attachments': [{'file_path': 'C:/private/file'}]})

    async def test_attachment_survives_model_input_and_history(self):
        """附件先组装到请求、再持久化，重建历史仍保留结构和可展示引用。"""
        record = self.media.import_data('s', 'demo.txt', '附件内容'.encode())
        result = await self.app.chat({'session_id': 's', 'message': '分析附件', 'attachments': [record]}, request_id='attachment-run')
        self.assertEqual(result['inline_reply'], '附件已收到')
        history = await self.sessions.complete_history('s')
        self.assertIn('附件内容', history[0].message.metadata['content_blocks'][0]['text'])
        self.assertEqual(history[0].message.metadata['attachments'][0]['file_name'], 'demo.txt')

    async def test_vision_route_selects_own_provider_credentials(self):
        """配置视觉模型时只对含图片请求选择指定供应商，不串用聊天凭据。"""
        self.config.save({'provider_configs': {'claude': {'api_base': 'https://example.invalid/v1', 'api_key': 'vision-secret'}},
                          'web_options': {'vision_provider': 'claude', 'vision_model': 'vision-model'}})
        record = self.media.import_data('s', 'demo.png', image_bytes())
        prepared = self.app.prepare_chat({'session_id': 's', 'message': '分析', 'attachments': [record]})
        self.assertEqual(prepared.config.model_provider, 'claude')
        self.assertEqual(prepared.config.api_key, 'vision-secret')
        self.assertEqual(self.app.prepare_chat({'session_id': 's', 'message': '你好'}).config.api_key, 'chat-secret')

    async def test_streaming_image_keeps_blocks_and_history(self):
        """流式路径同样携带附件快照并保存，不因只消费文字事件丢图片。"""
        from yanagent.events import ModelStreamEvent
        from yanagent.runtime import AgentRuntime
        record = self.media.import_data('s', 'example.png', image_bytes())
        fake = FakeProvider([], stream_outcomes=[[ModelStreamEvent(kind='text_delta', content='fixture'),
            ModelStreamEvent(kind='completed', reply=ModelReply(content='fixture', finish_reason='stop'))]])
        self.app.provider_factory = lambda _: fake
        runtime = AgentRuntime(self.app)
        try:
            runtime.start_stream({'session_id': 's', 'message': '', 'attachments': [record]}, request_id='image-stream')
            cursor, kinds = 0, []
            deadline = time.monotonic() + 5
            while time.monotonic() < deadline:
                batch, terminal = runtime.wait_events('image-stream', cursor, timeout=0.1)
                cursor += len(batch); kinds.extend(event.to_dict()['type'] for event in batch)
                if terminal: break
            self.assertEqual(kinds[-1], 'done')
            self.assertEqual(fake.calls[0].messages[-1].metadata['content_blocks'][0]['type'], 'image')
            self.assertEqual(fake.calls[0].messages[-1].content, '请分析附件内容。')
        finally:
            runtime.close()

    async def test_asr_tts_own_credentials_and_real_audio_bytes(self):
        """语音协议独立认证，ASR 输入真实传递，TTS 保存音频而不是虚构 URL。"""
        self.config.save({'web_options': {'audio_api_base': 'https://example.com/v1', 'audio_api_key': 'voice-secret'}})
        self.media.http = FixtureHttp(WebResponse('https://example.com', 200, {'content-type': 'application/json'}, b'{"text":"example speech"}'))
        self.assertEqual((await self.media.transcribe('sample.webm', b'example audio'))['text'], 'example speech')
        _, request = self.media.http.calls[0]
        self.assertIn(b'example audio', request['body'])
        self.assertEqual(request['headers']['Authorization'], 'Bearer voice-secret')
        self.media.http = FixtureHttp(WebResponse('https://example.com', 200, {'content-type': 'audio/mpeg'}, b'ID3audio fixture'))
        result = await self.media.speech('s', 'hello')
        self.assertIn('/api/attachments/preview?', result['audio_url'])
        self.assertNotIn('chat-secret', str(self.media.http.calls))

    async def test_missing_voice_config_fails_without_using_chat_key(self):
        """没有语音凭据时不偷偷复用聊天 Key 或发出请求。"""
        self.media.http = FixtureHttp(None)
        with self.assertRaises(ToolHandlerError): await self.media.transcribe('sample.webm', b'voice')
        with self.assertRaises(ToolHandlerError): await self.media.speech('s', 'hello')
        self.assertEqual(self.media.http.calls, [])

    async def test_workspace_reference_has_same_root_boundary(self):
        """工作区引用可导入真实文件，根外引用被拒绝。"""
        root = self.app.workspaces.root('s'); root.mkdir(parents=True)
        (root / 'reference.txt').write_text('引用内容', encoding='utf-8')
        blocks, _ = self.media.resolve('s', [{'file_type': 'workspace_ref', 'file_path': 'reference.txt'}])
        self.assertEqual(blocks[0]['text'], '引用内容')
        with self.assertRaises(WorkspaceError): self.media.resolve('s', [{'file_type': 'workspace_ref', 'file_path': '../outside'}])

    async def test_browser_reject_and_read_without_session_do_not_launch(self):
        """拒绝确认、未打开就读取均不创建浏览器资源。"""
        self.assertTrue((await self.execute('browser_session', {'url': 'https://example.test'}, False)).is_error)
        self.assertTrue((await self.execute('browser_session', {'action': 'read'})).is_error)
        self.assertTrue((await self.execute('browser_session', {'url': 'file:///C:/private.txt'})).is_error)
        self.assertEqual(self.web.browsers, {})
        self.assertEqual(self.web.expirations, {})

    async def test_config_masks_and_rejects_unknown_or_masked_secret(self):
        """配置展示与 repr 不泄露新增密钥，伪造字段和掩码不能当真实 Key。"""
        config = AppConfig(web_options={'tavily_api_key': 'search-secret', 'audio_api_key': 'voice-secret'})
        self.assertNotIn('search-secret', repr(config))
        self.assertEqual(config.to_dict()['web_options']['audio_api_key'], MASKED_SECRET)
        for options in [{'other': 'x'}, {'tavily_api_key': MASKED_SECRET}, {'search_provider': 'invalid'}]:
            with self.assertRaises(ConfigurationError): AppConfig(web_options=options)

    async def test_real_browser_javascript_cookie_isolation_and_close(self):
        """真实 Edge 渲染动态 DOM，网络由夹具代取，会话隔离并确实释放进程。"""
        if os.name != 'nt':
            self.skipTest('本机用 Edge 实测，其他平台需安装 Chromium')
        html = b'<html><title>Browser fixture</title><body><p id="x">initial</p><script>document.getElementById("x").textContent="dynamic done";document.cookie="fixture=yes";</script></body></html>'
        self.web.http = FixtureHttp(WebResponse('https://example.test/page', 200, {'content-type': 'text/html'}, html))
        result = await self.execute('browser_session', {'url': 'https://example.test/page'})
        self.assertFalse(result.is_error, result.content)
        self.assertIn('dynamic done', json.loads(result.content)['content'])
        entry = next(iter(self.web.browsers.values()))
        self.assertTrue(any(cookie['name'] == 'fixture' for cookie in await entry[2].cookies()))
        result = await self.execute('browser_session', {'action': 'close'})
        self.assertFalse(result.is_error, result.content)
        self.assertEqual(self.web.browsers, {})


class AttachmentHttpTests(unittest.TestCase):
    """用真正 HTTP 请求验证附件凭证及前端发送形状。"""

    def setUp(self):
        """建立临时服务，不调用外部模型。"""
        self.temp = tempfile.TemporaryDirectory(); self.root = Path(self.temp.name)
        self.database = Database(data_dir=self.root / 'data', environ={})
        self.server = create_server(host='127.0.0.1', port=0, config_store=ConfigStore(self.root/'config.json', environ={}), database=self.database)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True); self.thread.start()
        self.base = 'http://127.0.0.1:' + str(self.server.server_port)
        self.token = self.server.application.workspaces.access_token

    def tearDown(self):
        """关闭本机服务与 Runtime，再清理测试文件。"""
        self.server.shutdown(); self.server.server_close(); self.thread.join(); self.temp.cleanup()

    def post(self, path, payload, token=True):
        """按桌面 JSON 形状和本地凭证提交请求。"""
        request = Request(self.base+path, data=json.dumps(payload).encode(), method='POST',
            headers={'Content-Type': 'application/json', **({'X-YanAgent-Workspace': self.token} if token else {})})
        with urlopen(request) as response: return json.load(response)

    def test_json_upload_preview_and_credentials(self):
        """无凭证拒绝，真实 JSON 导入后签名预览可读取原字节。"""
        args = {'session_id': 's', 'name': 'hello.txt', 'data': base64.b64encode('你好附件'.encode()).decode()}
        with self.assertRaises(HTTPError) as error: self.post('/api/attachments', args, token=False)
        self.assertEqual(error.exception.code, 403)
        result = self.post('/api/attachments', args)
        self.assertEqual(result['file_name'], 'hello.txt')
        with urlopen(self.base + result['preview_url']) as response:
            self.assertEqual(response.read().decode(), '你好附件')
            self.assertEqual(response.headers['X-Content-Type-Options'], 'nosniff')

    def test_network_config_keeps_masked_keys_without_exposing_them(self):
        """设置页完整保存可往返，掩码不会覆盖密钥。"""
        result = self.post('/api/web/config', {'options': {'tavily_api_key': 'secret-example', 'search_provider': 'tavily'}})
        self.assertEqual(result['options']['tavily_api_key'], MASKED_SECRET)
        self.post('/api/web/config', {'options': {'tavily_api_key': MASKED_SECRET, 'search_provider': 'bing'}})
        self.assertEqual(self.server.application.load_config().web_options['tavily_api_key'], 'secret-example')

    def test_upload_image_and_missing_voice_config_http(self):
        """真实图片上传使用与前端一致 JSON，未配置语音给出可操作错误。"""
        record = self.post('/api/attachments', {'session_id': 's', 'name': 'demo.png', 'data': base64.b64encode(image_bytes()).decode()})
        with urlopen(self.base+record['preview_url']) as response:
            self.assertEqual(response.headers['Content-Type'], 'image/jpeg')
            self.assertTrue(response.read().startswith(b'\xff\xd8'))
        with self.assertRaises(HTTPError) as error:
            self.post('/api/voice/asr', {'name': 'recording.webm', 'data': base64.b64encode(b'example').decode()})
        self.assertIn('Key', json.load(error.exception)['message'])


if __name__ == '__main__':
    unittest.main()
