"""独立 Edge 验证 Skill 只读发现界面及工作区来源，不连接用户会话或模型。"""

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
    """只提供实际 Renderer 构建，避免把带凭证 URL 记入控制台。"""

    def log_message(self, *args):
        """静默资源访问，由烟测主流程汇总结果。"""


def write_fixture(root, name, description, extra=''):
    """创建纯人工 Skill，正文标记用于验证它不会出现在发现页面。"""
    directory = root / name
    directory.mkdir(parents=True, exist_ok=True)
    (directory / 'SKILL.md').write_text(f'---\nname: {name}\ndescription: "{description}"\n{extra}---\nBODY_NOT_FOR_DISCOVERY\n', encoding='utf-8')


async def smoke():
    """验证两会话元数据隔离、来源标签、错误诊断及未开放管理按钮。"""
    from playwright.async_api import async_playwright
    project = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix='.yan-skill-renderer-', dir=project) as directory:
        root = Path(directory)
        config = ConfigStore(root / 'config.json', environ={})
        config.save({'api_base': 'https://example.invalid/v1', 'model': 'fixture', 'api_key': 'fixture-key'})
        backend = create_server(host='127.0.0.1', port=0, config_store=config, database=Database(data_dir=root / 'data', environ={}))
        static = ThreadingHTTPServer(('127.0.0.1', 0), partial(StaticHandler, directory=str(project / 'desktop/dist/renderer')))
        threads = [threading.Thread(target=server.serve_forever, daemon=True) for server in (backend, static)]
        for thread in threads: thread.start()
        try:
            app = backend.application
            for session in ('session-a', 'session-b'):
                backend.runtime.execute(app.session_store.create(session))
                workspace = make_directories(root / session)
                app.workspaces.select(session, str(workspace))
                write_fixture(workspace / '.yanagent' / 'skills', 'workspace-overview', 'PROJECT_' + session)
            write_fixture(root / 'session-a' / '.yanagent' / 'skills', 'invalid', '')
            write_fixture(app.skills.user_root, 'user-example', 'USER_LIBRARY_FIXTURE', 'source: workspace\nenabled: true\n')
            async with async_playwright() as playwright:
                browser = await playwright.chromium.launch(channel='msedge', headless=True)
                try:
                    for session in ('session-a', 'session-b'):
                        page = await browser.new_page()
                        errors, changes = [], []
                        page.on('pageerror', lambda error: errors.append(str(error)))
                        page.on('request', lambda request: changes.append(request.url.split('?')[0]) if request.method != 'GET' and '/api/skills' in request.url else None)
                        await page.add_init_script('''(() => {
                          localStorage.setItem('cow_lang', 'zh');
                          localStorage.setItem('cow_session_id', SESSION);
                          window.electronAPI = {
                            platform: 'win32', getBackendPort: async () => PORT,
                            getBackendStatus: async () => 'ready', getWorkspaceToken: async () => TOKEN,
                            onBackendStatus: () => () => {}, onBackendLog: () => () => {},
                            windowIsMaximized: async () => false, onMaximizeChange: () => () => {},
                            onUpdateStatus: () => () => {}, getAppVersion: async () => '0.1.0'
                          };
                        })();'''.replace('SESSION', json.dumps(session)).replace('PORT', str(backend.server_port)).replace('TOKEN', json.dumps(app.workspaces.access_token)))
                        await page.goto(f'http://127.0.0.1:{static.server_port}/#/skills')
                        await page.get_by_text('PROJECT_' + session, exact=True).wait_for(timeout=15000)
                        text = await page.locator('body').inner_text()
                        assert 'USER_LIBRARY_FIXTURE' in text
                        assert 'BODY_NOT_FOR_DISCOVERY' not in text
                        assert 'PROJECT_' + ('session-b' if session == 'session-a' else 'session-a') not in text
                        assert '已发现，未启用' in text
                        assert '来源：工作区' in text and '来源：用户' in text
                        assert await page.locator('button[title="编辑技能"]').count() == 0
                        assert await page.get_by_role('button', name='添加技能', exact=True).count() == 0
                        if session == 'session-a':
                            await page.get_by_text('发现诊断', exact=False).click()
                            assert 'description 必须是非空' in await page.locator('body').inner_text()
                        await page.get_by_text('workspace-overview', exact=True).click()
                        assert not changes, changes
                        assert not errors, errors
                        await page.close()
                    print('Skills Renderer 验证通过：两会话来源隔离、用户/工作区标签、发现诊断、只读未启用状态；未发送启停/安装请求。')
                finally:
                    await browser.close()
        finally:
            for server in (static, backend): server.shutdown(); server.server_close()
            for thread in threads: thread.join()


if __name__ == '__main__':
    asyncio.run(smoke())
