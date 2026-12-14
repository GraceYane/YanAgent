"""YanAgent 本地 HTTP 服务：连接桌面端、常驻运行时与 SSE 流。"""

from __future__ import annotations

import json
import base64
import binascii
import logging
import signal
import uuid
import hmac
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, cast
from urllib.parse import parse_qs, unquote, urlparse, quote

from yanagent.chat import ProviderFactory, YanAgentApplication, ensure_application_ready
from yanagent.config import ConfigStore
from yanagent.debug_log import configure_yan_debug_logging
from yanagent.errors import (
    AgentError, AuthenticationError, ConfigurationError, InvalidRequestError,
    MessageNotFoundError, MultipleToolCallsUnsupportedError,
    ModelConnectionError, ModelNotFoundError, ModelRefusalError, ModelResponseError,
    ModelServerError, ModelTimeoutError, PermissionDeniedError, RateLimitError,
    RequestValidationError, RunAlreadyExistsError, SessionAlreadyExistsError,
    SessionNotFoundError,
    SessionStorageError, SessionValidationError, UnexpectedToolCallError,
    RunRecoveryError, RecoveryAcknowledgementRequiredError,
)
from yanagent.runtime import AgentBridge
from yanagent.sessions import DesktopSessionService, RunStore, SessionStore
from yanagent.storage import Database
from yanagent.workspace_paths import WorkspaceError, WorkspaceAccessError
from yanagent.workspaces import WorkspaceBusyError


LOGGER = logging.getLogger("yanagent.http")
MAX_REQUEST_BYTES = 1 * 1024 * 1024


def health_payload() -> dict[str, str]:
    """返回进程和当前运行能力状态，不探测外部模型网络。"""
    return {
        "status": "ok", "name": "YanAgent", "edition": "core-runtime-learning",
        "agent_runtime": "streaming_chat",
    }


def empty_sessions_payload() -> dict[str, Any]:
    """为未注入数据库的离线测试模式返回空会话分页结构。"""
    return {
        "status": "success", "sessions": [], "total": 0, "page": 1,
        "page_size": 50, "has_more": False, "group_mode": "time", "project_order": [],
    }


def _http_status(error: AgentError) -> HTTPStatus:
    """将内部稳定错误类型映射为 HTTP 状态，正文仍使用统一错误对象。"""
    if isinstance(error, WorkspaceBusyError):
        return HTTPStatus.CONFLICT
    if isinstance(error, WorkspaceError):
        return HTTPStatus.BAD_REQUEST
    if isinstance(error, (
        RequestValidationError, ConfigurationError, InvalidRequestError, SessionValidationError,
    )):
        return HTTPStatus.BAD_REQUEST
    if isinstance(error, AuthenticationError):
        return HTTPStatus.UNAUTHORIZED
    if isinstance(error, PermissionDeniedError):
        return HTTPStatus.FORBIDDEN
    if isinstance(error, (ModelNotFoundError, MessageNotFoundError, SessionNotFoundError)):
        return HTTPStatus.NOT_FOUND
    if isinstance(error, (RunAlreadyExistsError, SessionAlreadyExistsError,
                          RunRecoveryError, RecoveryAcknowledgementRequiredError)):
        return HTTPStatus.CONFLICT
    if isinstance(error, RateLimitError):
        return HTTPStatus.TOO_MANY_REQUESTS
    if isinstance(error, ModelTimeoutError):
        return HTTPStatus.GATEWAY_TIMEOUT
    if isinstance(error, ModelRefusalError):
        return HTTPStatus.UNPROCESSABLE_ENTITY
    if isinstance(error, (
        ModelConnectionError, ModelResponseError, ModelServerError,
        MultipleToolCallsUnsupportedError, UnexpectedToolCallError,
    )):
        return HTTPStatus.BAD_GATEWAY
    if isinstance(error, SessionStorageError):
        return HTTPStatus.INTERNAL_SERVER_ERROR
    return HTTPStatus.INTERNAL_SERVER_ERROR


class YanAgentHTTPServer(ThreadingHTTPServer):
    """携带共享应用服务的线程 HTTP Server；每个请求仍由独立线程处理。"""

    daemon_threads = True

    def __init__(
        self, server_address: tuple[str, int], application: YanAgentApplication,
        database: Database | None = None,
    ) -> None:
        """保存应用和数据库服务，并启动唯一常驻异步运行环境。"""
        self.application = application
        self.database = database
        self.session_service = (
            DesktopSessionService(
                application.session_store,
                run_store=application.run_store,
            )
            if application.session_store is not None
            else None
        )
        self.recovered_runs = application.recover_runs_on_startup()
        LOGGER.info(
            "[app.py][YanAgentHTTPServer.__init__] 启动 Run 恢复完成，中断数量=%d",
            self.recovered_runs,
        )
        super().__init__(server_address, YanAgentHandler)
        self.bridge = AgentBridge(application)

    @property
    def runtime(self) -> AgentBridge:
        """兼容旧 HTTP 路由属性名，实际统一指向 AgentBridge。"""
        return self.bridge

    def server_close(self) -> None:
        """关闭监听套接字前幂等停止异步运行环境及其中的活动任务。"""
        if hasattr(self, "bridge"):
            self.bridge.close()
        super().server_close()


