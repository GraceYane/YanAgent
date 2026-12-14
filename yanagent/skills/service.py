"""将本地 Skill 目录绑定应用身份及当前授权会话工作区。"""

import hashlib
from pathlib import Path

from .loader import SkillLoader, SkillRoot


class SkillService:
    """为只读目录提供固定三层来源，不接受 HTTP 指定任意扫描根。"""

    def __init__(self, workspaces, *, builtin_root=None, loader=None):
        """使用应用数据目录隔离用户库，内置路径可供人工夹具注入。"""
        self.workspaces = workspaces
        self.loader = loader if loader is not None else SkillLoader()
        self.builtin_root = Path(builtin_root) if builtin_root is not None else Path(__file__).parent / 'builtin'
        user_scope = hashlib.sha256(workspaces.owner[0].encode()).hexdigest()[:24]
        self.user_root = workspaces.database.data_dir / 'skills' / user_scope

    def discover(self, session_id=''):
        """在工作区关联锁内扫描当前来源，避免并发换项目导致结果串用。"""
        with self.workspaces._lock:
            root = self.workspaces.root(session_id)
            return self.loader.discover_result([
                SkillRoot(self.builtin_root, 'builtin'), SkillRoot(self.user_root, 'user'),
                SkillRoot(root / '.yanagent' / 'skills', 'workspace'),
            ])
