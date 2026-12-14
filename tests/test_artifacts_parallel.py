"""P06-06 产物快照、HTTP/历史、保守并行、取消和写入冲突行为验收。"""

import asyncio
import hashlib
import io
import json
import os
import tempfile
import threading
import time
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request, urlopen

from PIL import Image

from app import create_server
from yanagent.artifacts import ArtifactService
from yanagent.chat import YanAgentApplication
from yanagent.config import ConfigStore
from yanagent.contracts import Message, ModelReply, ToolCall
from yanagent.context import estimate_context_usage
from yanagent.errors import AgentLoopConsecutiveFailuresError, AgentLoopTimeoutError
from yanagent.events import ModelStreamEvent
from yanagent.models import FakeProvider
from yanagent.network import SafeHttp
from yanagent.runtime import AgentLoop, AgentRuntime
from yanagent.sessions import SessionStore, RunStore
from yanagent.storage import Database
from yanagent.tools import ToolManager, ToolDefinition, ToolPermissionContext, ToolConfirmationResult
from yanagent.tools.execution_context import execution_context
from yanagent.tools.files import atomic_write, FileWriteConflictError
from yanagent.tools.manager import ToolHandlerError
from yanagent.tools.web import WebTools
from yanagent.workspace_paths import WorkspaceError, WorkspacePreviewAccessError, make_directories
from yanagent.workspaces import WorkspaceService


