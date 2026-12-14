"""产物索引与不可变字节快照：按身份、会话和授权根隔离发送、预览及下载。"""

import hashlib
import hmac
import io
import json
import logging
import os
import time
from pathlib import Path
from urllib.parse import urlencode

from yanagent.workspace_paths import WorkspaceError, WorkspacePreviewAccessError, within, locked_path, make_directories, safe_stat
from yanagent.workspaces import FILE_LOCK, TEXT_SUFFIXES, workspace_errors
from yanagent.tools.manager import ToolDefinition, ToolHandlerError
from yanagent.tools.execution_context import current_context, execution_call_id

LOGGER = logging.getLogger('yanagent.artifacts')
MAX_ARTIFACT_BYTES = 8 * 1024 * 1024
MAX_SESSION_BYTES = 128 * 1024 * 1024
KIND_GROUPS = {'web': {'html'}, 'page': {'html', 'markdown'}, 'image': {'image'},
               'media': {'audio', 'video'}, 'doc': {'markdown', 'pdf', 'office', 'text', 'csv'}, 'other': {'code', 'file'}}


def read_bytes(path):
    """经固定句柄有限读取普通文件，拒绝链接和超限内容。"""
    with locked_path(path) as fd:
        before = os.fstat(fd)
        if not 0 <= before.st_size <= MAX_ARTIFACT_BYTES:
            raise WorkspaceError()
        chunks, size = [], 0
        while True:
            chunk = os.read(fd, min(65536, MAX_ARTIFACT_BYTES + 1 - size))
            if not chunk:
                break
            chunks.append(chunk)
            size += len(chunk)
            if size > MAX_ARTIFACT_BYTES:
                raise WorkspaceError()
        after = os.fstat(fd)
        if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns) or size != after.st_size:
            raise WorkspaceError()
    return b''.join(chunks)


def file_kind(path, data):
    """根据后缀和实际内容选择安全预览，未知二进制只提供下载。"""
    suffix = path.suffix.lower()
    if suffix in {'.png', '.jpg', '.jpeg', '.webp'}:
        from PIL import Image
        try:
            with Image.open(io.BytesIO(data)) as image:
                if image.width * image.height > 16_000_000 or image.format not in {'PNG', 'JPEG', 'WEBP'}:
                    return 'file'
                image.verify()
            return 'image'
        except (OSError, ValueError, Image.DecompressionBombError):
            return 'file'
    if suffix == '.pdf' and data.startswith(b'%PDF-'):
        return 'pdf'
    if suffix in {'.docx', '.xlsx', '.pptx'}:
        return 'office'
    if suffix in {'.mp3', '.wav', '.m4a', '.ogg', '.webm', '.mp4'}:
        return 'audio' if suffix in {'.mp3', '.wav', '.m4a', '.ogg'} else 'video'
    if suffix in TEXT_SUFFIXES:
        try:
            data.decode('utf-8')
            if b'\x00' in data:
                return 'file'
        except UnicodeError:
            return 'file'
        return {'.md': 'markdown', '.markdown': 'markdown', '.html': 'html', '.csv': 'csv',
                '.txt': 'text', '.log': 'text'}.get(suffix, 'code')
    return 'file'


