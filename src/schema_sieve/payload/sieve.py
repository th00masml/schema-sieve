import copy
import json
import re
from schema_sieve.config import SieveConfig, PruningReport
from schema_sieve.tokens import count_tokens
from .sanitizer import sanitize
from .arrays import summarize_arrays


def _serialize(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)


def sieve_payload(payload, query="", config=None):
    config = config or SieveConfig()
    report = PruningReport()
    data = copy.deepcopy(payload)
    report.original_tokens = count_tokens(_serialize(data))
    data = summarize_arrays(sanitize(data, config, report), config, report)
    query_tokens = set(re.findall(r"[a-zA-Z0-9_]+", query.lower()))

    def leaves(obj, path=()):
        if isinstance(obj, dict):
            for k, v in obj.items():
                yield from leaves(v, path + (k,))
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                yield from leaves(v, path + (i,))
        else:
            text = " ".join(map(str, path)) + " " + str(obj)
            words = set(re.findall(r"[a-zA-Z0-9_]+", text.lower()))
            yield (len(query_tokens & words), path)

    def remove(obj, path):
        node = obj
        for part in path[:-1]:
            node = node[part]
        if isinstance(node, list):
            node.pop(path[-1])
        else:
            node.pop(path[-1], None)

    while count_tokens(_serialize(data)) > config.token_budget:
        candidates = sorted(leaves(data), key=lambda pair: (pair[0], str(pair[1])))
        if not candidates:
            break
        remove(data, candidates[0][1])
        report.removed_leaves += 1
        data = sanitize(data, config, report)
    report.final_tokens = count_tokens(_serialize(data))
    return data, report