class ArtifactTests(unittest.IsolatedAsyncioTestCase):
    """使用真实仓储及文件验证版本快照、身份隔离、工具和历史。"""

    async def asyncSetUp(self):
        """创建不含用户文件及真实模型凭据的临时应用。"""
        self.temp = tempfile.TemporaryDirectory(prefix='.yan-artifacts-', dir=Path(__file__).resolve().parents[1])
        self.root = Path(self.temp.name)
        self.database = Database(data_dir=self.root / 'data', environ={})
        self.sessions = SessionStore(self.database, user_id='local', agent_id='default')
        self.runs = RunStore(self.database, user_id='local', agent_id='default')
        self.config = ConfigStore(self.root / 'config.json', environ={})
        self.config.save({'api_base': 'https://example.invalid/v1', 'model': 'fixture', 'api_key': 'fixture-key', 'permission_mode': 'allow'})
        self.app = YanAgentApplication(self.config, session_store=self.sessions, run_store=self.runs)
        await self.sessions.create(session_id='s')
        self.service = self.app.artifacts
        self.workspace = make_directories(self.app.workspaces.root('s'))
        self.context = ToolPermissionContext(allowed_scopes={'workspace'}, user_id='local', agent_id='default',
            session_id='s', run_id='fixture-run', workspace=str(self.workspace), confirmation_ui_available=True)

    async def asyncTearDown(self):
        """仅删除本次临时目录。"""
        self.temp.cleanup()

    def produce(self, name='结果.txt', data=b'first', **kwargs):
        """在授权根写人工夹具，再通过生产索引入口收录。"""
        (self.workspace / name).write_bytes(data)
        return self.service.record('s', name, **kwargs)

    def fetch(self, item, download=False, service=None):
        """按实际签名 URL 字段读取快照，避免直接绕过验证。"""
        query = parse_qs(urlsplit(item['raw_url'] if download else item['preview_url']).query)
        return (service or self.service).content(int(query['id'][0]), int(query['expires'][0]), query['token'][0], download)[1]

    async def execute(self, name, arguments, approved=True, context=None):
        """经完整权限/Schema/调用上下文执行工具。"""
        async def confirm(request):
            """只对本次人工调用给出固定批准或拒绝。"""
            return ToolConfirmationResult(request.request_id, 'approved' if approved else 'rejected')
        return await self.app.tool_manager.execute(ToolCall('call-' + str(time.monotonic_ns()), name, arguments),
            permission_mode='allow', permission_context=context or self.context, confirmation_handler=confirm)

    async def test_versions_are_immutable_and_deduplicated(self):
        """修改源文件产生新版本；旧快照仍精确返回旧字节，相同版本去重。"""
        first = self.produce(data='第一版'.encode())
        second = self.produce(data='第二版'.encode())
        repeated = self.service.record('s', '结果.txt')
        self.assertNotEqual(first['id'], second['id'])
        self.assertEqual(second['id'], repeated['id'])
        self.assertEqual(self.fetch(first), '第一版'.encode())
        (self.workspace / '结果.txt').unlink()
        self.assertEqual(self.fetch(second, True), '第二版'.encode())

    async def test_index_persists_and_rename_pin_remove_do_not_delete_files(self):
        """重建服务保留索引，移除只隐藏列表，文件和已发送版本继续保留。"""
        item = self.produce()
        self.service.action('rename', item['id'], '自定义名称')
        self.service.action('pin', item['id'], True)
        reopened = ArtifactService(WorkspaceService(self.sessions))
        listing = reopened.list(query='自定义名称')['items']
        self.assertEqual(listing[0]['id'], item['id'])
        self.assertGreater(listing[0]['pinned_at'], 0)
        self.service.action('delete', item['id'])
        self.assertEqual(self.service.list()['items'], [])
        self.assertEqual(self.fetch(item), b'first')
        self.assertTrue((self.workspace / '结果.txt').exists())
        self.assertEqual(self.service.record('s', '结果.txt')['id'], item['id'])

    async def test_signature_is_bound_to_purpose_expiry_and_process(self):
        """不能把预览签名用于下载、过期读取或另一后端密钥。"""
        item = self.produce()
        query = parse_qs(urlsplit(item['preview_url']).query)
        with self.assertRaises(WorkspacePreviewAccessError):
            self.service.content(item['id'], int(query['expires'][0]), query['token'][0], True)
        with self.assertRaises(WorkspacePreviewAccessError):
            self.service.content(item['id'], 1, query['token'][0], False)
        with self.assertRaises(WorkspacePreviewAccessError):
            self.fetch(item, service=ArtifactService(WorkspaceService(self.sessions)))

    async def test_identity_and_root_change_revoke_access(self):
        """其他用户不能列出或读取；换根后已签发链接立即失效。"""
        item = self.produce()
        other = SessionStore(self.database, user_id='other', agent_id='default')
        other_service = ArtifactService(WorkspaceService(other))
        self.assertEqual(other_service.list()['items'], [])
        with self.assertRaises(WorkspacePreviewAccessError):
            self.fetch(item, service=other_service)
        selected = make_directories(self.root / 'new-project')
        self.app.workspaces.select('s', str(selected))
        with self.assertRaises(WorkspacePreviewAccessError):
            self.fetch(item)
        self.assertFalse(self.service.list()['items'][0]['exists'])

    async def test_session_delete_and_snapshot_tamper_are_rejected(self):
        """删除会话或修改存储字节后不能继续通过旧链接取内容。"""
        item = self.produce()
        with self.database.connection() as conn:
            row = conn.execute('SELECT * FROM artifacts WHERE id=?', (item['id'],)).fetchone()
        self.service.snapshot_path(row).write_bytes(b'other')
        with self.assertRaises(WorkspaceError):
            self.fetch(item)
        self.service.snapshot_path(row).write_bytes(b'first')
        await self.sessions.delete('s')
        with self.assertRaises(WorkspacePreviewAccessError):
            self.fetch(item)

    async def test_boundary_empty_large_link_and_quota_rejections(self):
        """拒绝根外、超限及链接文件，配额不足时不创建索引。"""
        outside = self.root / 'outside.txt'; outside.write_bytes(b'private fixture')
        for path in ('../outside.txt', str(outside)):
            with self.assertRaises(WorkspaceError):
                self.service.record('s', path)
        for name, data in (('large.bin', b'x' * (8 * 1024 * 1024 + 1)),):
            (self.workspace / name).write_bytes(data)
            with self.assertRaises(WorkspaceError):
                self.service.record('s', name)
        source = self.workspace / 'source.txt'; source.write_bytes(b'fixture')
        link = self.workspace / 'alias.txt'; os.link(source, link)
        with self.assertRaises(WorkspaceError):
            self.service.record('s', 'alias.txt')
        with patch('yanagent.artifacts.MAX_SESSION_BYTES', 2):
            with self.assertRaises(WorkspaceError):
                self.produce('quota.txt', b'123')
        self.assertEqual(self.service.list()['items'], [])

    async def test_empty_file_and_latest_run_card_keep_exact_versions(self):
        """空文件可下载；同轮多次改写只显示最后发送的卡片，旧快照仍保留。"""
        empty = self.produce('empty.txt', b'')
        self.assertEqual(self.fetch(empty, True), b'')
        first = self.produce('multi.txt', b'one', request_id='version-run', call_id='v1')
        self.produce('multi.txt', b'two', request_id='version-run', call_id='v2')
        self.produce('multi.txt', b'one', request_id='version-run', call_id='v3')
        cards = self.service.for_run('version-run')
        self.assertEqual(len(cards), 1)
        self.assertEqual(cards[0]['id'], first['id'])
        self.assertEqual(self.fetch(cards[0]), b'one')

    async def test_preview_kinds_filter_pagination_and_fake_image(self):
        """实际图片、文本、HTML 与伪图片分级，过滤和分页保持完整。"""
        self.produce('page.html', b'<h1>fixture</h1>')
        self.produce('code.py', b'print(1)')
        self.produce('fake.png', b'<script>fixture</script>')
        buffer = io.BytesIO(); Image.new('RGB', (12, 12), 'red').save(buffer, format='PNG')
        self.produce('image.png', buffer.getvalue())
        self.assertEqual(len(self.service.list(kind='image')['items']), 1)
        self.assertEqual(self.service.list(kind='web')['items'][0]['kind'], 'html')
        self.assertEqual(self.service.list(query='fake')['items'][0]['kind'], 'file')
        page = self.service.list(limit=2)
        self.assertTrue(page['has_more'])
        self.assertFalse(self.service.list(limit=2, offset=2)['has_more'])

    async def test_write_capture_and_rejected_write_have_real_index(self):
        """真实写入后自动收录；拒绝确认时既没有文件也没有产物。"""
        rejected = await self.execute('write_file', {'path': 'denied.txt', 'content': 'fixture'}, False)
        self.assertTrue(rejected.is_error)
        self.assertFalse((self.workspace / 'denied.txt').exists())
        result = await self.execute('write_file', {'path': 'written.txt', 'content': '已保存'})
        self.assertFalse(result.is_error)
        artifacts = self.service.for_run('fixture-run')
        self.assertEqual(len(artifacts), 1)
        self.assertEqual(self.fetch(artifacts[0]), '已保存'.encode())
        self.assertEqual(json.loads(result.content)['artifact_id'], artifacts[0]['id'])

    async def test_capture_failure_never_claims_write_was_not_done(self):
        """收录失败不把已发生的文件写入伪装成失败并诱发自动重做。"""
        with patch.object(self.service, 'record', side_effect=WorkspaceError()):
            result = await self.execute('write_file', {'path': 'kept.txt', 'content': 'fixture'})
        self.assertFalse(result.is_error)
        self.assertEqual((self.workspace / 'kept.txt').read_text(), 'fixture')
        self.assertEqual(self.service.list()['items'], [])

    async def test_send_file_current_chat_and_context_mismatch(self):
        """发送工具发布现有二进制版本，不接受另一身份上下文。"""
        (self.workspace / 'data.bin').write_bytes(b'\x00\x01fixture\r\n\n\x1a')
        result = await self.execute('send_file', {'path': 'data.bin'})
        self.assertFalse(result.is_error)
        self.assertEqual(json.loads(result.content)['sent_to'], 'current_chat')
        self.assertEqual(self.fetch(self.service.for_run('fixture-run')[0], True), b'\x00\x01fixture\r\n\n\x1a')
        result = await self.execute('send_file', {'path': 'data.bin'}, context=replace(self.context, user_id='other'))
        self.assertTrue(result.is_error)

    async def test_file_writers_using_same_version_cannot_overwrite_each_other(self):
        """两个真实线程同时提交相同 etag，只有一个成功且另一个明确报告冲突。"""
        target = self.workspace / 'conflict.txt'; target.write_bytes(b'old')
        digest = hashlib.sha256(b'old').hexdigest()
        ready = threading.Barrier(2)
        def write(value):
            """在同一可信上下文下并发进入生产原子写入。"""
            ready.wait(timeout=2)
            return atomic_write(target, value, digest)
        token = execution_context.set(self.context)
        try:
            outcomes = await asyncio.gather(asyncio.to_thread(write, 'one'), asyncio.to_thread(write, 'two'), return_exceptions=True)
        finally:
            execution_context.reset(token)
        self.assertEqual(sum(isinstance(outcome, dict) for outcome in outcomes), 1)
        self.assertEqual(sum(isinstance(outcome, FileWriteConflictError) for outcome in outcomes), 1)
        self.assertIn(target.read_text(), {'one', 'two'})

    async def test_nonstreaming_file_send_is_persisted_and_recoverable(self):
        """模型请求发送后再回答，普通响应和重建的服务均能恢复来源卡片。"""
        (self.workspace / 'report.md').write_text('# fixture', encoding='utf-8')
        fake = FakeProvider([ModelReply(tool_calls=[ToolCall('send-1', 'send_file', {'path': 'report.md'})], finish_reason='tool_calls'), ModelReply(content='已发送', finish_reason='stop')])
        self.app.provider_factory = lambda _: fake
        result = await self.app.chat({'session_id': 's', 'message': '发送报告'}, request_id='send-run')
        self.assertEqual(result['inline_reply'], '已发送')
        self.assertEqual(len(result['artifacts']), 1)
        reopened = ArtifactService(WorkspaceService(self.sessions))
        self.assertEqual(len(reopened.for_run('send-run')), 1)
        self.assertEqual(self.fetch(reopened.for_run('send-run')[0], service=reopened), b'# fixture')


    async def test_sending_same_path_after_update_publishes_latest_version(self):
        """同一 Run 中再次发送已更新文件可以发布新版本，不误判为危险重复写入。"""
        target = self.workspace / 'result.txt'; target.write_bytes(b'one')
        async def update(arguments):
            """模拟经确认的其他工具修改了产物内容。"""
            target.write_bytes(b'two'); return 'updated'
        self.app.tool_manager.register(ToolDefinition('update_fixture', '人工更新夹具', {'type': 'object'}, update, scope='workspace'))
        fake = FakeProvider([
            ModelReply(tool_calls=[ToolCall('send-first', 'send_file', {'path': 'result.txt'})], finish_reason='tool_calls'),
            ModelReply(tool_calls=[ToolCall('update-result', 'update_fixture', {})], finish_reason='tool_calls'),
            ModelReply(tool_calls=[ToolCall('send-last', 'send_file', {'path': 'result.txt'})], finish_reason='tool_calls'),
            ModelReply(content='已发送更新', finish_reason='stop'),
        ])
        self.app.provider_factory = lambda _: fake
        result = await self.app.chat({'session_id': 's', 'message': '更新并发送文件'}, request_id='resend-run')
        self.assertEqual(len(result['artifacts']), 1)
        self.assertEqual(self.fetch(result['artifacts'][0]), b'two')


