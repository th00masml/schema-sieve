import statistics
from schema_sieve.config import SieveConfig, PruningReport


def _magnitude(value):
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, (int, float)):
        return abs(value)
    if isinstance(value, str):
        return len(value)
    if isinstance(value, dict):
        return max((_magnitude(v) for v in value.values()), default=0)
    return len(str(value))


def _profile(items):
    columns = {}
    for item in items:
        if isinstance(item, dict):
            for key, value in item.items():
                columns.setdefault(key, []).append(value)
    summary = {}
    for key, values in sorted(columns.items()):
        if all(isinstance(v, bool) for v in values):
            summary[key] = {"true": values.count(True), "false": values.count(False)}
        elif all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in values):
            summary[key] = {"min": min(values), "max": max(values), "mean": statistics.fmean(values)}
        elif all(isinstance(v, str) for v in values):
            summary[key] = {"unique": len(set(values))}
    return summary


def summarize_arrays(value, config: SieveConfig, report: PruningReport):
    def walk(obj):
        if isinstance(obj, dict):
            return {k: walk(v) for k, v in obj.items()}
        if not isinstance(obj, list):
            return obj
        if len(obj) <= config.max_array_items:
            return [walk(v) for v in obj]
        ranked = sorted(range(len(obj)), key=lambda i: (_magnitude(obj[i]), i))
        typical = ranked[:config.typical_samples]
        anomalies = list(reversed(ranked[-config.anomaly_samples:])) if config.anomaly_samples else []
        chosen = list(dict.fromkeys(typical + anomalies))[:config.max_array_items]
        if len(chosen) < config.max_array_items:
            chosen.extend(i for i in range(len(obj)) if i not in chosen)
            chosen = chosen[:config.max_array_items]
        chosen.sort()
        report.summarized_arrays += 1
        return {"_truncated": {"total": len(obj), "kept_indices": chosen, "summary": _profile(obj)}, "samples": [walk(obj[i]) for i in chosen]}
    return walk(value)
