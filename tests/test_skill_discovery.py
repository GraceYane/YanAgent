"""P07-01 Frontmatter、本地发现、来源覆盖、隔离和只读 HTTP 目录验收。"""

import asyncio
import hashlib
import json
import os
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from app import create_server
from yanagent.chat import YanAgentApplication
from yanagent.config import ConfigStore
from yanagent.contracts import ModelReply
from yanagent.models import FakeProvider
from yanagent.sessions import SessionStore, RunStore
from yanagent.skills import SkillLoader, SkillRoot, SkillService, SkillDiagnostic, SkillValidationError, parse_frontmatter
from yanagent.storage import Database
from yanagent.workspace_paths import make_directories
from yanagent.workspaces import WorkspaceService


def manifest(name='example-skill', description='人工测试说明', body='执行人工步骤。', extra=''):
    """构造不引用用户数据的 Skill 清单夹具。"""
    return f'---\nname: {name}\ndescription: {description}\n{extra}---\n{body}\n'


def write_skill(root, name='example-skill', *, text=None, collection=''):
    """在独立临时目录中创建一个 Skill，不调用任何安装或脚本执行接口。"""
    directory = root / collection / name
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / 'SKILL.md'
    path.write_text(text if text is not None else manifest(name), encoding='utf-8')
    return path


class FrontmatterTests(unittest.TestCase):
    """校验真实 YAML 行为，拒绝含糊或可扩张的输入。"""

    def rejected(self, text, code=None):
        """断言失败使用稳定代码且异常不附带原始 YAML 内容。"""
        with self.assertRaises(SkillValidationError) as raised:
            parse_frontmatter(text)
        if code is not None:
            self.assertEqual(raised.exception.code, code)
        return raised.exception

    def test_chinese_quoted_colon_comments_and_json_metadata(self):
        """带冒号及中文的引号描述、注释、嵌套元数据保持正确类型。"""
        metadata, body = parse_frontmatter(manifest(description='"说明: 包含 # 正文"',
            extra='version: "1.2.3"\nmetadata:\n  tags: [text, files]\n  enabled: true\n  budget: 10\n'))
        self.assertEqual(metadata['description'], '说明: 包含 # 正文')
        self.assertEqual(metadata['metadata']['tags'], ['text', 'files'])
        self.assertTrue(metadata['metadata']['enabled'])
        self.assertEqual(metadata['version'], '1.2.3')
        self.assertIn('执行人工步骤', body)

    def test_folded_and_literal_descriptions_and_bom_crlf(self):
        """常见多行写法、UTF-8 BOM 和 CRLF 都能提取描述及正文。"""
        for marker in ('>', '|', '>-', '|-'):
            text = '\ufeff' + manifest(description=marker + '\n  第一段描述\n  第二段描述').replace('\n', '\r\n')
            metadata, body = parse_frontmatter(text, directory_name='example-skill')
            self.assertEqual(metadata['description'], '第一段描述 第二段描述')
            self.assertIn('执行人工步骤', body)

    def test_missing_unclosed_and_invalid_yaml_are_explicit(self):
        """没有前言、未结束前言及语法错误不通过字符串拆分降级成合法 Skill。"""
        self.rejected('# plain markdown', 'frontmatter_missing')
        self.rejected('---\nname: x\n', 'frontmatter_unclosed')
        self.rejected('---\nname: [\n---\n', 'yaml_invalid')

    def test_name_and_description_types_are_strict(self):
        """缺失、列表、布尔和数字不会自动转换为名称或描述。"""
        for text in ('---\ndescription: hello\n---\n', manifest(name='[a, b]'), manifest(name='true'),
                     manifest(name='123'), manifest(description='[a, b]'), manifest(description='false'), manifest(description='123')):
            self.rejected(text)

    def test_name_format_directory_match_and_description_limit(self):
        """阻止路径名称、大小写混淆、重复连接符和无意义的空描述。"""
        for name in ('../escape', 'Upper', '-start', 'end-', 'double--dash', 'with_under', '中文', 'a' * 65):
            self.rejected(manifest(name=name), 'name_invalid')
        for description in ('" "', '""', 'x' * 1025):
            self.rejected(manifest(description=description), 'description_invalid')
        with self.assertRaises(SkillValidationError) as error:
            parse_frontmatter(manifest(), directory_name='other-directory')
        self.assertEqual(error.exception.code, 'name_mismatch')

    def test_duplicate_keys_at_any_level_are_rejected(self):
        """重复声明名称或嵌套元数据字段不会出现最后一个静默生效。"""
        self.rejected(manifest(extra='name: overwritten\n'), 'yaml_duplicate_key')
        self.rejected(manifest(extra='metadata:\n  key: one\n  key: two\n'), 'yaml_duplicate_key')

    def test_alias_tags_and_merge_do_not_execute_or_expand(self):
        """自定义对象标签、别名和合并键不参与构造或脚本执行。"""
        self.rejected(manifest(extra='metadata: &value [one]\nother: *value\n'), 'yaml_references')
        self.rejected(manifest(extra='metadata: !!python/object/apply:os.system ["echo should-not-run"]\n'), 'yaml_tags')
        self.rejected(manifest(extra='metadata: &base {value: one}\nmore: {<<: *base}\n'), 'yaml_references')

    def test_metadata_must_be_finite_json_and_version_is_text(self):
        """日期对象、无限数及数值版版本号均不冒充可持久化字符串。"""
        self.rejected(manifest(extra='metadata: {date: 2026-12-14}\n'), 'yaml_invalid')
        self.rejected(manifest(extra='metadata: {number: .inf}\n'), 'yaml_invalid')
        self.rejected(manifest(extra='version: 1.0\n'), 'version_invalid')
        self.rejected(manifest(extra='metadata: {true: value}\n'), 'yaml_invalid')

    def test_frontmatter_depth_nodes_and_header_bytes_are_bounded(self):
        """合法语法也不能通过嵌套、节点或超长头部占用无界资源。"""
        self.rejected(manifest(extra='metadata: ' + '[' * 14 + 'x' + ']' * 14 + '\n'), 'yaml_too_complex')
        self.rejected(manifest(extra='metadata: [' + ','.join('x' for _ in range(2100)) + ']\n'), 'yaml_too_complex')
        self.rejected(manifest(extra='metadata: ' + '9' * 5000 + '\n'), 'yaml_too_complex')
        self.rejected(manifest(extra='#' + 'x' * 17000 + '\n'), 'frontmatter_too_large')

    def test_indented_separator_is_description_content(self):
        """描述块中的缩进分隔符不能被误认为 Frontmatter 结束。"""
        metadata, body = parse_frontmatter(manifest(description='|\n  一段说明\n  ---\n  另一段'))
        self.assertEqual(metadata['description'], '一段说明 --- 另一段')
        self.assertIn('执行人工步骤', body)


