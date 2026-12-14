"""用临时后端、人工文件和独立 Edge 验证已构建产物界面，不连接用户后端。"""

import asyncio
import json
import sys
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import create_server
from yanagent.config import ConfigStore
from yanagent.storage import Database
from yanagent.workspace_paths import make_directories


class StaticHandler(SimpleHTTPRequestHandler):
    """只提供已构建的 Renderer 静态资源，禁止把访问 URL 写入日志。"""

    def log_message(self, *args):
        """静默资源访问，测试结果由主流程统一报告。"""


async def smoke():
    """实际点击产物卡片、预览、置顶、重命名和下载，验证桌面 HTTP 协议。"""
    from playwright.async_api import async_playwright
    project = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix='.yan-renderer-', dir=project) as directory:
        root = Path(directory)
        config = ConfigStore(root / 'config.json', environ={})
        config.save({'api_base': 'https://example.invalid/v1', 'model': 'fixture', 'api_key': 'fixture-key'})
        backend = create_server(host='127.0.0.1', port=0, config_store=config, database=Database(data_dir=root / 'data', environ={}))
        static = ThreadingHTTPServer(('127.0.0.1', 0), partial(StaticHandler, directory=str(project / 'desktop/dist/renderer')))
        threads = [threading.Thread(target=server.serve_forever, daemon=True) for server in (backend, static)]
        for thread in threads: thread.start()
        try:
            app = backend.application
            backend.runtime.execute(app.session_store.create('renderer-s'))
            workspace = make_directories(app.workspaces.root('renderer-s'))
            (workspace / '报告.html').write_text('<h1>产物界面验收</h1><script>window.fixtureExecuted=true;</script>', encoding='utf-8')
            item = app.artifacts.record('renderer-s', '报告.html')
            async with async_playwright() as playwright:
                browser = await playwright.chromium.launch(channel='msedge', headless=True)
                try:
                    page = await browser.new_page(accept_downloads=True)
                    errors = []
                    requests = []
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.on('requestfailed', lambda request: requests.append((request.url.split('?')[0], request.failure)))
                    await page.add_init_script('''(() => {
                      window.electronAPI = {
                        platform: 'win32', getBackendPort: async () => PORT,
                        getBackendStatus: async () => 'ready', getWorkspaceToken: async () => TOKEN,
                        onBackendStatus: () => () => {}, onBackendLog: () => () => {},
                        windowIsMaximized: async () => false, onMaximizeChange: () => () => {},
                        onUpdateStatus: () => () => {}, getAppVersion: async () => '0.1.0'
                      };
                    })();'''.replace('PORT', str(backend.server_port)).replace('TOKEN', json.dumps(app.workspaces.access_token)))
                    await page.goto(f'http://127.0.0.1:{static.server_port}/#/artifacts')
                    card = page.locator(f'[data-art-id="{item["id"]}"]')
                    try:
                        await card.wait_for(timeout=12000)
                    except Exception:
                        print('Renderer 页面异常：', errors)
                        print('Renderer 页面状态：', (await page.locator('body').inner_text())[:1500])
                        print('Renderer 请求失败：', requests[-10:])
                        raise
                    await card.click()
                    frame = page.frame_locator('iframe').last
                    await frame.locator('h1').wait_for()
                    assert await frame.locator('h1').inner_text() == '产物界面验收'
                    assert not await frame.locator('body').evaluate('() => !!window.fixtureExecuted')
                    await card.locator('.art-tool-pin').click()
                    await page.wait_for_function("() => document.querySelector('.art-tool-pin.is-active') !== null")
                    await page.locator('.art-name-btn').click()
                    field = page.locator('.art-name-input')
                    await field.fill('验收报告')
                    await field.press('Enter')
                    await card.get_by_text('验收报告', exact=True).wait_for()
                    async with page.expect_download(timeout=10000) as pending:
                        await card.locator('.art-tools button').last.click()
                    download = await pending.value
                    assert download.suggested_filename == '报告.html'
                    saved = root / 'download.html'
                    await download.save_as(saved)
                    assert saved.read_bytes() == (workspace / '报告.html').read_bytes()
                    assert not errors, errors
                    print('Renderer 实际点击通过：产物列表、隔离 HTML 预览、置顶、重命名、中文文件名下载；页面脚本未执行。')
                finally:
                    await browser.close()
        finally:
            for server in (static, backend): server.shutdown(); server.server_close()
            for thread in threads: thread.join()


if __name__ == '__main__':
    asyncio.run(smoke())
