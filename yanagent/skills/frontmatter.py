"""受限 YAML Frontmatter：只解析数据，不执行标签、别名或文件中的指令。"""

import json
import math
import re

import yaml

MAX_HEADER_BYTES = 16 * 1024
NAME_PATTERN = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
MESSAGES = {
    'frontmatter_missing': 'SKILL.md 必须以 --- Frontmatter 开始。',
    'frontmatter_unclosed': 'Frontmatter 缺少结束分隔行。',
    'frontmatter_too_large': 'Frontmatter 超过 16 KiB 上限。',
    'file_too_large': 'SKILL.md 文件超过配置的字节上限。',
    'yaml_invalid': 'Frontmatter YAML 语法或字段类型无效。',
    'yaml_duplicate_key': 'Frontmatter 不允许重复字段。',
    'yaml_references': 'Frontmatter 不支持 YAML 锚点或别名。',
    'yaml_tags': 'Frontmatter 不支持显式 YAML 标签。',
    'yaml_too_complex': 'Frontmatter 嵌套或节点数量超过限制。',
    'name_invalid': 'name 必须为 1～64 位小写字母、数字及单个连字符组成的名称。',
    'name_mismatch': 'name 必须与 SKILL.md 所在目录名称一致。',
    'description_invalid': 'description 必须是非空、最多 1024 字符的文本。',
    'version_invalid': '可选 version 必须是最多 80 位的版本字符串。',
}


class SkillValidationError(ValueError):
    """仅公开稳定代码和中文说明，不把 YAML 原文或解析器异常写入日志。"""

    def __init__(self, code):
        """保存可被目录诊断使用的固定错误码。"""
        self.code = code
        super().__init__(MESSAGES[code])


class SkillYamlLoader(yaml.SafeLoader):
    """在 SafeLoader 上额外拒绝重复键及非字符串键。"""

    def construct_mapping(self, node, deep=False):
        """逐项构造映射，避免后一个同名字段静默覆盖前一个。"""
        mapping = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if type(key) is not str or not key:
                raise SkillValidationError('yaml_invalid')
            if key in mapping:
                raise SkillValidationError('yaml_duplicate_key')
            mapping[key] = self.construct_object(value_node, deep=deep)
        return mapping


def _json_metadata(value, depth=0, count=None):
    """限制元数据为有界 JSON 类型，拒绝日期对象、无限数字及隐式扩张。"""
    count = [0] if count is None else count
    count[0] += 1
    if depth > 12 or count[0] > 2048:
        raise SkillValidationError('yaml_too_complex')
    if value is None or type(value) in (str, bool, int):
        return
    if type(value) is float and math.isfinite(value):
        return
    if type(value) is list:
        for item in value:
            _json_metadata(item, depth + 1, count)
        return
    if type(value) is dict and all(type(key) is str for key in value):
        for item in value.values():
            _json_metadata(item, depth + 1, count)
        return
    raise SkillValidationError('yaml_invalid')


def parse_frontmatter(text, *, directory_name=None):
    """分离 YAML 与正文，校验必填字段，返回元数据副本及未注入的指令正文。"""
    text = text.removeprefix('\ufeff').replace('\r\n', '\n')
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].rstrip('\n \t') != '---':
        raise SkillValidationError('frontmatter_missing')
    header, size = [], 0
    for index, line in enumerate(lines[1:], 1):
        if line.rstrip('\n \t') == '---':
            body = ''.join(lines[index + 1:])
            break
        size += len(line.encode('utf-8'))
        if size > MAX_HEADER_BYTES:
            raise SkillValidationError('frontmatter_too_large')
        header.append(line)
    else:
        raise SkillValidationError('frontmatter_unclosed')
    header_text = ''.join(header)
    try:
        depth = events = 0
        for event in yaml.parse(header_text, Loader=SkillYamlLoader):
            events += 1
            if events > 2048:
                raise SkillValidationError('yaml_too_complex')
            if isinstance(event, yaml.events.ScalarEvent) and len(event.value) > 4096:
                raise SkillValidationError('yaml_too_complex')
            if isinstance(event, yaml.events.AliasEvent) or getattr(event, 'anchor', None) is not None:
                raise SkillValidationError('yaml_references')
            if getattr(event, 'tag', None) is not None:
                raise SkillValidationError('yaml_tags')
            if isinstance(event, (yaml.events.MappingStartEvent, yaml.events.SequenceStartEvent)):
                depth += 1
                if depth > 12:
                    raise SkillValidationError('yaml_too_complex')
            elif isinstance(event, (yaml.events.MappingEndEvent, yaml.events.SequenceEndEvent)):
                depth -= 1
        metadata = yaml.load(header_text, Loader=SkillYamlLoader)
    except SkillValidationError:
        raise
    except (yaml.YAMLError, ValueError, OverflowError, RecursionError):
        raise SkillValidationError('yaml_invalid') from None
    if type(metadata) is not dict:
        raise SkillValidationError('yaml_invalid')
    _json_metadata(metadata)
    name, description = metadata.get('name'), metadata.get('description')
    if type(name) is not str or not 1 <= len(name) <= 64 or NAME_PATTERN.fullmatch(name) is None:
        raise SkillValidationError('name_invalid')
    if directory_name is not None and name != directory_name:
        raise SkillValidationError('name_mismatch')
    if type(description) is not str or not description.strip() or len(description.strip()) > 1024 or any(
            (ord(char) < 32 and char not in '\r\n\t') or ord(char) == 127 for char in description):
        raise SkillValidationError('description_invalid')
    metadata['description'] = ' '.join(description.split())
    if 'version' in metadata and (type(metadata['version']) is not str or
            re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._+\-]{0,79}', metadata['version']) is None):
        raise SkillValidationError('version_invalid')
    # 通过 JSON 再复制一次，调用者无法修改解析器内部状态。
    return json.loads(json.dumps(metadata, ensure_ascii=False, allow_nan=False)), body