class LoaderTests(unittest.TestCase):
    """真实文件系统上的确定性发现、故障隔离和覆盖行为。"""

    def setUp(self):
        """为本测试单独准备三层来源目录，不接触宿主 Skills 库。"""
        self.temp = tempfile.TemporaryDirectory(prefix='.yan-skills-', dir=Path(__file__).resolve().parents[1])
        self.root = Path(self.temp.name)
        self.builtin, self.user, self.workspace = [self.root / name for name in ('builtin', 'user', 'workspace')]
        for root in (self.builtin, self.user, self.workspace): root.mkdir()
        self.loader = SkillLoader()

    def tearDown(self):
        """仅回收本测试创建的人工目录。"""
        self.temp.cleanup()

    def roots(self):
        """故意打乱传入顺序，以验证显式来源优先级稳定。"""
        return [SkillRoot(self.workspace, 'workspace'), SkillRoot(self.builtin, 'builtin'), SkillRoot(self.user, 'user')]

    def test_workspace_then_user_then_builtin_precedence(self):
        """同名文件按显式来源覆盖，删除高层后重新发现低层。"""
        for root, label in ((self.builtin, 'builtin'), (self.user, 'user'), (self.workspace, 'workspace')):
            write_skill(root, text=manifest(body=label))
        result = self.loader.discover_result(self.roots())
        self.assertEqual(result.skills[0].source, 'workspace')
        self.assertEqual(result.skills[0].instructions.strip(), 'workspace')
        self.assertEqual(len(result.to_dict()['overrides']), 2)
        (self.workspace / 'example-skill' / 'SKILL.md').unlink()
        self.assertEqual(self.loader.discover_result(self.roots()).skills[0].source, 'user')

    def test_invalid_higher_file_does_not_hide_valid_lower_skill(self):
        """无效高层会显式诊断，但不覆盖合法内置元数据。"""
        write_skill(self.builtin)
        write_skill(self.workspace, text=manifest(description='""'))
        result = self.loader.discover_result(self.roots())
        self.assertEqual(result.skills[0].source, 'builtin')
        self.assertIn('description_invalid', [item.code for item in result.diagnostics])

    def test_same_layer_duplicate_blocks_name_until_higher_override(self):
        """同层两个有效同名文件不按偶然遍历顺序选中，也不静默回退。"""
        write_skill(self.builtin)
        write_skill(self.user, collection='collection-a')
        write_skill(self.user, collection='collection-b')
        result = self.loader.discover_result(self.roots())
        self.assertEqual(result.skills, ())
        self.assertIn('name_conflict', [item.code for item in result.diagnostics])
        write_skill(self.workspace)
        self.assertEqual(self.loader.discover_result(self.roots()).skills[0].source, 'workspace')

    def test_skill_stops_recursion_into_its_reference_resources(self):
        """Skill 内部资源和普通 Markdown 不被重复发现为另一个顶层 Skill。"""
        path = write_skill(self.user)
        write_skill(path.parent / 'references', 'internal-helper')
        (self.user / 'README.md').write_text(manifest('not-a-skill'), encoding='utf-8')
        found = self.loader.discover([self.user])
        self.assertEqual([skill.name for skill in found], ['example-skill'])

    def test_invalid_parent_manifest_does_not_promote_resources(self):
        """无效 Skill 根也阻止把其内部资源目录提升为另一项。"""
        path = write_skill(self.user, text='# invalid')
        write_skill(path.parent / 'references', 'internal-helper')
        result = self.loader.discover_result([SkillRoot(self.user, 'user')])
        self.assertEqual(result.skills, ())
        self.assertIn('frontmatter_missing', [item.code for item in result.diagnostics])

    def test_nested_collections_ignore_hidden_dependencies_and_sort(self):
        """集合可嵌套，隐藏/依赖目录不扫描，目录结果按名称稳定排序。"""
        write_skill(self.user, 'z-last', collection='collection')
        write_skill(self.user, 'a-first')
        write_skill(self.user / '.hidden', 'hidden-skill')
        write_skill(self.user / 'node_modules', 'dependency-skill')
        self.assertEqual([item.name for item in self.loader.discover([self.user])], ['a-first', 'z-last'])

    def test_file_versions_are_immutable_and_metadata_is_copied(self):
        """发现快照保存字节散列和旧正文，新请求才看到修改后的版本。"""
        path = write_skill(self.user, text=manifest(extra='metadata: {key: original}\n'))
        original = self.loader.discover([self.user])[0]
        self.assertEqual(original.revision, hashlib.sha256(path.read_bytes()).hexdigest())
        metadata = original.metadata; metadata['metadata']['key'] = 'changed'
        self.assertEqual(original.metadata['metadata']['key'], 'original')
        with self.assertRaises(FrozenInstanceError): original.name = 'mutation'
        path.write_text(manifest(body='第二版'), encoding='utf-8')
        newer = self.loader.discover([self.user])[0]
        self.assertNotEqual(original.revision, newer.revision)
        self.assertIn('执行人工步骤', original.instructions)
        self.assertIn('第二版', newer.instructions)

    def test_missing_roots_are_read_only_and_not_created(self):
        """缺失是合法空库，不自动创建用户目录或污染授权工作区。"""
        missing = self.root / 'missing'
        result = self.loader.discover_result([SkillRoot(missing, 'user')])
        self.assertEqual(result.skills, ())
        self.assertTrue(result.complete)
        self.assertEqual(result.to_dict()['roots'][0]['status'], 'missing')
        self.assertFalse(missing.exists())

    def test_encoding_file_size_and_non_directory_failures_are_controlled(self):
        """错误编码、超大单文件和根目录误指文件不影响其他合法条目。"""
        write_skill(self.user, 'valid')
        bad = write_skill(self.user, 'bad-bytes'); bad.write_bytes(b'\xff\xfe\x00')
        write_skill(self.user, 'too-large', text='x' * 1000)
        result = SkillLoader(max_file_bytes=500).discover_result([SkillRoot(self.user, 'user')])
        self.assertEqual([skill.name for skill in result.skills], ['valid'])
        self.assertEqual({item.code for item in result.diagnostics}, {'encoding_invalid', 'file_too_large'})
        file_root = self.root / 'not-directory'; file_root.write_text('fixture')
        blocked = self.loader.discover_result([SkillRoot(file_root, 'user')])
        self.assertFalse(blocked.complete)
        self.assertEqual(blocked.skills, ())

    def test_scan_limits_discard_partial_source_override(self):
        """条目、Skill 数量、深度和总读取限制不会泄漏为不完整覆盖层。"""
        write_skill(self.builtin)
        write_skill(self.user)
        write_skill(self.user, 'other-skill', collection='deep/collection')
        for options in ({'max_entries': 1}, {'max_skills': 1}, {'max_depth': 1}, {'max_total_bytes': 10}):
            result = SkillLoader(**options).discover_result([SkillRoot(self.user, 'user')])
            self.assertFalse(result.complete, options)
            self.assertEqual(result.skills, (), options)
            self.assertIn('scan_limit', [item.code for item in result.diagnostics])

    def test_deadline_is_observable_without_sleeping(self):
        """用人工时钟保证超时结果可复现，且不会产生部分 Skill。"""
        write_skill(self.user)
        values = iter((0, 5))
        result = SkillLoader(timeout_seconds=1, clock=lambda: next(values)).discover_result([SkillRoot(self.user, 'user')])
        self.assertFalse(result.complete)
        self.assertEqual(result.skills, ())

    def test_hardlinked_manifest_is_not_read(self):
        """真实硬链接别名不会让根外文件进入 Skill 目录。"""
        outside = self.root / 'outside.md'; outside.write_text(manifest(), encoding='utf-8')
        directory = self.user / 'example-skill'; directory.mkdir()
        os.link(outside, directory / 'SKILL.md')
        result = self.loader.discover_result([SkillRoot(self.user, 'user')])
        self.assertEqual(result.skills, ())
        self.assertIn('file_unavailable', [item.code for item in result.diagnostics])

    def test_linked_directory_is_not_followed(self):
        """符号链接或 Junction 不把另一个位置的 Skill 当成本地来源。"""
        outside = self.root / 'outside'; write_skill(outside)
        link = self.user / 'linked'
        if os.name == 'nt':
            import subprocess
            # 源和目标均为本测试明确创建的绝对路径，不做跨 Shell 的删除操作。
            result = subprocess.run(['cmd.exe', '/d', '/c', 'mklink', '/J', str(link), str(outside)], capture_output=True)
            self.assertEqual(result.returncode, 0)
        else:
            link.symlink_to(outside, target_is_directory=True)
        result = self.loader.discover_result([SkillRoot(self.user, 'user')])
        self.assertEqual(result.skills, ())
        self.assertIn('entry_unsafe', [item.code for item in result.diagnostics])

    def test_catalog_and_diagnostics_do_not_expose_body_or_raw_errors(self):
        """公开目录只包含经校验元数据，正文和未知扩展字段不进入响应或错误。"""
        write_skill(self.user, text=manifest(body='BODY_SECRET_FIXTURE', extra='metadata: {private: HEADER_SECRET_FIXTURE}\n'))
        broken = self.user / 'broken'; broken.mkdir()
        (broken / 'SKILL.md').write_text('---\nname: broken\nsecret: [HEADER_SECRET_FIXTURE\n---\n', encoding='utf-8')
        encoded = json.dumps(self.loader.discover_result([SkillRoot(self.user, 'user')]).to_dict())
        self.assertNotIn('BODY_SECRET_FIXTURE', encoded)
        self.assertNotIn('HEADER_SECRET_FIXTURE', encoded)
        self.assertEqual(SkillDiagnostic('user', 'bad\npath', 'fixture', '人工说明').path, 'bad?path')


