from collections import Counter
from .schema_index import index_schema, schema_fields, tokenize


def prune_tools(tools, query, top_k=10, recent_tools=None, recent_boost=0.25) -> list[dict]:
    if top_k < 0:
        raise ValueError("top_k must be nonnegative")
    if len(tools) <= top_k or (not query.strip() and not recent_tools):
        return list(tools[:top_k])
    q = Counter(tokenize(query))
    recent = set(recent_tools or ())

    def score(tool):
        fields = index_schema(tool)
        name = schema_fields(tool)[0]
        weighted = sum(weight * sum(min(q[t], n) for t, n in Counter(fields[field]).items()) for field, weight in (("name", 3), ("description", 1), ("parameters", 1)))
        return weighted + (recent_boost if name in recent else 0), name

    return sorted(tools, key=lambda t: (-score(t)[0], score(t)[1]))[:top_k]