class ParallelTests(unittest.IsolatedAsyncioTestCase):
    """以事件屏障和真实取消验证并行边界，不用耗时阈值冒充并发证据。"""

    async def run_calls(self, manager, calls, *, permission_context=None, permission_mode='allow', **options):
        """执行一轮工具和一轮最终模型回答，返回模型收到的完整上下文。"""
        fake = FakeProvider([ModelReply(tool_calls=calls, finish_reason='tool_calls'), ModelReply(content='完成', finish_reason='stop')])
        ends = []
        loop = AgentLoop(model=fake, tools=manager, sessions=None,
            on_tool_end=lambda call, result, *rest: ends.append((call.id, result)), **options)
        result = await loop.run(messages=[Message('user', 'fixture')], tool_schemas=manager.schemas(), session_id='s', request_id='r',
            permission_mode=permission_mode, permission_context=permission_context or ToolPermissionContext())
        return result, fake, ends

    def manager(self, handler, *, parallel=True, read_only=True):
        """注册受控人工工具，默认显式声明为无共享副作用的只读操作。"""
        tools = ToolManager()
        tools.register(ToolDefinition('read_fixture', '人工独立只读夹具',
            {'type': 'object', 'properties': {'value': {'type': 'string'}}, 'required': ['value']}, handler,
            scope='global', parallel_safe=parallel, read_only=read_only))
        return tools

    def calls(self, count):
        """构造完整常量参数，调用 ID 不混入参数值。"""
        return [ToolCall('fixture-call-' + str(index), 'read_fixture', {'value': str(index)}) for index in range(count)]

    async def test_independent_calls_overlap_and_messages_keep_original_order(self):
        """第二个调用必须在第一个未完成时启动，即使逆序完成仍按原序回写。"""
        both = asyncio.Event(); started = []
        async def handler(arguments):
            """等待两个调用同时进入，然后让第二个先完成。"""
            started.append(arguments['value'])
            if len(started) == 2: both.set()
            await asyncio.wait_for(both.wait(), 1)
            if arguments['value'] == '0': await asyncio.sleep(0.01)
            return arguments['value']
        _, fake, ends = await self.run_calls(self.manager(handler), self.calls(2))
        self.assertEqual(started, ['0', '1'])
        self.assertEqual([message.content for message in fake.calls[1].messages if message.role == 'tool'], ['0', '1'])
        self.assertEqual([identifier for identifier, _ in ends], ['fixture-call-0', 'fixture-call-1'])

    async def test_concurrency_is_bounded(self):
        """八个慢调用最多四个同时进入，跨批次继续完成。"""
        active = peak = 0
        async def handler(arguments):
            """记录实际在途数量，并提供异步等待点。"""
            nonlocal active, peak
            active += 1; peak = max(active, peak)
            try:
                await asyncio.sleep(0.01)
                return arguments['value']
            finally:
                active -= 1
        await self.run_calls(self.manager(handler), self.calls(8), max_consecutive_tool_failures=10)
        self.assertEqual(peak, 4)
        self.assertEqual(active, 0)

    async def test_unapproved_parallel_metadata_and_mutation_barrier_are_serial(self):
        """未声明并行和可写工具即使标为 parallel_safe 都不会重叠。"""
        for parallel, read_only in ((False, True), (True, False)):
            active = 0
            async def handler(arguments):
                """进入时保证前一个调用已退出。"""
                nonlocal active
                self.assertEqual(active, 0)
                active += 1
                await asyncio.sleep(0)
                active -= 1
                return arguments['value']
            await self.run_calls(self.manager(handler, parallel=parallel, read_only=read_only), self.calls(2))

    async def test_writer_is_a_barrier_between_read_groups(self):
        """模型顺序中的写操作等待前面的读组，后面的读组等待写操作。"""
        trace = []
        async def read(arguments):
            """在异步等待前后记录边界。"""
            trace.append('start-' + arguments['value']); await asyncio.sleep(0)
            trace.append('end-' + arguments['value']); return 'ok'
        async def write(arguments):
            """模拟必须顺序完成的变更。"""
            trace.append('write'); await asyncio.sleep(0); return 'ok'
        tools = self.manager(read)
        tools.register(ToolDefinition('write_fixture', '人工副作用屏障', {'type': 'object'}, write, scope='global', parallel_safe=True))
        calls = self.calls(4)
        calls.insert(2, ToolCall('writer-call', 'write_fixture', {}))
        await self.run_calls(tools, calls)
        self.assertLess(trace.index('end-1'), trace.index('write'))
        self.assertLess(trace.index('write'), trace.index('start-2'))

    async def test_reference_markers_are_not_prefetched(self):
        """包含调用 ID 或显式依赖标记的参数保守串行，不猜测模型依赖。"""
        active = 0
        async def handler(arguments):
            """观察是否存在错误的并发进入。"""
            nonlocal active
            self.assertEqual(active, 0); active += 1
            await asyncio.sleep(0); active -= 1
            return arguments['value']
        calls = [ToolCall('previous-call', 'read_fixture', {'value': 'plain'}),
                 ToolCall('dependent-call', 'read_fixture', {'value': '${result:previous-call}'})]
        await self.run_calls(self.manager(handler), calls)

    async def test_cancel_cleans_every_inflight_tool(self):
        """两个在途工具都收到取消，父任务返回前清理已执行。"""
        entered = asyncio.Event(); count = 0; cleaned = []
        async def handler(arguments):
            """挂起到取消，并在 finally 中记录资源回收。"""
            nonlocal count
            count += 1
            if count == 2: entered.set()
            try: await asyncio.Event().wait()
            finally: cleaned.append(arguments['value'])
        task = asyncio.create_task(self.run_calls(self.manager(handler), self.calls(2)))
        await asyncio.wait_for(entered.wait(), 1)
        task.cancel()
        with self.assertRaises(asyncio.CancelledError): await task
        self.assertEqual(sorted(cleaned), ['0', '1'])

    async def test_total_timeout_cleans_siblings_and_closes_results(self):
        """总期限取消所有在途操作，同时给每个调用补齐失败结果。"""
        cleaned = []
        async def handler(arguments):
            """模拟可取消的慢资源。"""
            try: await asyncio.Event().wait()
            finally: cleaned.append(arguments['value'])
        with self.assertRaises(AgentLoopTimeoutError):
            await self.run_calls(self.manager(handler), self.calls(2), total_timeout_seconds=0.05)
        self.assertEqual(sorted(cleaned), ['0', '1'])

    async def test_failure_limit_does_not_launch_later_side_effects(self):
        """失败预算达到上限时，后续写操作不会执行。"""
        written = []
        async def fail(arguments):
            """让独立查询返回受控失败。"""
            await asyncio.sleep(0); raise ToolHandlerError('人工失败')
        async def write(arguments):
            """记录不应发生的副作用。"""
            written.append(True); return 'ok'
        tools = self.manager(fail)
        tools.register(ToolDefinition('write_fixture', '副作用夹具', {'type': 'object'}, write, scope='global'))
        calls = self.calls(2) + [ToolCall('write-call', 'write_fixture', {})]
        with self.assertRaises(AgentLoopConsecutiveFailuresError):
            await self.run_calls(tools, calls, max_consecutive_tool_failures=2)
        self.assertEqual(written, [])

    async def test_repeated_fingerprint_is_still_limited(self):
        """同参数的不同调用 ID 不会利用并行绕过去重次数限制。"""
        invoked = []
        async def handler(arguments):
            """记录真实执行次数。"""
            invoked.append(True); await asyncio.sleep(0); return 'ok'
        calls = [ToolCall('duplicate-' + str(index), 'read_fixture', {'value': 'same'}) for index in range(5)]
        _, _, ends = await self.run_calls(self.manager(handler), calls, max_consecutive_tool_failures=10)
        self.assertEqual(len(invoked), 3)
        self.assertEqual(sum(result.is_error for _, result in ends), 2)

    async def test_parallel_permission_denial_never_invokes_handlers(self):
        """并行许可不能绕过用户权限模式，所有拒绝仍有配对结果。"""
        invoked = []
        async def handler(arguments):
            """若被调用则记录权限绕过。"""
            invoked.append(True); return 'unexpected'
        _, _, ends = await self.run_calls(self.manager(handler), self.calls(2), permission_mode='deny')
        self.assertEqual(invoked, [])
        self.assertTrue(all(result.is_error for _, result in ends))

    async def test_parallel_results_share_one_context_budget(self):
        """两份大输出共同受模型窗口约束，下一轮实际请求仍在预算内。"""
        async def handler(arguments):
            """返回远大于剩余窗口的人工正文。"""
            await asyncio.sleep(0)
            return '正文' * 10000
        manager = self.manager(handler)
        fake = FakeProvider([ModelReply(tool_calls=self.calls(2), finish_reason='tool_calls'), ModelReply(content='完成', finish_reason='stop')])
        await AgentLoop(model=fake, tools=manager, sessions=None).run(messages=[Message('user', 'fixture')],
            tool_schemas=manager.schemas(), session_id='s', request_id='budget-run', permission_mode='allow',
            permission_context=ToolPermissionContext(), context_window_tokens=3000, reserved_output_tokens=128)
        sent = fake.calls[1].messages
        self.assertEqual(sum(message.role == 'tool' for message in sent), 2)
        estimate = estimate_context_usage(messages=sent, tools=manager.schemas(), reserved_output=128)
        self.assertLessEqual(estimate.total_tokens, 3000)

    async def test_ask_mode_keeps_confirmation_requests_serial(self):
        """全工具需确认模式不同时弹出两个请求，原并行许可仍受用户确认限制。"""
        active = 0
        async def confirm(request):
            """记录实际在途确认数量，批准后才允许下一次确认。"""
            nonlocal active
            self.assertEqual(active, 0)
            active += 1
            await asyncio.sleep(0)
            active -= 1
            return ToolConfirmationResult(request.request_id, 'approved')
        async def handler(arguments):
            """返回人工确认后的只读结果。"""
            await asyncio.sleep(0)
            return arguments['value']
        context = ToolPermissionContext(run_id='r', confirmation_ui_available=True)
        _, _, ends = await self.run_calls(self.manager(handler), self.calls(2),
            permission_mode='ask', permission_context=context, confirmation_handler=confirm)
        self.assertFalse(any(result.is_error for _, result in ends))

    async def test_production_web_fetch_overlaps_real_http_requests(self):
        """真实网页工具必须让两个 HTTP 请求同时到达人工本机服务才能成功。"""
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        gate = threading.Barrier(2)
        class Handler(BaseHTTPRequestHandler):
            """本机网页夹具，只用于测试注入的解析器。"""
            def log_message(self, *args):
                """不输出测试访问 URL。"""
            def do_GET(self):
                """两个连接均到达后返回独立正文，串行执行将无法通过屏障。"""
                try:
                    gate.wait(timeout=3)
                    data = ('<html><body><h1>' + self.path + '</h1></body></html>').encode()
                    self.send_response(200); self.send_header('Content-Type', 'text/html'); self.send_header('Content-Length', str(len(data)))
                    self.end_headers(); self.wfile.write(data)
                except (threading.BrokenBarrierError, OSError):
                    self.close_connection = True
        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        try:
            # 仅此测试解析器允许本机端口，生产 public_target 的公网限制保持原样。
            http = SafeHttp(resolver=lambda url: (urlsplit(url), '127.0.0.1', server.server_port, '127.0.0.1'))
            web = WebTools(None, http=http)
            manager = ToolManager()
            manager.register(next(definition for definition in web.definitions() if definition.name == 'web_fetch'))
            context = ToolPermissionContext(allowed_scopes={'workspace'}, workspace=str(Path.cwd()),
                user_id='fixture', agent_id='default', session_id='s', run_id='r')
            calls = [ToolCall('fetch-one', 'web_fetch', {'url': 'http://fixture.invalid/one'}),
                     ToolCall('fetch-two', 'web_fetch', {'url': 'http://fixture.invalid/two'})]
            _, fake, ends = await self.run_calls(manager, calls, permission_context=context)
            self.assertFalse(any(result.is_error for _, result in ends), ends)
            bodies = [message.content for message in fake.calls[1].messages if message.role == 'tool']
            self.assertIn('/one', bodies[0]); self.assertIn('/two', bodies[1])
        finally:
            server.shutdown(); server.server_close(); thread.join()