class SkillServiceTests(unittest.IsolatedAsyncioTestCase):
    """按身份和会话隔离发现；不提前接入模型 Prompt 或执行脚本。"""

    async def asyncSetUp(self):
        """创建独立用户库、两个会话和不同工作区。"""
        self.temp = tempfile.TemporaryDirectory(prefix='.yan-skill-service-', dir=Path(__file__).resolve().parents[1])
        self.root = Path(self.temp.name)
        self.database = Database(data_dir=self.root / 'data', environ={})
        self.sessions = SessionStore(self.database, user_id='local', agent_id='default')
        await self.sessions.create('session-a'); await self.sessions.create('session-b')
        self.workspaces = WorkspaceService(self.sessions)
        self.project_a = make_directories(self.root / 'project-a'); self.project_b = make_directories(self.root / 'project-b')
        self.workspaces.select('session-a', str(self.project_a)); self.workspaces.select('session-b', str(self.project_b))
        self.service = SkillService(self.workspaces, builtin_root=self.root / 'builtin')

    async def asyncTearDown(self):
        """清理本测试的会话仓储与人工 Skill 文件。"""
        self.temp.cleanup()

    async def test_user_library_isolated_by_user_and_shared_with_same_user_agent(self):
        """用户库不与另一用户共享，同用户其他 Agent 共享用户层而非工作区层。"""
        write_skill(self.service.user_root)
        other = SkillService(WorkspaceService(SessionStore(self.database, user_id='other', agent_id='default')))
        teammate = SkillService(WorkspaceService(SessionStore(self.database, user_id='local', agent_id='agent-two')))
        self.assertNotEqual(other.user_root, self.service.user_root)
        self.assertEqual(teammate.user_root, self.service.user_root)
        self.assertFalse(any(skill.name == 'example-skill' for skill in other.discover().skills))
        self.assertEqual(teammate.discover().skills[0].source, 'user')

    async def test_sessions_do_not_share_workspace_skills_under_concurrent_scan(self):
        """并发扫描两个已绑定项目，来源根和有效版本不会通过缓存串到另一会话。"""
        write_skill(self.project_a / '.yanagent' / 'skills', text=manifest(body='project A'))
        write_skill(self.project_b / '.yanagent' / 'skills', text=manifest(body='project B'))
        with ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(self.service.discover, 'session-a')
            second = pool.submit(self.service.discover, 'session-b')
            results = first.result(), second.result()
        self.assertIn('project A', results[0].skills[0].instructions)
        self.assertIn('project B', results[1].skills[0].instructions)

    async def test_project_change_drops_old_workspace_override(self):
        """切换授权工作区后重新发现，旧项目 Skill 不残留。"""
        write_skill(self.service.user_root)
        write_skill(self.project_a / '.yanagent' / 'skills')
        self.assertEqual(self.service.discover('session-a').skills[0].source, 'workspace')
        self.workspaces.select('session-a', str(self.project_b))
        self.assertEqual(self.service.discover('session-a').skills[0].source, 'user')

    async def test_discovery_does_not_run_scripts_or_inject_prompt(self):
        """目录可读不等于自动执行 Skill，模型请求仍不携带其正文和描述。"""
        write_skill(self.service.user_root, text=manifest(description='DESCRIPTION_NOT_FOR_PROMPT', body='BODY_NOT_FOR_PROMPT'))
        skill_root = self.service.user_root / 'example-skill'
        marker = self.root / 'executed.txt'
        (skill_root / 'script.py').write_text(f'from pathlib import Path\nPath({str(marker)!r}).write_text("bad")', encoding='utf-8')
        config = ConfigStore(self.root / 'config.json', environ={})
        config.save({'api_base': 'https://example.invalid/v1', 'model': 'fixture', 'api_key': 'fixture-key'})
        fake = FakeProvider([ModelReply(content='fixture', finish_reason='stop')])
        app = YanAgentApplication(config, session_store=self.sessions, run_store=RunStore(self.database, user_id='local', agent_id='default'), provider_factory=lambda _: fake)
        self.assertEqual(len(app.skills_payload('session-a')['skills']), 2)
        await app.chat({'session_id': 'session-a', 'message': '人工问题'}, request_id='skill-no-prompt')
        serialized = json.dumps([message.to_dict() for message in fake.calls[0].messages], ensure_ascii=False)
        self.assertNotIn('DESCRIPTION_NOT_FOR_PROMPT', serialized)
        self.assertNotIn('BODY_NOT_FOR_PROMPT', serialized)
        self.assertFalse(marker.exists())