class YanAgentHandler(BaseHTTPRequestHandler):
    """实现桌面端当前所需的 JSON 接口及普通聊天错误边界。"""

    server_version = "YanAgent/0.1"

    def _workspace(self):
        """文件接口只接受桌面主进程取得的凭证，不能由任意网页跨域读盘。"""
        service = self.application.workspaces
        token = self.headers.get('X-YanAgent-Workspace', '')
        if service is None or not hmac.compare_digest(token, service.access_token):
            raise WorkspaceAccessError()
        return service

    def _artifacts_get(self, path, parsed):
        """处理桌面索引和单文件签名下载，文件字节不走任意本机路径接口。"""
        if path not in {'/api/artifacts', '/api/artifacts/file'}:
            return False
        service = self.application.artifacts
        if service is None:
            raise WorkspaceError()
        query = parse_qs(parsed.query, keep_blank_values=True)
        self._validate_agent(self._query_text(query, 'agent_id', allow_empty=True))
        if path == '/api/artifacts':
            self._workspace()
            self._json(service.list(scope=self._query_text(query, 'scope', allow_empty=True) or 'all',
                kind=self._query_text(query, 'kind', allow_empty=True) or '', query=self._query_text(query, 'q', allow_empty=True) or '',
                path=self._query_text(query, 'path', maximum=4096, allow_empty=True) or '',
                offset=self._query_int(query, 'offset', default=0, minimum=0), limit=self._query_int(query, 'limit', default=48, minimum=1)))
            return True
        download = self._query_int(query, 'download', default=0, minimum=0)
        if download not in {0, 1}:
            raise WorkspaceError()
        row, body = service.content(self._query_int(query, 'id', minimum=1),
            self._query_int(query, 'expires', minimum=0) or 0, self._query_text(query, 'token') or '', bool(download))
        suffix = row['path'].rsplit('.', 1)[-1].lower()
        mime = {'image': {'png': 'image/png', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'webp': 'image/webp'}.get(suffix, 'application/octet-stream'),
                'pdf': 'application/pdf', 'html': 'text/html; charset=utf-8', 'audio': {'mp3': 'audio/mpeg', 'wav': 'audio/wav', 'ogg': 'audio/ogg', 'm4a': 'audio/mp4'}.get(suffix, 'application/octet-stream'),
                'video': 'video/webm' if suffix == 'webm' else 'video/mp4', 'code': 'text/plain; charset=utf-8',
                'text': 'text/plain; charset=utf-8', 'markdown': 'text/plain; charset=utf-8', 'csv': 'text/plain; charset=utf-8'}.get(row['kind'], 'application/octet-stream')
        if row['kind'] == 'image':
            mime = 'image/png' if body.startswith(b'\x89PNG') else 'image/jpeg' if body.startswith(b'\xff\xd8') else 'image/webp'
        self.send_response(HTTPStatus.OK)
        self.send_header('Content-Type', 'application/octet-stream' if download else mime)
        self.send_header('Content-Length', str(len(body)))
        disposition = 'attachment' if download or row['kind'] in {'file', 'office'} else 'inline'
        filename = row['path'].replace('\\', '/').rsplit('/', 1)[-1]
        self.send_header('Content-Disposition', f"{disposition}; filename*=UTF-8''{quote(filename, safe='')}")
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "sandbox; default-src 'none'; style-src 'unsafe-inline'; img-src data:")
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(body)
        return True

    def _artifacts_post(self, path, payload):
        """按白名单维护产物元数据，移除仅影响列表，不删除磁盘文件。"""
        actions = {'/api/artifacts/add': {'path', 'session_id', 'turn_seq'}, '/api/artifacts/pin': {'id', 'pinned'},
                   '/api/artifacts/rename': {'id', 'title'}, '/api/artifacts/delete': {'id'}}
        if path not in actions:
            return False
        self._workspace()
        self._validate_agent(payload.get('agent_id'))
        if set(payload) - actions[path] - {'agent_id'} or self.application.artifacts is None:
            raise WorkspaceError()
        service = self.application.artifacts
        if path.endswith('/add'):
            item = service.record(payload.get('session_id'), payload.get('path'), turn_seq=payload.get('turn_seq'))
            self._json({'status': 'success', 'item': item})
        else:
            action = path.rsplit('/', 1)[-1]
            self._json(service.action(action, payload.get('id'), payload.get('pinned') if action == 'pin' else payload.get('title')))
        return True

    def _workspace_get(self, path, parsed):
        """处理项目选择器、文件树、有限搜索及只读文本预览。"""
        if path == '/api/web/config':
            self._workspace()
            self._json({'status': 'success', 'options': self.application.load_config().to_dict()['web_options']})
            return True
        if path == '/api/attachments/preview':
            query = parse_qs(parsed.query, keep_blank_values=True)
            if self.application.media is None:
                raise WorkspaceError()
            try:
                with self.application.workspaces._lock:
                    record, body = self.application.media.preview(self._query_text(query, 'session', required=True),
                        self._query_text(query, 'id', required=True), self._query_int(query, 'expires', minimum=0) or 0,
                        self._query_text(query, 'token') or '')
            except (ValueError, OSError, KeyError):
                raise WorkspaceError() from None
            self.send_response(HTTPStatus.OK)
            self.send_header('Content-Type', record['mime'] if record['type'] in {'image', 'audio'} else 'application/octet-stream')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Security-Policy', "sandbox; default-src 'none'")
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(body)
            return True
        if path == '/api/workspace/access':
            if self.headers.get('Origin') is not None or self.headers.get('Sec-Fetch-Site') is not None or self.application.workspaces is None:
                raise WorkspaceAccessError()
            self._json({'token': self.application.workspaces.access_token})
            return True
        if not (path.startswith('/api/workspace/') or path == '/api/projects'):
            return False
        query = parse_qs(parsed.query, keep_blank_values=True)
        self._validate_agent(self._query_text(query, 'agent_id'))
        session = self._query_text(query, 'session', allow_empty=True) or ''
        value = self._query_text(query, 'path', maximum=4096, allow_empty=True) or ''
        if path == '/api/workspace/preview':
            service = self.application.workspaces
            expires = self._query_int(query, 'expires', minimum=0)
            token = self._query_text(query, 'token') or ''
            if service is None:
                raise WorkspaceAccessError()
            result = service.preview(session, value, expires, token)
            body = result['content'].encode('utf-8')
            self.send_response(HTTPStatus.OK)
            self.send_header('Content-Type', 'text/plain; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Security-Policy', "sandbox; default-src 'none'")
            self.send_header('Referrer-Policy', 'no-referrer')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-YanAgent-Preview-Limited', '1' if result['truncated'] or result['lossy'] else '0')
            self.send_header('Access-Control-Expose-Headers', 'X-YanAgent-Preview-Limited')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(body)
            return True
        service = self._workspace()
        if path == '/api/projects':
            result = service.state(session)
        elif path == '/api/workspace/tree':
            result = service.tree(session, value)
        elif path == '/api/workspace/resolve':
            result = service.resolve(session, value)
        elif path == '/api/workspace/read':
            result = service.read(session, value)
        elif path == '/api/workspace/search':
            result = service.search(session, self._query_text(query, 'q') or '', self._query_int(query, 'limit', default=30, minimum=1))
        else:
            raise WorkspaceError()
        self._json(result)
        return True

    def _media_post(self, path, payload):
        """处理经桌面授权的附件和语音，配置密钥只在后端保存。"""
        from yanagent.tools.manager import ToolHandlerError
        from yanagent.config import MASKED_SECRET
        service = self.application.media
        self._validate_agent(payload.get('agent_id'))
        allowed = {'/api/web/config': {'options'}, '/api/voice/tts': {'session_id', 'text'},
                   '/api/voice/asr': {'name', 'data'}, '/api/attachments': {'session_id', 'name', 'data', 'mime'}}[path] | {'agent_id'}
        if set(payload) - allowed:
            raise RequestValidationError(reason='unknown_field', field='body')
        try:
            if path == '/api/web/config':
                if set(payload) - {'options', 'agent_id'} or type(payload.get('options')) is not dict:
                    raise WorkspaceError()
                with self.application._config_lock:
                    options = dict(self.application.load_config().web_options)
                    options.update({key: value for key, value in payload['options'].items()
                                    if not (key in {'tavily_api_key', 'audio_api_key'} and value == MASKED_SECRET)})
                    result = self.application.config_store.save({'web_options': options})
                self._json({'status': 'success', 'options': result.to_dict()['web_options']})
                return
            if service is None:
                raise WorkspaceError()
            if path == '/api/voice/tts':
                self._json(self.runtime.execute(service.speech(payload.get('session_id') or 'voice', payload.get('text')), timeout=30))
                return
            encoded = payload.get('data')
            if type(encoded) is not str or len(encoded) > 12 * 1024 * 1024:
                raise WorkspaceError()
            data = base64.b64decode(encoded, validate=True)
            if path == '/api/voice/asr':
                self._json(self.runtime.execute(service.transcribe(payload.get('name', 'recording.webm'), data), timeout=30))
            else:
                self._json(service.import_data(payload.get('session_id'), payload.get('name'), data, payload.get('mime', '')))
        except ToolHandlerError as error:
            self._json({'status': 'error', 'message': error.public_message}, HTTPStatus.BAD_REQUEST)
        except (ValueError, OSError, KeyError, binascii.Error):
            raise RequestValidationError(reason='invalid', field='attachments') from None

    def _workspace_post(self, path, payload):
        """白名单处理手动项目关联、新建、排序及已有文本保存。"""
        if path not in {'/api/projects/select', '/api/projects/create', '/api/projects/order', '/api/workspace/write'}:
            return False
        service = self._workspace()
        self._validate_agent(payload.get('agent_id'))
        allowed = {
            '/api/projects/select': {'session', 'project_dir'}, '/api/projects/create': {'session', 'name'},
            '/api/projects/order': {'order'}, '/api/workspace/write': {'session', 'path', 'content', 'expected_mtime', 'expected_etag'},
        }[path] | {'agent_id'}
        if set(payload) - allowed:
            raise WorkspaceError()
        session = payload.get('session', '')
        if path == '/api/projects/select':
            result = service.select(session, payload.get('project_dir'))
        elif path == '/api/projects/create':
            result = service.create(session, payload.get('name'))
        elif path == '/api/projects/order':
            result = service.manage('order', order=payload.get('order'))
        else:
            result = service.write(session, payload.get('path'), payload.get('content'), payload.get('expected_mtime'), payload.get('expected_etag'))
        self._json(result)
        return True

    @property
    def application(self) -> YanAgentApplication:
        """从类型化 Server 获取共享应用层。"""
        return cast(YanAgentHTTPServer, self.server).application

    @property
    def runtime(self) -> AgentBridge:
        """获取该进程唯一的 AgentBridge 任务入口。"""
        return cast(YanAgentHTTPServer, self.server).bridge

    @property
    def session_service(self) -> DesktopSessionService | None:
        """获取桌面会话适配服务；无数据库测试模式下返回空。"""
        return cast(YanAgentHTTPServer, self.server).session_service

    def _query_text(
        self,
        query: dict[str, list[str]],
        field: str,
        *,
        required: bool = False,
        maximum: int = 256,
        allow_empty: bool = False,
    ) -> str | None:
        """读取单值查询参数；仅显式 allow_empty 的工作区根等参数可为空。"""
        values = query.get(field, [])
        if not values:
            if required:
                raise RequestValidationError(reason="missing", field=field)
            return None
        if len(values) != 1 or (not values[0] and (required or not allow_empty)) or len(values[0]) > maximum:
            raise RequestValidationError(reason="invalid", field=field)
        return values[0]

    def _query_int(
        self,
        query: dict[str, list[str]],
        field: str,
        *,
        default: int | None = None,
        minimum: int = 0,
    ) -> int | None:
        """读取十进制整数查询参数，拒绝重复值和越界值。"""
        value = self._query_text(query, field)
        if value is None:
            return default
        try:
            parsed = int(value)
        except ValueError:
            raise RequestValidationError(reason="invalid", field=field) from None
        if str(parsed) != value or parsed < minimum:
            raise RequestValidationError(reason="invalid", field=field)
        return parsed

    def _validate_agent(self, value: Any, *, field: str = "agent_id") -> None:
        """限制桌面请求只能访问当前阶段唯一的 default Agent。"""
        if value not in (None, "", "default"):
            raise RequestValidationError(reason="unsupported", field=field)

    def _session_id_from_path(self, path: str, *, suffix: str = "") -> str:
        """从会话资源路径解码标识，并拒绝空标识或多余子路径。"""
        prefix = "/api/sessions/"
        if not path.startswith(prefix) or (suffix and not path.endswith(suffix)):
            raise RequestValidationError(reason="invalid", field="session_id")
        raw = path[len(prefix):]
        if suffix:
            raw = raw[:-len(suffix)]
        value = unquote(raw)
        if not value or "/" in value:
            raise RequestValidationError(reason="invalid", field="session_id")
        return value

    def log_message(self, fmt: str, *args: object) -> None:
        """将标准库访问日志统一为包含文件和函数的中文可检索格式。"""
        # 只记方法、路由和状态；查询字符串可能包含单文件签名或登录凭证。
        status = args[1] if fmt == '"%s" %s %s' and len(args) > 1 else '<未知>'
        LOGGER.info("[app.py][YanAgentHandler.log_message] HTTP 访问：%s %s，状态=%s",
                    getattr(self, 'command', ''), urlparse(getattr(self, 'path', '')).path, status)

    def _json(self, payload: Any, status: HTTPStatus = HTTPStatus.OK) -> None:
        """发送 UTF-8 JSON 响应和本地桌面端需要的 CORS 头。"""
        body = json.dumps(payload, ensure_ascii=False, allow_nan=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-YanAgent-Workspace")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.end_headers()
        self.wfile.write(body)

    def _body(self) -> dict[str, Any]:
        """读取有大小上限的严格 JSON 对象，坏正文不再悄悄变成空对象。"""
        raw_length = self.headers.get("Content-Length", "0")
        try:
            length = int(raw_length)
        except (TypeError, ValueError):
            raise RequestValidationError(reason="invalid", field="body") from None
        maximum = 12 * 1024 * 1024 if urlparse(self.path).path in {'/api/attachments', '/api/voice/asr'} else MAX_REQUEST_BYTES
        if length < 0 or length > maximum:
            raise RequestValidationError(reason="too_large", field="body")
        try:
            raw = self.rfile.read(length) if length else b"{}"
            value = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError, RecursionError):
            raise RequestValidationError(reason="invalid_json", field="body") from None
        if type(value) is not dict:
            raise RequestValidationError(reason="invalid_json", field="body")
        return value

    def _error(self, error: AgentError, *, request_id: str | None = None) -> None:
        """返回统一失败包络；日志只记录错误码，不记录密钥、正文或上游响应。"""
        status = _http_status(error)
        LOGGER.warning(
            "[app.py][YanAgentHandler._error] 请求失败，http_status=%d，error_code=%s，request_id=%s",
            status.value, error.code, request_id or "<未分配>",
        )
        payload = {
            "status": "error", "message": error.message, "error": error.to_dict(),
            "stream": False,
        }
        if request_id is not None:
            payload["request_id"] = request_id
        self._json(payload, status)

    def _sse_headers(self) -> None:
        """发送 EventSource 需要的响应头；不缓存、不缓冲且由服务端主动关闭。"""
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache, no-transform")
        self.send_header("Connection", "close")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.close_connection = True

    def _sse_data(self, payload: dict[str, Any], *, event_id: int | None = None) -> None:
        """写出一条桌面端按 onmessage 消费的匿名 SSE JSON 事件。"""
        body = json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        prefix = f"id: {event_id}\n" if event_id is not None else ""
        self.wfile.write(f"{prefix}data: {body}\n\n".encode("utf-8"))
        self.wfile.flush()

    def _stream(self, request_id: str) -> None:
        """按 Last-Event-ID 续传已有 Run；订阅连接断开不重建任务或执行工具。"""
        last_id = self.headers.get("Last-Event-ID", "0")
        if len(last_id) > 10 or not last_id.isascii() or not last_id.isdigit():
            raise RequestValidationError(reason="invalid", field="body")
        cursor = int(last_id)
        try:
            batch = self.runtime.wait_events(request_id, cursor, timeout=0)
        except ValueError:
            raise RequestValidationError(reason="invalid", field="body") from None
        self._sse_headers()
        while True:
            if batch is None:
                self._sse_data({
                    "type": "error", "reason": "unknown_request",
                    "message": "未找到对应的运行，请重新发送消息。",
                })
                return
            events, terminal = batch
            if not events:
                self.wfile.write(b": keepalive\n\n")
                self.wfile.flush()
            for event in events:
                self._sse_data(event.to_dict(), event_id=event.sequence + 1)
                cursor = event.sequence + 1
            if terminal:
                return
            batch = self.runtime.wait_events(request_id, cursor, timeout=15.0)

    def do_OPTIONS(self) -> None:  # noqa: N802 - 标准库处理器约定的方法名
        """响应浏览器跨域预检。"""
        self._json({"status": "ok"})

    def do_GET(self) -> None:  # noqa: N802 - 标准库处理器约定的方法名
        """处理 SSE、健康、模型配置以及桌面会话和历史只读接口。"""
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            if self._artifacts_get(path, parsed):
                return
            if self._workspace_get(path, parsed):
                return
            if path == "/stream":
                values = parse_qs(parsed.query, keep_blank_values=True).get("request_id", [])
                if len(values) != 1 or not values[0] or len(values[0]) > 128:
                    raise RequestValidationError(reason="invalid", field="request_id")
                self._stream(values[0])
                return
            if path in {"/", "/api/health"}:
                self._json(health_payload())
                return
            if path == "/auth/check":
                self._json({"status": "success", "auth_required": False, "authenticated": True})
                return
            if path == "/api/agents":
                self._json({
                    "status": "success", "default_agent_id": "default",
                    "agents": [{"id": "default", "name": "YanAgent", "enabled": True}],
                    "channel_instances": [], "revision": "p01-complete",
                })
                return
            if path == "/api/sessions":
                if self.session_service is None:
                    self._json(empty_sessions_payload())
                    return
                query = parse_qs(parsed.query, keep_blank_values=True)
                self._validate_agent(self._query_text(query, "agent_id"))
                scope = self._query_text(query, "scope")
                if scope not in (None, "all"):
                    raise RequestValidationError(reason="unsupported", field="scope")
                page = self._query_int(query, "page", default=1, minimum=1)
                page_size = self._query_int(query, "page_size", default=50, minimum=1)
                self._json(self.runtime.execute(self.session_service.list_sessions(
                    page=cast(int, page), page_size=cast(int, page_size),
                )))
                return
            if path == "/api/history/user_messages":
                query = parse_qs(parsed.query, keep_blank_values=True)
                session_id = self._query_text(query, "session_id", required=True)
                self._validate_agent(self._query_text(query, "agent_id"))
                if self.session_service is None:
                    self._json({"status": "success", "messages": [], "total": 0})
                    return
                self._json(self.runtime.execute(
                    self.session_service.user_messages(cast(str, session_id))
                ))
                return
            if path == "/api/history":
                query = parse_qs(parsed.query, keep_blank_values=True)
                session_id = self._query_text(query, "session_id", required=True)
                self._validate_agent(self._query_text(query, "agent_id"))
                page = self._query_int(query, "page", default=1, minimum=1)
                page_size = self._query_int(query, "page_size", default=20, minimum=1)
                until_sequence = self._query_int(query, "until_seq", minimum=0)
                if self.session_service is None:
                    self._json({
                        "status": "success", "messages": [], "total": 0,
                        "page": cast(int, page), "page_size": cast(int, page_size),
                        "has_more": False,
                    })
                    return
                history = self.runtime.execute(self.session_service.history(
                    cast(str, session_id),
                    page=cast(int, page),
                    page_size=cast(int, page_size),
                    until_sequence=until_sequence,
                ))
                if self.application.media is not None:
                    for message in history.get('messages', []):
                        refreshed = []
                        for attachment in message.get('attachments', []):
                            try:
                                record = self.application.media.load(session_id, attachment.get('file_path', attachment.get('id')))
                                refreshed.append(self.application.media.public(session_id, record))
                            except (WorkspaceError, OSError, ValueError):
                                refreshed.append(attachment)
                        if refreshed:
                            message['attachments'] = refreshed
                if self.application.artifacts is not None:
                    for message in history.get('messages', []):
                        if message.get('role') == 'assistant' and message.get('run_id'):
                            message['artifacts'] = self.application.artifacts.for_run(message['run_id'])
                self._json(history)
                return
            if path.startswith("/api/sessions/") and path.endswith("/settings"):
                query = parse_qs(parsed.query, keep_blank_values=True)
                self._validate_agent(self._query_text(query, "agent_id"))
                session_id = self._session_id_from_path(path, suffix="/settings")
                self._json(self.runtime.execute(self.application.session_settings(session_id)))
                return
            if path.startswith("/api/sessions/") and path.endswith("/context_usage"):
                query = parse_qs(parsed.query, keep_blank_values=True)
                self._validate_agent(self._query_text(query, "agent_id"))
                session_id = self._session_id_from_path(path, suffix="/context_usage")
                self._json(self.runtime.execute(
                    self.application.context_usage(session_id),
                ))
                return
            if path.startswith("/api/sessions/") and path.endswith("/run_diagnostics"):
                query = parse_qs(parsed.query, keep_blank_values=True)
                self._validate_agent(self._query_text(query, "agent_id"))
                source_id = self._query_text(query, "request_id")
                if not source_id:
                    raise RequestValidationError(reason="missing", field="body")
                session_id = self._session_id_from_path(path, suffix="/run_diagnostics")
                self._json(self.runtime.execute(self.application.run_diagnostics(session_id, source_id)))
                return
            if path == "/api/menu":
                self._json({"status": "success", "menu": None})
                return
            if path == "/api/models":
                self._json(self.application.models_payload())
                return
            if path in {"/config", "/api/config"}:
                self._json(self.application.config_payload())
                return
            if path == "/api/tools":
                self._json(self.application.tools_payload())
                return
            if path == "/api/skills":
                self._workspace()
                query = parse_qs(parsed.query, keep_blank_values=True)
                self._validate_agent(self._query_text(query, 'agent_id', allow_empty=True))
                if set(query) - {'agent_id', 'session_id'}:
                    raise RequestValidationError(reason='unknown_field', field='query')
                session_id = self._query_text(query, 'session_id', maximum=128, allow_empty=True) or ''
                self._json(self.application.skills_payload(session_id))
                return
            if path == "/api/mcp/servers":
                self._json({"status": "success", "servers": []})
                return
            if path.startswith("/api/scheduler/runs"):
                self._json({"status": "success", "runs": []})
                return
            self._json({
                "status": "not_implemented",
                "message": f"Scaffold endpoint not implemented: GET {path}",
            }, HTTPStatus.NOT_IMPLEMENTED)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, TimeoutError):
            LOGGER.info("[app.py][YanAgentHandler.do_GET] SSE 客户端已断开，运行继续在后台执行")
        except AgentError as error:
            self._error(error)

    def do_POST(self) -> None:  # noqa: N802 - 标准库处理器约定的方法名
        """处理配置、模型、聊天、取消以及桌面标题和消息删除请求。"""
        path = urlparse(self.path).path
        request_id: str | None = None
        try:
            if path.startswith('/api/artifacts/') or path in {'/api/attachments', '/api/voice/asr', '/api/voice/tts', '/api/web/config'}:
                self._workspace()
            payload = self._body()
            if self._artifacts_post(path, payload):
                return
            if path in {'/api/attachments', '/api/voice/asr', '/api/voice/tts', '/api/web/config'}:
                self._media_post(path, payload)
                return
            if self._workspace_post(path, payload):
                return
            if path == "/message":
                request_id = f"run-{uuid.uuid4().hex}"
                LOGGER.info(
                    "[yanDebug][01-请求入口][app.py][YanAgentHandler.do_POST] "
                    "收到桌面聊天请求，request_id=%s，stream=%s；消息正文未写入日志",
                    request_id,
                    payload.get("stream") is True,
                )
                if payload.get("stream") is True:
                    self._json(self.runtime.start_stream(payload, request_id=request_id))
                else:
                    self._json(self.runtime.complete(payload, request_id=request_id))
                return
            if path.startswith("/api/sessions/") and path.endswith("/settings"):
                self._validate_agent(payload.get("agent_id"))
                session_id = self._session_id_from_path(path, suffix="/settings")
                self._json(self.runtime.execute(self.application.session_settings(session_id, payload)))
                return
            if path == "/config":
                self._json(self.application.save_config(payload))
                return
            if path == "/runs/recover":
                request_id = f"run-{uuid.uuid4().hex}"
                self._json(self.runtime.start_recovery(payload, request_id=request_id))
                return
            if path == "/api/models":
                self._json(self.application.save_model_action(payload))
                return
            if path.startswith("/api/sessions/") and path.endswith("/generate_title"):
                if self.session_service is None:
                    raise SessionStorageError()
                allowed = {"user_message", "assistant_reply", "agent_id"}
                if any(type(key) is not str or key not in allowed for key in payload):
                    raise RequestValidationError(reason="unknown_field", field="body")
                self._validate_agent(payload.get("agent_id"))
                user_message = payload.get("user_message")
                if (
                    type(user_message) is not str
                    or not user_message.strip()
                    or len(user_message) > 200_000
                ):
                    raise RequestValidationError(reason="invalid", field="user_message")
                assistant_reply = payload.get("assistant_reply")
                if assistant_reply is not None and type(assistant_reply) is not str:
                    raise RequestValidationError(reason="invalid", field="assistant_reply")
                session_id = self._session_id_from_path(path, suffix="/generate_title")
                self._json(self.runtime.execute(self.session_service.generate_title(
                    session_id, user_message,
                )))
                return
            if path.startswith("/api/sessions/") and path.endswith(("/clear_context", "/compact_context")):
                if any(type(key) is not str or key not in {"agent_id"} for key in payload):
                    raise RequestValidationError(reason="unknown_field", field="body")
                self._validate_agent(payload.get("agent_id"))
                action = "clear_context" if path.endswith("/clear_context") else "compact_context"
                session_id = self._session_id_from_path(path, suffix=f"/{action}")
                operation = getattr(self.application, action)(session_id)
                self._json(self.runtime.execute(operation, timeout=180.0))
                return
            if path == "/api/messages/delete":
                if self.session_service is None:
                    raise SessionStorageError()
                allowed = {"session_id", "user_seq", "delete_user", "cascade", "agent_id"}
                if any(type(key) is not str or key not in allowed for key in payload):
                    raise RequestValidationError(reason="unknown_field", field="body")
                self._validate_agent(payload.get("agent_id"))
                session_id = payload.get("session_id")
                user_sequence = payload.get("user_seq")
                delete_user = payload.get("delete_user", True)
                cascade = payload.get("cascade", False)
                if type(session_id) is not str or not session_id or len(session_id) > 256:
                    raise RequestValidationError(reason="invalid", field="session_id")
                if type(user_sequence) is not int or user_sequence < 0:
                    raise RequestValidationError(reason="invalid", field="user_seq")
                if type(delete_user) is not bool:
                    raise RequestValidationError(reason="invalid", field="delete_user")
                if type(cascade) is not bool:
                    raise RequestValidationError(reason="invalid", field="cascade")
                self._json(self.runtime.execute(self.session_service.delete_messages(
                    session_id,
                    user_sequence,
                    delete_user=delete_user,
                    cascade=cascade,
                )))
                return
            if path == "/poll":
                self._json({"status": "success", "has_content": False})
                return
            if path == "/tool-confirmation":
                allowed = {"confirmation_id", "run_id", "decision"}
                if any(type(key) is not str or key not in allowed for key in payload):
                    raise RequestValidationError(reason="unknown_field", field="body")
                confirmation_id = payload.get("confirmation_id")
                run_id = payload.get("run_id")
                decision = payload.get("decision")
                if type(confirmation_id) is not str or not confirmation_id:
                    raise RequestValidationError(reason="invalid", field="request_id")
                if type(run_id) is not str or not run_id:
                    raise RequestValidationError(reason="invalid", field="request_id")
                if type(decision) is not str or decision not in {"approved", "rejected"}:
                    raise RequestValidationError(reason="invalid", field="body")
                accepted = self.runtime.resolve_tool_confirmation(
                    confirmation_id=confirmation_id,
                    run_id=run_id,
                    approved=decision == "approved",
                )
                self._json({"status": "success", "accepted": accepted})
                return
            if path == "/runs/instructions":
                allowed = {"request_id", "session_id", "content"}
                if any(type(key) is not str or key not in allowed for key in payload):
                    raise RequestValidationError(reason="unknown_field", field="body")
                request_value = payload.get("request_id")
                session_value = payload.get("session_id")
                content = payload.get("content")
                if type(request_value) is not str or not request_value or len(request_value) > 128:
                    raise RequestValidationError(reason="invalid", field="request_id")
                if type(session_value) is not str or not session_value or len(session_value) > 256:
                    raise RequestValidationError(reason="invalid", field="session_id")
                if type(content) is not str or not content.strip() or len(content) > 200_000:
                    raise RequestValidationError(reason="invalid", field="message")
                queued = self.runtime.queue_instruction(
                    request_id=request_value,
                    session_id=session_value,
                    content=content,
                )
                self._json({
                    "status": "success",
                    "accepted": queued is not None,
                    **(queued or {}),
                })
                return
            if path == "/cancel":
                allowed = {"request_id", "session_id", "lang"}
                if any(type(key) is not str or key not in allowed for key in payload):
                    raise RequestValidationError(reason="unknown_field", field="body")
                request_value = payload.get("request_id")
                session_value = payload.get("session_id")
                if request_value is not None and (
                    type(request_value) is not str or not request_value or len(request_value) > 128
                ):
                    raise RequestValidationError(reason="invalid", field="request_id")
                if session_value is not None and (
                    type(session_value) is not str or not session_value or len(session_value) > 256
                ):
                    raise RequestValidationError(reason="invalid", field="session_id")
                if request_value is None and session_value is None:
                    raise RequestValidationError(reason="missing", field="request_id")
                cancellation = self.runtime.cancel_with_details(
                    request_id=request_value, session_id=session_value,
                )
                self._json({"status": "success", **cancellation})
                return
            self._json({
                "status": "not_implemented",
                "message": f"Scaffold endpoint not implemented: POST {path}",
            }, HTTPStatus.NOT_IMPLEMENTED)
        except AgentError as error:
            self._error(error, request_id=request_id)

    def do_PUT(self) -> None:  # noqa: N802 - 标准库处理器约定的方法名
        """处理桌面会话重命名和置顶状态修改。"""
        path = urlparse(self.path).path
        try:
            if path == '/api/projects/manage':
                payload = self._body()
                self._validate_agent(payload.get('agent_id'))
                if set(payload) - {'path', 'name', 'agent_id'}:
                    raise WorkspaceError()
                self._json(self._workspace().manage('rename', payload.get('path'), payload.get('name')))
                return
            if not path.startswith("/api/sessions/") or path.endswith("/generate_title"):
                self._json({
                    "status": "not_implemented",
                    "message": f"Scaffold endpoint not implemented: PUT {path}",
                }, HTTPStatus.NOT_IMPLEMENTED)
                return
            if self.session_service is None:
                raise SessionStorageError()
            payload = self._body()
            allowed = {"title", "pinned", "agent_id"}
            if any(type(key) is not str or key not in allowed for key in payload):
                raise RequestValidationError(reason="unknown_field", field="body")
            self._validate_agent(payload.get("agent_id"))
            has_title = "title" in payload
            has_pinned = "pinned" in payload
            if not has_title and not has_pinned:
                raise RequestValidationError(reason="missing", field="body")
            session_id = self._session_id_from_path(path)
            result: dict[str, Any] = {"status": "success"}
            if has_title:
                title = payload["title"]
                if type(title) is not str:
                    raise RequestValidationError(reason="invalid", field="title")
                result.update(self.runtime.execute(
                    self.session_service.rename(session_id, title)
                ))
            if has_pinned:
                pinned = payload["pinned"]
                if type(pinned) is not bool:
                    raise RequestValidationError(reason="invalid", field="pinned")
                result.update(self.runtime.execute(
                    self.session_service.set_pinned(session_id, pinned)
                ))
            self._json(result)
        except AgentError as error:
            self._error(error)

    def do_DELETE(self) -> None:  # noqa: N802 - 标准库处理器约定的方法名
        """取消会话活动运行后删除桌面会话及其全部持久化消息。"""
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            if path == '/api/projects/manage':
                payload = self._body()
                self._validate_agent(payload.get('agent_id'))
                if set(payload) - {'path', 'agent_id'}:
                    raise WorkspaceError()
                self._json(self._workspace().manage('delete', payload.get('path')))
                return
            if not path.startswith("/api/sessions/"):
                self._json({
                    "status": "not_implemented",
                    "message": f"Scaffold endpoint not implemented: DELETE {path}",
                }, HTTPStatus.NOT_IMPLEMENTED)
                return
            if self.session_service is None:
                raise SessionStorageError()
            query = parse_qs(parsed.query, keep_blank_values=True)
            self._validate_agent(self._query_text(query, "agent_id"))
            session_id = self._session_id_from_path(path)
            self.runtime.cancel(session_id=session_id)
            self._json(self.runtime.execute(self.session_service.delete(session_id)))
        except AgentError as error:
            self._error(error)