class ArtifactService:
    """保存产物版本及来源关联；源文件后续修改不会改变已发送的字节。"""

    def __init__(self, workspaces):
        """复用可信身份、工作区锁、SQLite 事务和桌面签名密钥。"""
        self.workspaces, self.database = workspaces, workspaces.database
        self.owner, self._lock = workspaces.owner, workspaces._lock
        scope = hashlib.sha256(json.dumps(self.owner).encode()).hexdigest()[:24]
        self.base = self.database.data_dir / 'artifacts' / scope

    def snapshot_path(self, row):
        """由数据库内的会话和散列构造快照路径，不接受客户端指定快照位置。"""
        session = hashlib.sha256(row['session_id'].encode()).hexdigest()[:32]
        return self.base / session / (row['digest'] + '.bin')

    @workspace_errors
    def record(self, session, path, *, request_id='', call_id='', source='manual', title='', expected_digest=None, turn_seq=None):
        """在根锁和文件锁内复制有限快照、登记索引及本轮来源，禁止跨会话冒用。"""
        if type(title) is not str or len(title) > 120 or any(ord(c) < 32 for c in title):
            raise WorkspaceError()
        with self.database.connection() as conn:
            owner_session = conn.execute('SELECT 1 FROM sessions WHERE user_id=? AND agent_id=? AND session_id=?', (*self.owner, session)).fetchone()
        if owner_session is None:
            raise WorkspaceError()
        root = self.workspaces.root(session)
        target = within(root, path)
        with FILE_LOCK:
            data = read_bytes(target)
            digest = hashlib.sha256(data).hexdigest()
            if expected_digest and digest != expected_digest:
                raise WorkspaceError()
            now = int(time.time() * 1000)
            with self.database.transaction(immediate=True) as conn:
                existing = conn.execute('SELECT * FROM artifacts WHERE user_id=? AND agent_id=? AND session_id=? AND root=? AND path=? AND digest=?',
                                        (*self.owner, session, str(root), str(target), digest)).fetchone()
                count, size = conn.execute('SELECT count(*),coalesce(sum(size),0) FROM artifacts WHERE user_id=? AND agent_id=? AND session_id=?', (*self.owner, session)).fetchone()
                if existing is None and (count >= 128 or size + len(data) > MAX_SESSION_BYTES):
                    raise WorkspaceError()
                snapshot = self.snapshot_path({'session_id': session, 'digest': digest})
                make_directories(snapshot.parent)
                with locked_path(snapshot.parent, directory=True) as parent_fd:
                    if os.path.lexists(snapshot):
                        if hashlib.sha256(read_bytes(snapshot)).hexdigest() != digest:
                            raise WorkspaceError()
                    else:
                        # 同时约束磁盘快照，崩溃留下的未索引文件也计入配额。
                        snapshots = list(snapshot.parent.iterdir())
                        if len(snapshots) >= 128 or sum(safe_stat(item).st_size for item in snapshots) + len(data) > MAX_SESSION_BYTES:
                            raise WorkspaceError()
                        created = False
                        try:
                            fd = os.open(snapshot if os.name == 'nt' else snapshot.name,
                                         os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_BINARY', 0), 0o600,
                                         **({} if os.name == 'nt' else {'dir_fd': parent_fd}))
                            created = True
                            with os.fdopen(fd, 'wb') as handle:
                                handle.write(data)
                                handle.flush()
                                os.fsync(handle.fileno())
                        except BaseException:
                            if created:
                                os.unlink(snapshot if os.name == 'nt' else snapshot.name,
                                          **({} if os.name == 'nt' else {'dir_fd': parent_fd}))
                            raise
                if turn_seq is None and request_id:
                    row = conn.execute("SELECT sequence FROM messages WHERE user_id=? AND agent_id=? AND session_id=? AND role='user' AND json_extract(metadata_json,'$.request_id')=? ORDER BY sequence LIMIT 1",
                                       (*self.owner, session, request_id)).fetchone()
                    turn_seq = row['sequence'] if row else None
                if turn_seq is not None:
                    if type(turn_seq) is not int or conn.execute("SELECT 1 FROM messages WHERE user_id=? AND agent_id=? AND session_id=? AND sequence=? AND role='user'", (*self.owner, session, turn_seq)).fetchone() is None:
                        raise WorkspaceError()
                conn.execute('''INSERT INTO artifacts(user_id,agent_id,session_id,root,path,digest,size,kind,title,source,created_at,updated_at)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(user_id,agent_id,session_id,root,path,digest)
                    DO UPDATE SET hidden=0,updated_at=excluded.updated_at''',
                    (*self.owner, session, str(root), str(target), digest, len(data), file_kind(target, data), title, source, now, now))
                row = conn.execute('SELECT * FROM artifacts WHERE user_id=? AND agent_id=? AND session_id=? AND root=? AND path=? AND digest=?',
                                   (*self.owner, session, str(root), str(target), digest)).fetchone()
                conn.execute('INSERT OR IGNORE INTO artifact_links(artifact_id,request_id,call_id,turn_seq) VALUES(?,?,?,?)', (row['id'], request_id, call_id, turn_seq))
        LOGGER.info('[artifacts.py][ArtifactService.record] 产物快照已收录，id=%s，run=%s，字节=%d', row['id'], request_id, len(data))
        return self.payload(row)

    def signature(self, row, expires, download):
        """把单文件签名绑定身份、会话、根、版本、用途和期限。"""
        message = json.dumps([self.owner, row['session_id'], row['root'], row['id'], row['digest'], expires, download])
        return hmac.new(self.workspaces.access_token.encode(), message.encode(), hashlib.sha256).hexdigest()

    def payload(self, row):
        """生成桌面现有产物卡片需要的数据，失去根授权时不签发文件链接。"""
        path, expires = Path(row['path']), int(time.time()) + 3600
        with self.database.connection() as conn:
            session = conn.execute('SELECT title FROM sessions WHERE user_id=? AND agent_id=? AND session_id=?', (*self.owner, row['session_id'])).fetchone()
            origin = conn.execute('SELECT turn_seq FROM artifact_links WHERE artifact_id=? AND turn_seq IS NOT NULL ORDER BY turn_seq LIMIT 1', (row['id'],)).fetchone()
        try:
            exists = session is not None and str(self.workspaces.root(row['session_id'])) == row['root']
            exists = exists and safe_stat(self.snapshot_path(row)).st_size == row['size']
        except (WorkspaceError, OSError):
            exists = False
        urls = []
        for download in (False, True):
            query = {'id': row['id'], 'expires': expires, 'download': int(download), 'token': self.signature(row, expires, download)}
            urls.append('/api/artifacts/file?' + urlencode(query) if exists else '')
        return {'id': row['id'], 'abs_path': str(path), 'rel_path': str(path.relative_to(Path(row['root']))),
                'file_name': path.name, 'kind': row['kind'], 'previewable': row['kind'] not in {'file', 'office'},
                'size': row['size'], 'raw_url': urls[1], 'preview_url': urls[0], 'exists': bool(exists),
                'agent_id': self.owner[1], 'agent_name': self.owner[1], 'session_id': row['session_id'],
                'session_title': session['title'] if session else '', 'turn_seq': origin['turn_seq'] if origin else None,
                'can_jump': session is not None and origin is not None, 'title': row['title'], 'source': row['source'],
                'created_at': row['created_at'], 'updated_at': row['updated_at'], 'pinned_at': row['pinned_at']}

    @workspace_errors
    def list(self, *, scope='all', kind='', query='', path='', offset=0, limit=48):
        """只列当前可信用户/Agent 的可见索引，支持过滤、分页、置顶和名称。"""
        if scope not in {'all', '', self.owner[1]} or kind not in {'', *KIND_GROUPS} or not 1 <= limit <= 100 or not 0 <= offset <= 10000 or len(query) > 500:
            raise WorkspaceError()
        conditions, arguments = ['user_id=?', 'agent_id=?', 'hidden=0'], [*self.owner]
        if kind:
            kinds = sorted(KIND_GROUPS[kind])
            conditions.append('kind IN (' + ','.join('?' for _ in kinds) + ')')
            arguments.extend(kinds)
        if query:
            conditions.append('instr(lower(path || title),lower(?))>0')
            arguments.append(query)
        if path:
            conditions.append('path=?')
            arguments.append(path)
        with self.database.connection() as conn:
            rows = conn.execute('SELECT * FROM artifacts WHERE ' + ' AND '.join(conditions) +
                ' ORDER BY pinned_at DESC,updated_at DESC,id DESC LIMIT ? OFFSET ?', (*arguments, limit + 1, offset)).fetchall()
        return {'status': 'success', 'items': [self.payload(row) for row in rows[:limit]], 'has_more': len(rows) > limit}

    @workspace_errors
    def for_run(self, request_id, call_id=None):
        """按已持久化来源恢复流式、非流式和历史卡片；隐藏索引不删除会话产物。"""
        with self.database.connection() as conn:
            rows = conn.execute('''SELECT a.* FROM artifacts a JOIN artifact_links l ON a.id=l.artifact_id
                WHERE a.user_id=? AND a.agent_id=? AND l.request_id=? AND (? IS NULL OR l.call_id=?) ORDER BY l.rowid''',
                (*self.owner, request_id, call_id, call_id)).fetchall()
        latest = {row['path']: row for row in rows}
        return [self.payload(row) for row in latest.values()]

    @workspace_errors
    def action(self, action, identifier, value=None):
        """只修改本身份索引名称、置顶及可见性；移除不删除源文件或快照。"""
        if type(identifier) is not int or identifier < 1:
            raise WorkspaceError()
        if action == 'pin' and type(value) is bool:
            column, value = 'pinned_at', int(time.time() * 1000) if value else 0
        elif action == 'rename' and type(value) is str and len(value) <= 120 and not any(ord(c) < 32 for c in value):
            column = 'title'
        elif action == 'delete':
            column, value = 'hidden', 1
        else:
            raise WorkspaceError()
        with self.database.transaction(immediate=True) as conn:
            changed = conn.execute(f'UPDATE artifacts SET {column}=? WHERE id=? AND user_id=? AND agent_id=?', (value, identifier, *self.owner)).rowcount
        if not changed:
            raise WorkspaceError()
        return {'status': 'success', 'removed': action == 'delete', column: value}

    @workspace_errors
    def content(self, identifier, expires, token, download):
        """核验签名、当前根和快照散列，返回有限不可变内容。"""
        with self.database.connection() as conn:
            row = conn.execute('SELECT * FROM artifacts WHERE id=? AND user_id=? AND agent_id=?', (identifier, *self.owner)).fetchone()
        if row is None or not time.time() < expires <= time.time() + 3605 or not hmac.compare_digest(token, self.signature(row, expires, download)):
            raise WorkspacePreviewAccessError()
        with self.database.connection() as conn:
            if conn.execute('SELECT 1 FROM sessions WHERE user_id=? AND agent_id=? AND session_id=?', (*self.owner, row['session_id'])).fetchone() is None:
                raise WorkspacePreviewAccessError()
        if str(self.workspaces.root(row['session_id'])) != row['root']:
            raise WorkspacePreviewAccessError()
        data = read_bytes(self.snapshot_path(row))
        if len(data) != row['size'] or hashlib.sha256(data).hexdigest() != row['digest']:
            raise WorkspaceError()
        return dict(row), data

    def capture(self, name, content, context, call_id):
        """可信文件/下载工具成功后收录版本；收录失败保留文件已写入这一事实。"""
        if name not in {'write_file', 'edit_file', 'download_file'}:
            return content
        try:
            self.check_context(context)
            value = json.loads(content)
            artifact = self.record(context.session_id, value['path'], request_id=context.run_id,
                                   call_id=call_id, source=name, expected_digest=value.get('etag') or value.get('sha256'))
            value['artifact_id'] = artifact['id']
        except (WorkspaceError, OSError, ValueError, KeyError, TypeError):
            LOGGER.warning('[artifacts.py][ArtifactService.capture] 文件操作已完成但产物收录未完成，run=%s，tool=%s', context.run_id, name)
            return content
        return json.dumps(value, ensure_ascii=False)

    def check_context(self, context):
        """收录或发送前再次核对可信工具身份及执行时固定的工作区。"""
        if context is None or (context.user_id, context.agent_id) != self.owner or str(self.workspaces.root(context.session_id)) != context.workspace:
            raise WorkspaceError()

    def definition(self):
        """提供向当前聊天发送根内现有文件的工具，不向外部渠道发消息。"""
        async def send_file(arguments):
            """从已授权上下文取得身份，保存快照后返回产物编号。"""
            context = current_context()
            try:
                self.check_context(context)
                item = self.record(context.session_id, arguments['path'], request_id=context.run_id,
                                   call_id=execution_call_id.get(), source='send_file', title=arguments.get('title', ''))
            except WorkspaceError:
                raise ToolHandlerError('文件无法发送：仅支持当前工作区普通文件，单文件最多 8 MiB，且会话产物配额有限。') from None
            return json.dumps({'artifact_id': item['id'], 'file_name': item['file_name'], 'size': item['size'], 'sent_to': 'current_chat'}, ensure_ascii=False)
        return ToolDefinition('send_file', '把当前工作区已生成的文件发送为本次聊天的产物卡片，供用户预览或下载；不会发送到外部渠道。单文件最多8MiB。',
            {'type': 'object', 'properties': {'path': {'type': 'string', 'minLength': 1, 'maxLength': 4096}, 'title': {'type': 'string', 'maxLength': 120}}, 'required': ['path']},
            send_file, scope='workspace', read_only=True)
