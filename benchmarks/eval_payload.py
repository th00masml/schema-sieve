import json
import random
import statistics
import time
from schema_sieve import sieve_payload, SieveConfig


def _path_exists(data, path):
    try:
        for part in path:
            data = data[part]
        return True
    except (KeyError, IndexError, TypeError):
        return False


def evaluate(seed=42):
    rng = random.Random(seed)
    payloads = []
    for j in range(10):
        rows = [{"id": i, "score": rng.randint(0, 100), "label": "record" * 8, "active": i % 2 == 0} for i in range(80)]
        payloads.append(({"request_id": f"req-{j}", "status": "ok", "rows": rows}, [("request_id",), ("status",), ("rows", "_truncated", "total")]))
    output = {"seed": seed, "payloads": len(payloads), "records_per_payload": 80}
    for budget in (800, 1500):
        survival, reduction, latencies = [], [], []
        for data, required_json_paths in payloads:
            start = time.perf_counter()
            result, report = sieve_payload(data, "status request_id", SieveConfig(token_budget=budget))
            latencies.append((time.perf_counter() - start) * 1000)
            survival.append(sum(_path_exists(result, p) for p in required_json_paths) / len(required_json_paths))
            reduction.append(report.reduction_percent)
        output[f"path_survival_rate_{budget}"] = round(statistics.mean(survival), 4)
        output[f"token_reduction_percent_{budget}"] = round(statistics.mean(reduction), 2)
        output[f"latency_p95_ms_{budget}"] = round(sorted(latencies)[int(0.95 * (len(latencies) - 1))], 4)
    return output


if __name__ == "__main__":
    print(evaluate())