def create_server(
    host: str | None = None,
    port: int | None = None,
    *,
    application: YanAgentApplication | None = None,
    config_store: ConfigStore | None = None,
    provider_factory: ProviderFactory | None = None,
    database: Database | None = None,
) -> YanAgentHTTPServer:
    """根据配置创建服务；生产入口注入数据库时同时启用完整会话历史。"""
    if application is not None and (config_store is not None or provider_factory is not None):
        raise ValueError("application 与 config_store/provider_factory 不能同时传入")
    session_store = (
        SessionStore(database, user_id="local", agent_id="default")
        if application is None and database is not None
        else None
    )
    run_store = (
        RunStore(database, user_id="local", agent_id="default")
        if application is None and database is not None
        else None
    )
    app = application or YanAgentApplication(
        config_store,
        provider_factory=provider_factory,
        session_store=session_store,
        run_store=run_store,
    )
    ensure_application_ready(app)
    config = app.load_config()
    bind_host = config.host if host is None else host
    bind_port = config.port if port is None else port
    return YanAgentHTTPServer((bind_host, bind_port), app, database)


def main() -> None:
    """启动本地服务并在 SIGTERM 或 Ctrl+C 时关闭监听。"""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    configure_yan_debug_logging()
    database = Database()
    database_info = database.initialize()
    server = create_server(database=database)

    def stop_server(_signum: int, _frame: object) -> None:
        """处理桌面父进程终止信号，关闭监听并退出主循环。"""
        LOGGER.info("[app.py][main.stop_server] 收到终止信号，正在关闭服务")
        server.server_close()
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, stop_server)
    host, port = server.server_address[:2]
    LOGGER.info("[app.py][main] YanAgent 后端已启动：http://%s:%s", host, port)
    LOGGER.info(
        "[app.py][main] P02 数据库基础已就绪：schema_version=%d，文件=%s",
        database_info.schema_version,
        database_info.path,
    )
    LOGGER.info(
        "[app.py][main] 启动恢复已将遗留 Run 标记为中断：数量=%d",
        server.recovered_runs,
    )
    LOGGER.info(
        "[app.py][main] 当前能力：P01 单模型聊天；P02 会话持久化；P03 工具与权限基础"
    )
    try:
        server.serve_forever(poll_interval=0.25)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        LOGGER.info("[app.py][main] YanAgent 后端已关闭")


if __name__ == "__main__":
    main()
