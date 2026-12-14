"""本地 Skill 发现：有界扫描、元数据校验、版本散列和确定性来源覆盖。"""

import hashlib
import json
import logging
import os
import stat
import time
from dataclasses import dataclass, field
from pathlib import Path

from yanagent.workspace_paths import WorkspaceError, clean_absolute, locked_path, safe_stat
from .frontmatter import SkillValidationError, parse_frontmatter

LOGGER = logging.getLogger('yanagent.skills')
PRIORITIES = {'builtin': 0, 'custom': 1, 'user': 2, 'workspace': 3}
IGNORED = {'node_modules', 'venv', '__pycache__'}


@dataclass(frozen=True, slots=True)
class SkillRoot:
    """由可信应用提供的发现目录；来源决定覆盖优先级，不由文件声明。"""

    path: Path
    source: str = 'custom'

    def __post_init__(self):
        """规范输入类型并拒绝未知来源，不在初始化时创建目录。"""
        if self.source not in PRIORITIES:
            raise ValueError('Skill 来源必须是 builtin、user、workspace 或 custom')
        object.__setattr__(self, 'path', Path(self.path))


@dataclass(frozen=True, slots=True)
class Skill:
    """保存发现时的不可变文件版本；正文仅保存在后端，不自动进入 Prompt。"""

    name: str
    description: str
    instructions: str = field(repr=False)
    root: Path
    source: str = 'custom'
    revision: str = ''
    metadata_json: str = field(default='{}', repr=False)

    @property
    def file_path(self):
        """返回此版本对应的 SKILL.md 文件位置。"""
        return self.root / 'SKILL.md'

    @property
    def metadata(self):
        """返回独立元数据副本，避免上层修改污染发现快照。"""
        return json.loads(self.metadata_json)

    def catalog_entry(self):
        """只导出目录元数据，不把正文或未实现的生命周期能力写成已启用。"""
        return {'name': self.name, 'description': self.description, 'source': self.source,
                'version': self.metadata.get('version') or self.revision[:12], 'revision': self.revision,
                'root': str(self.root), 'file_path': str(self.file_path), 'enabled': False,
                'ships_with_install': self.source == 'builtin', 'deletable': False, 'discovery_only': True}


@dataclass(frozen=True, slots=True)
class SkillDiagnostic:
    """保存不包含文件原文的结构化诊断，供桌面或开发日志解释跳过原因。"""

    source: str
    path: str
    code: str
    message: str

    def __post_init__(self):
        """清理不可信文件名中的控制字符，防止诊断或日志被伪造为多行。"""
        object.__setattr__(self, 'path', ''.join('?' if ord(char) < 32 or ord(char) == 127 else char for char in self.path))

    def to_dict(self):
        """序列化安全诊断字段，不携带异常对象。"""
        return {'source': self.source, 'path': self.path, 'code': self.code, 'message': self.message}


@dataclass(frozen=True, slots=True)
class SkillDiscovery:
    """隔离每次扫描的结果、诊断及覆盖记录，避免并发会话共享可变目录。"""

    skills: tuple[Skill, ...]
    diagnostics: tuple[SkillDiagnostic, ...]
    overrides_json: str
    roots_json: str
    complete: bool

    def to_dict(self):
        """导出当前发现结果，正文和任意 Frontmatter 扩展字段不公开。"""
        return {'status': 'success', 'skills': [skill.catalog_entry() for skill in self.skills],
                'diagnostics': [item.to_dict() for item in self.diagnostics],
                'overrides': json.loads(self.overrides_json), 'roots': json.loads(self.roots_json),
                'complete': self.complete, 'discovery_only': True}


class ScanLimitError(ValueError):
    """标记本来源扫描未完成，不能把不确定的部分结果当作完整覆盖层。"""


