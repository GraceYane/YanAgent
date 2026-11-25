"""公网请求边界：固定已验证 IP、逐跳验证重定向、有限下载与取消。"""

import asyncio
import http.client
import ipaddress
import socket
import ssl
import threading
import time
from dataclasses import dataclass
from urllib.parse import urlsplit, urljoin, quote

from yanagent.tools.manager import ToolHandlerError


MAX_DOWNLOAD = 8 * 1024 * 1024


def public_target(url):
    """只解析公网 HTTP(S)，拒绝凭据、内网、特殊端口和混合 DNS 结果。"""
    try:
        parsed = urlsplit(url)
        if (type(url) is not str or len(url) > 4096 or any(ord(c) < 33 for c in url)
                or '\\' in url or parsed.scheme not in {'https', 'http'} or not parsed.hostname
                or parsed.username is not None or parsed.password is not None
                or parsed.port not in {None, 80, 443}):
            raise ValueError()
        host = parsed.hostname.encode('idna').decode('ascii')
        port = parsed.port or (443 if parsed.scheme == 'https' else 80)
        addresses = list(dict.fromkeys(item[4][0] for item in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)))
        if not addresses or any(not ipaddress.ip_address(value).is_global or ipaddress.ip_address(value).is_multicast
                                or ipaddress.ip_address(value).is_reserved or getattr(ipaddress.ip_address(value), 'is_site_local', False) for value in addresses):
            raise ValueError()
        return parsed, host, port, addresses[0]
    except (OSError, ValueError, UnicodeError, TypeError):
        raise ToolHandlerError('仅允许访问公网 HTTP/HTTPS 地址；本地、内网、凭据 URL 或端口不受支持。') from None


@dataclass
class WebResponse:
    """保存有界响应正文与最终 URL，不保存请求认证头。"""
    url: str
    status: int
    headers: dict
    body: bytes


class SafeHttp:
    """不使用系统代理或自动跳转的固定 IP 请求器。"""

    def __init__(self, *, resolver=public_target, timeout=12):
        """允许离线测试注入解析器，生产始终使用公网校验。"""
        self.resolver, self.timeout = resolver, timeout

    def request_sync(self, url, *, method='GET', headers=None, body=None, limit=MAX_DOWNLOAD, stopped=None, holder=None):
        """在总期限内读取有限响应；跨域跳转不携带 Cookie 或 Authorization。"""
        deadline = time.monotonic() + self.timeout
        stopped = stopped or threading.Event()
        headers = dict(headers or {})
        for hop in range(4):
            if stopped.is_set() or time.monotonic() >= deadline:
                raise ToolHandlerError('网络请求已取消或超时。')
            parsed, host, port, address = self.resolver(url)
            if stopped.is_set():
                raise ToolHandlerError('网络请求已取消。')
            connection = http.client.HTTPConnection(host, port, timeout=min(5, self.timeout))
            if holder is not None:
                holder.append(connection)
            try:
                sock = socket.create_connection((address, port), timeout=min(5, self.timeout))
                if parsed.scheme == 'https':
                    sock = ssl.create_default_context().wrap_socket(sock, server_hostname=host)
                connection.sock = sock
                if stopped.is_set():
                    raise ToolHandlerError('网络请求已取消。')
                path = quote(parsed.path or '/', safe="/%:@!$&'()*+,;=-._~")
                if parsed.query:
                    path += '?' + quote(parsed.query, safe="%=&?/:;+,$@!()*'-._~")
                connection.request(method, path, body=body, headers={
                    'User-Agent': 'YanAgent/0.1', 'Accept-Encoding': 'identity', **headers,
                })
                response = connection.getresponse()
                response_headers = {key.lower(): value for key, value in response.getheaders()}
                if response.status in {301, 302, 303, 307, 308}:
                    if method != 'GET' or hop == 3 or 'location' not in response_headers:
                        raise ToolHandlerError('重定向次数过多或认证请求发生重定向。')
                    target = urljoin(url, response_headers['location'])
                    if (urlsplit(target).netloc, urlsplit(target).scheme) != (parsed.netloc, parsed.scheme):
                        headers = {key: value for key, value in headers.items() if key.lower() not in {'authorization', 'cookie'}}
                    url = target
                    continue
                data = bytearray()
                if response_headers.get('content-encoding', 'identity') not in {'identity', ''}:
                    raise ToolHandlerError('服务器返回未支持的压缩响应。')
                while True:
                    if stopped.is_set() or time.monotonic() >= deadline:
                        raise ToolHandlerError('网络请求已取消或超时。')
                    chunk = response.read1(min(65536, limit + 1 - len(data)))
                    if not chunk:
                        break
                    data.extend(chunk)
                    if len(data) > limit:
                        raise ToolHandlerError('网络响应超过大小上限。')
                return WebResponse(url, response.status, response_headers, bytes(data))
            except (OSError, http.client.HTTPException):
                raise ToolHandlerError('网络连接失败或读取超时，请稍后重试。') from None
            finally:
                connection.close()
                if holder is not None and connection in holder:
                    holder.remove(connection)
        raise ToolHandlerError('网络请求未完成。')

    async def request(self, url, **kwargs):
        """取消协程时关闭活动连接，阻止后台线程继续下载。"""
        stopped, holder = threading.Event(), []
        task = asyncio.create_task(asyncio.to_thread(self.request_sync, url, stopped=stopped, holder=holder, **kwargs))
        try:
            return await asyncio.wait_for(asyncio.shield(task), timeout=self.timeout + 1)
        except (asyncio.CancelledError, TimeoutError, asyncio.TimeoutError) as error:
            stopped.set()
            for connection in holder[:]:
                if connection.sock:
                    try:
                        connection.sock.shutdown(socket.SHUT_RDWR)
                    except OSError:
                        pass
                connection.close()
            task.add_done_callback(_consume_worker)
            if isinstance(error, asyncio.CancelledError):
                raise
            raise ToolHandlerError('网络请求超时。') from None


def _consume_worker(task):
    """回收取消后线程最终异常，不把异常正文写入日志。"""
    if not task.cancelled():
        task.exception()
