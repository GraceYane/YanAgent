"""本地 Skill 发现与元数据接口；Prompt 和生命周期按后续阶段接入。"""

from .loader import Skill, SkillRoot, SkillLoader, SkillDiscovery, SkillDiagnostic
from .frontmatter import SkillValidationError, parse_frontmatter
from .service import SkillService

__all__ = ['Skill', 'SkillRoot', 'SkillLoader', 'SkillDiscovery', 'SkillDiagnostic',
           'SkillValidationError', 'parse_frontmatter', 'SkillService']