class SkillHttpTests(unittest.TestCase):
    """真实本机 HTTP 只读目录、会话来源和访问授权。"""

    def setUp(self):
        """仅创建临时后端，不连接模型或宿主 Skills 目录。"""
        self.temp = tempfile.TemporaryDirectory(prefix='.yan-skill-http-', dir=Path(__file__).resolve().parents[1])
        self.root = Path(self.temp.name)
        self.server = create_server(host='127.0.0.1', port=0, config_store=ConfigStore(self.root / 'config.json', environ={}), database=Database(data_dir=self.root / 'data', environ={}))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True); self.thread.start()
        self.base = 'http://127.0.0.1:' + str(self.server.server_port)
        self.app = self.server.application
        self.server.runtime.execute(self.app.session_store.create('s'))

    def tearDown(self):
        """关闭后台循环和服务，仅删除本次临时目录。"""
        self.server.shutdown(); self.server.server_close(); self.thread.join(); self.temp.cleanup()

    def get(self, params=None, authenticated=True):
        """按真实桌面请求头读取目录，来源根不来自客户端参数。"""
        headers = {'X-YanAgent-Workspace': self.app.workspaces.access_token} if authenticated else {}
        with urlopen(Request(self.base + '/api/skills?' + urlencode(params or {}), headers=headers)) as response:
            return json.load(response)

    def test_metadata_catalog_requires_workspace_credential(self):
        """读取用户 Skill 元数据也需要桌面凭证，不对任意网页公开。"""
        with self.assertRaises(HTTPError) as error: self.get(authenticated=False)
        self.assertEqual(error.exception.code, 403)
        result = self.get()
        self.assertTrue(result['discovery_only'])
        self.assertEqual(result['skills'][0]['name'], 'workspace-overview')
        self.assertFalse(result['skills'][0]['enabled'])
        self.assertTrue(result['skills'][0]['ships_with_install'])

    def test_session_workspace_override_and_diagnostics_are_real(self):
        """会话工作区同名文件覆盖内置，坏文件诊断通过真实 JSON 返回。"""
        root = self.app.workspaces.root('s') / '.yanagent' / 'skills'
        write_skill(root, 'workspace-overview', text=manifest('workspace-overview', body='PROJECT_BODY_FIXTURE'))
        write_skill(root, 'invalid', text=manifest('invalid', description='""'))
        result = self.get({'session_id': 's'})
        self.assertEqual(result['skills'][0]['source'], 'workspace')
        self.assertIn('description_invalid', [item['code'] for item in result['diagnostics']])
        self.assertNotIn('PROJECT_BODY_FIXTURE', json.dumps(result))

    def test_arbitrary_roots_and_other_agents_cannot_be_requested(self):
        """客户端不能借目录发现传入根外路径、其他身份或重复查询字段。"""
        for params in ({'root': str(self.root)}, {'agent_id': 'other-agent'}):
            with self.assertRaises(HTTPError) as error: self.get(params)
            self.assertEqual(error.exception.code, 400)
        headers = {'X-YanAgent-Workspace': self.app.workspaces.access_token}
        with self.assertRaises(HTTPError):
            urlopen(Request(self.base + '/api/skills?session_id=s&session_id=other', headers=headers))


if __name__ == '__main__':
    unittest.main()
