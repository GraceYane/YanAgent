"""保守的相邻工具分组：只并行明确许可且无结果引用的只读调用。"""

import json


def next_tool_batch(calls, start, tools, limit=4):
    """保留调用顺序和副作用屏障，重复参数或依赖标记不进入同一并行组。"""
    batch, fingerprints = [], set()
    identifiers = [call.id for call in calls]
    for index in range(start, min(len(calls), start + limit)):
        call = calls[index]
        definition = tools.get(call.name)
        arguments = json.dumps(call.arguments, ensure_ascii=False, sort_keys=True)
        has_reference = any(identifier in arguments for identifier in identifiers) or any(
            marker in arguments for marker in ('"$ref"', '"depends_on"', '${tool:', '${result:'))
        eligible = (definition is not None and definition.parallel_safe and definition.read_only
                    and not definition.requires_confirmation and definition.risk_level == 'low' and not has_reference)
        fingerprint = call.name + ':' + arguments
        if not eligible or fingerprint in fingerprints:
            return batch or [(index, call)]
        batch.append((index, call))
        fingerprints.add(fingerprint)
    return batch