class SkillLoader:
    """扫描可信目录内的 SKILL.md，拒绝链接，按来源和同层冲突规则选择版本。"""

    def __init__(self, *, max_file_bytes=256 * 1024, max_entries=1024, max_skills=128,
                 max_depth=6, max_total_bytes=2 * 1024 * 1024, timeout_seconds=3, clock=time.monotonic):
        """设置每来源的读取、遍历和时间上限；测试可注入时钟复现期限。"""
        for value in (max_file_bytes, max_entries, max_skills, max_depth, max_total_bytes):
            if type(value) is not int or value < 1:
                raise ValueError('Skill 扫描上限必须为正整数')
        if type(timeout_seconds) not in (int, float) or not 0 < timeout_seconds <= 60 or not callable(clock):
            raise ValueError('Skill 扫描期限必须在 0～60 秒之间且提供可调用时钟')
        self.max_file_bytes, self.max_entries, self.max_skills = max_file_bytes, max_entries, max_skills
        self.max_depth, self.max_total_bytes = max_depth, max_total_bytes
        self.timeout_seconds, self.clock = timeout_seconds, clock

    def _read(self, path):
        """在固定文件句柄内读取有限 UTF-8 字节，读前读后核对文件版本。"""
        with locked_path(path) as fd:
            before = os.fstat(fd)
            if before.st_size > self.max_file_bytes:
                raise SkillValidationError('file_too_large')
            data = bytearray()
            while True:
                chunk = os.read(fd, min(65536, self.max_file_bytes + 1 - len(data)))
                if not chunk:
                    break
                data.extend(chunk)
                if len(data) > self.max_file_bytes:
                    raise SkillValidationError('file_too_large')
            after = os.fstat(fd)
            if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns) or len(data) != after.st_size:
                raise WorkspaceError()
        if b'\x00' in data:
            raise UnicodeError()
        return bytes(data)

    def _scan_root(self, location, diagnostics):
        """确定性遍历一个来源；遇到 Skill 根就停止扫描其内部参考资源。"""
        root = clean_absolute(str(location.path.expanduser().absolute()))
        if not os.path.lexists(root):
            return [], {'source': location.source, 'path': str(root), 'status': 'missing'}, True
        found, pending = [], [(root, 0)]
        deadline, entries_seen, total_bytes = self.clock() + self.timeout_seconds, 0, 0
        try:
            while pending:
                if self.clock() >= deadline:
                    raise ScanLimitError('扫描超过时间限制。')
                directory, depth = pending.pop()
                with locked_path(directory, directory=True) as fd:
                    with os.scandir(directory if os.name == 'nt' else fd) as iterator:
                        names = []
                        for entry in iterator:
                            if self.clock() >= deadline:
                                raise ScanLimitError('扫描超过时间限制。')
                            entries_seen += 1
                            if entries_seen > self.max_entries:
                                raise ScanLimitError('扫描目录条目超过限制。')
                            names.append(entry.name)
                names.sort()
                manifests = [name for name in names if name.casefold() == 'skill.md']
                if manifests:
                    path = directory / manifests[0]
                    relative = str(path.relative_to(root))
                    if manifests != ['SKILL.md']:
                        diagnostics.append(SkillDiagnostic(location.source, relative, 'manifest_case', '清单文件名必须准确为 SKILL.md。'))
                        continue
                    if len(found) >= self.max_skills:
                        raise ScanLimitError('Skill 数量超过限制。')
                    try:
                        raw = self._read(path)
                        if self.clock() >= deadline:
                            raise ScanLimitError('扫描超过时间限制。')
                        total_bytes += len(raw)
                        if total_bytes > self.max_total_bytes:
                            raise ScanLimitError('本来源读取总字节超过限制。')
                        metadata, instructions = parse_frontmatter(raw.decode('utf-8-sig'), directory_name=directory.name)
                        found.append(Skill(metadata['name'], metadata['description'], instructions, directory,
                            location.source, hashlib.sha256(raw).hexdigest(), json.dumps(metadata, ensure_ascii=False, allow_nan=False)))
                    except SkillValidationError as error:
                        diagnostics.append(SkillDiagnostic(location.source, relative, error.code, str(error)))
                    except UnicodeError:
                        diagnostics.append(SkillDiagnostic(location.source, relative, 'encoding_invalid', 'SKILL.md 必须是无零字节的 UTF-8 文本。'))
                    except (WorkspaceError, OSError):
                        diagnostics.append(SkillDiagnostic(location.source, relative, 'file_unavailable', '文件不可访问、存在链接或读取时已变化。'))
                    continue
                children = []
                for name in names:
                    if name.startswith('.') or name in IGNORED:
                        continue
                    path = directory / name
                    try:
                        info = safe_stat(path)
                    except (WorkspaceError, OSError):
                        diagnostics.append(SkillDiagnostic(location.source, str(path.relative_to(root)), 'entry_unsafe', '已跳过不可访问、链接或特殊目录条目。'))
                        continue
                    if stat.S_ISDIR(info.st_mode):
                        if depth >= self.max_depth:
                            raise ScanLimitError('扫描目录深度超过限制。')
                        children.append((path, depth + 1))
                pending.extend(reversed(children))
        except (ScanLimitError, WorkspaceError, OSError) as error:
            code = 'scan_limit' if isinstance(error, ScanLimitError) else 'root_unavailable'
            message = str(error) if isinstance(error, ScanLimitError) else '来源目录不可访问或存在链接。'
            diagnostics.append(SkillDiagnostic(location.source, '.', code, message))
            return [], {'source': location.source, 'path': str(root), 'status': 'incomplete'}, False
        return found, {'source': location.source, 'path': str(root), 'status': 'scanned'}, True

    def discover_result(self, roots):
        """合并各来源，工作区覆盖用户再覆盖内置；同层重名不会任意选取。"""
        locations = [item if isinstance(item, SkillRoot) else SkillRoot(Path(item)) for item in roots]
        locations.sort(key=lambda item: PRIORITIES[item.source])
        diagnostics, reports, overrides, selected = [], [], [], {}
        complete = True
        # 相同优先级的多个目录属于一个来源层，统一检查同层重名。
        for priority in sorted({PRIORITIES[item.source] for item in locations}):
            candidates = {}
            for location in locations:
                if PRIORITIES[location.source] != priority:
                    continue
                try:
                    skills, report, scanned = self._scan_root(location, diagnostics)
                except WorkspaceError:
                    diagnostics.append(SkillDiagnostic(location.source, '.', 'root_invalid', '来源根路径无效。'))
                    skills, report, scanned = [], {'source': location.source, 'path': '', 'status': 'invalid'}, False
                reports.append(report)
                complete = complete and scanned
                for skill in skills:
                    candidates.setdefault(skill.name, []).append(skill)
            for name, matches in sorted(candidates.items()):
                if len(matches) > 1:
                    selected.pop(name, None)
                    diagnostics.append(SkillDiagnostic(matches[0].source, name, 'name_conflict', '同一来源层存在多个同名 Skill，已阻止该名称及下层回退；更高层可显式覆盖。'))
                    continue
                skill = matches[0]
                previous = selected.get(name)
                if previous is not None:
                    overrides.append({'name': name, 'winner_source': skill.source, 'shadowed_source': previous.source,
                                      'winner_path': str(skill.file_path), 'shadowed_path': str(previous.file_path)})
                selected[name] = skill
        for item in diagnostics:
            LOGGER.warning('[loader.py][SkillLoader.discover_result] Skill 发现诊断，source=%s，code=%s，相对位置=%s', item.source, item.code, item.path)
        LOGGER.info('[loader.py][SkillLoader.discover_result] 本地发现完成，来源=%d，有效=%d，覆盖=%d，诊断=%d，完整=%s',
                    len(locations), len(selected), len(overrides), len(diagnostics), complete)
        return SkillDiscovery(tuple(selected[name] for name in sorted(selected)), tuple(diagnostics),
                              json.dumps(overrides, ensure_ascii=False), json.dumps(reports, ensure_ascii=False), complete)

    def discover(self, roots: list[Path]) -> list[Skill]:
        """保留简洁发现入口；需要覆盖和错误明细时使用 discover_result。"""
        return list(self.discover_result(roots).skills)

    def render_for_prompt(self, skills: list[Skill]) -> str:
        """Prompt 的元数据选择和按需注入由后续 P07-02 实现。"""
        raise NotImplementedError('P07-02 尚未接入 Skill Prompt，当前只提供本地发现。')

    def install(self, archive: Path, destination: Path) -> Skill:
        """压缩包安装与授权执行由后续生命周期/安装校验阶段实现。"""
        raise NotImplementedError('P07-03/P07-04 尚未接入 Skill 安装。')
