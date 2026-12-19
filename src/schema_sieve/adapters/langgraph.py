import copy
import functools
import json
from schema_sieve.payload import sieve_payload
from schema_sieve.config import PruningReport


def _convert(value, query, config):
    if isinstance(value, (dict, list)):
        result, report = sieve_payload(value, query, config)
        return result, report
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except (ValueError, TypeError):
            return value, PruningReport()
        if isinstance(parsed, (dict, list)):
            result, report = sieve_payload(parsed, query, config)
            return json.dumps(result, ensure_ascii=False), report
    return value, PruningReport()


def make_sieve_tool_wrapper(tool_fn, query_getter=None, config=None):
    @functools.wraps(tool_fn)
    def wrapped(*args, **kwargs):
        value = tool_fn(*args, **kwargs)
        query = query_getter(*args, **kwargs) if query_getter else ""
        return _convert(value, query, config)[0]
    return wrapped


def sieve_tool_messages(messages, query="", config=None):
    result = []
    total = PruningReport()
    for message in messages:
        item = copy.deepcopy(message)
        kind = item.get("type", item.get("role")) if isinstance(item, dict) else getattr(item, "type", None)
        if kind == "tool":
            content = item.get("content") if isinstance(item, dict) else getattr(item, "content", None)
            converted, report = _convert(content, query, config)
            if isinstance(item, dict):
                item["content"] = converted
            else:
                setattr(item, "content", converted)
            total.merge(report)
        result.append(item)
    return result, total
