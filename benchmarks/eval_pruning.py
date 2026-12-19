import random
import statistics
import time
from schema_sieve import prune_tools

DOMAINS = ["weather", "invoice", "calendar", "travel", "inventory", "email", "finance", "maps", "health", "music"]


def evaluate(seed=42):
    rng = random.Random(seed)
    tools = [{"name": f"{domain}_{action}", "description": f"{action} {domain} records", "parameters": {"properties": {"identifier": {"description": f"{domain} identifier"}}}} for domain in DOMAINS for action in ("find", "create", "update", "delete")]
    queries = []
    for _ in range(20):
        tool = rng.choice(tools)
        queries.append((tool["name"].replace("_", " "), {tool["name"]}))
    output = {"seed": seed, "catalog_size": len(tools), "queries": len(queries)}
    for k in (5, 10, 15):
        recalls, latencies = [], []
        for query, expected in queries:
            start = time.perf_counter()
            selected = prune_tools(tools, query, top_k=k)
            latencies.append((time.perf_counter() - start) * 1000)
            recalls.append(len({t["name"] for t in selected} & expected) / len(expected))
        output[f"recall_at_{k}"] = round(statistics.mean(recalls), 4)
        output[f"latency_p95_ms_at_{k}"] = round(sorted(latencies)[int(0.95 * (len(latencies) - 1))], 4)
    return output


if __name__ == "__main__":
    print(evaluate())