class ArtifactHttpTests(unittest.TestCase):
    """真实 HTTP 证明桌面协议、签名预览下载和流式/历史展示。"""

    def setUp(self):
        """启动只访问人工临时文件和 Fake Provider 的本机服务。"""
        self.temp = tempfile.TemporaryDirectory(prefix='.yan-artifacts-http-', dir=Path(__file__).resolve().parents[1]); self.root = Path(self.temp.name)
        config = ConfigStore(self.root / 'config.json', environ={})
        config.save({'api_base': 'https://example.invalid/v1', 'model': 'fixture', 'api_key': 'fixture-key', 'permission_mode': 'allow'})
        self.fake = FakeProvider([])
        self.server = create_server(host='127.0.0.1', port=0, config_store=config,
            database=Database(data_dir=self.root / 'data', environ={}), provider_factory=lambda _: self.fake)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True); self.thread.start()
        self.base = 'http://127.0.0.1:' + str(self.server.server_port)
        self.app = self.server.application
        self.server.runtime.execute(self.app.session_store.create(session_id='s'))
        self.workspace = make_directories(self.app.workspaces.root('s'))
        (self.workspace / '报告.html').write_text('<h1>人工报告</h1><script>alert(1)</script>', encoding='utf-8')

    def tearDown(self):
        """关闭服务和后台事件循环，再删除临时目录。"""
        self.server.shutdown(); self.server.server_close(); self.thread.join(); self.temp.cleanup()

    def request(self, path, payload=None, authenticated=True):
        """按桌面真实 JSON 及凭证请求接口。"""
        headers = {'X-YanAgent-Workspace': self.app.workspaces.access_token} if authenticated else {}
        body = None if payload is None else json.dumps(payload).encode()
        if body is not None: headers['Content-Type'] = 'application/json'
        return urlopen(Request(self.base + path, data=body, headers=headers))

    def test_list_actions_preview_and_download_headers(self):
        """无桌面凭证不能列索引；签名访问返回隔离预览和真实下载附件。"""
        with self.assertRaises(HTTPError) as denied: self.request('/api/artifacts', authenticated=False)
        self.assertEqual(denied.exception.code, 403)
        with self.request('/api/artifacts/add', {'session_id': 's', 'path': '报告.html', 'turn_seq': None}) as response:
            item = json.load(response)['item']
        with self.request(item['preview_url'], authenticated=False) as response:
            self.assertIn('text/html', response.headers['Content-Type'])
            self.assertIn("default-src 'none'", response.headers['Content-Security-Policy'])
            preview = response.read()
        with self.request(item['raw_url'], authenticated=False) as response:
            self.assertIn('attachment', response.headers['Content-Disposition'])
            self.assertIn("filename*=UTF-8''", response.headers['Content-Disposition'])
            self.assertEqual(response.read(), preview)
        with self.request('/api/artifacts?scope=all&kind=web&offset=0&limit=48') as response:
            self.assertEqual(len(json.load(response)['items']), 1)
        for action, value in (('rename', {'title': '新标题'}), ('pin', {'pinned': True}), ('delete', {})):
            with self.request('/api/artifacts/' + action, {'id': item['id'], **value}) as response:
                self.assertEqual(json.load(response)['status'], 'success')
        self.assertTrue((self.workspace / '报告.html').exists())

    def test_streaming_send_and_history_refresh_after_service_restart(self):
        """发送工具实际产生 artifact 事件，历史重新签发快照链接而非保存过期 URL。"""
        call = ToolCall('send-report', 'send_file', {'path': '报告.html'})
        self.fake = FakeProvider([], stream_outcomes=[
            [ModelStreamEvent(kind='completed', reply=ModelReply(tool_calls=[call], finish_reason='tool_calls'))],
            [ModelStreamEvent(kind='text_delta', content='已发送'), ModelStreamEvent(kind='completed', reply=ModelReply(content='已发送', finish_reason='stop'))],
        ])
        self.server.runtime.start_stream({'session_id': 's', 'message': '发送报告'}, request_id='artifact-stream')
        events, cursor = [], 0
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            batch, terminal = self.server.runtime.wait_events('artifact-stream', cursor, timeout=0.1)
            cursor += len(batch); events.extend(event.to_dict() for event in batch)
            if terminal: break
        self.assertEqual(events[-1]['type'], 'done', events)
        artifact = next(event for event in events if event['type'] == 'artifact')
        with self.request(artifact['raw_url'], authenticated=False) as response:
            self.assertIn('人工报告', response.read().decode())
        with self.request('/api/history?session_id=s') as response:
            messages = json.load(response)['messages']
        cards = [card for message in messages for card in message.get('artifacts', [])]
        self.assertEqual(len(cards), 1)
        self.assertTrue(cards[0]['can_jump'])
        # 换密钥模拟重启：旧 URL 失效，历史加载必须签发新 URL。
        self.app.workspaces.access_token = os.urandom(32).hex()
        with self.assertRaises(HTTPError): self.request(cards[0]['preview_url'], authenticated=False)
        with self.request('/api/history?session_id=s') as response:
            refreshed = [card for message in json.load(response)['messages'] for card in message.get('artifacts', [])][0]
        with self.request(refreshed['preview_url'], authenticated=False) as response:
            self.assertIn('人工报告', response.read().decode())

    def test_access_log_hides_signed_query(self):
        """实际文件读取日志保留路由，但不记录可访问文件的签名。"""
        item = self.app.artifacts.record('s', '报告.html')
        token = parse_qs(urlsplit(item['raw_url']).query)['token'][0]
        with self.assertLogs('yanagent.http', level='INFO') as captured:
            with self.request(item['raw_url'], authenticated=False) as response:
                response.read()
        self.assertIn('/api/artifacts/file', '\n'.join(captured.output))
        self.assertNotIn(token, '\n'.join(captured.output))

    def test_v4_migration_preserves_existing_session(self):
        """真实 v4 数据升级后旧会话保留，产物表可写入且迁移幂等。"""
        import yanagent.storage.database as database_module
        legacy_dir = self.root / 'legacy-data'
        columns = {key: value for key, value in database_module.REQUIRED_COLUMNS.items() if key not in {'artifacts', 'artifact_links'}}
        with patch.object(database_module, 'CURRENT_SCHEMA_VERSION', 4), patch.object(database_module, 'MIGRATIONS', database_module.MIGRATIONS[:4]), patch.object(database_module, 'REQUIRED_COLUMNS', columns):
            legacy = Database(data_dir=legacy_dir, environ={})
            legacy.initialize()
            with legacy.connection() as conn:
                conn.execute("INSERT INTO sessions(user_id,agent_id,session_id,title,created_at,updated_at) VALUES('local','default','legacy','旧会话',1,1)")
        upgraded = Database(data_dir=legacy_dir, environ={})
        upgraded.initialize(); upgraded.initialize()
        sessions = SessionStore(upgraded, user_id='local', agent_id='default')
        workspaces = WorkspaceService(sessions)
        root = make_directories(workspaces.root('legacy'))
        (root / 'new.txt').write_bytes(b'fixture')
        item = ArtifactService(workspaces).record('legacy', 'new.txt')
        self.assertEqual(item['session_title'], '旧会话')


if __name__ == '__main__':
    unittest.main()
