from schema_sieve.config import SieveConfig, PruningReport


_DROP = object()


def sanitize(value, config: SieveConfig, report: PruningReport):
    def walk(obj):
        if obj is None and config.drop_nulls:
            report.removed_nulls += 1
            return _DROP
        if isinstance(obj, str) and not obj and config.drop_empty_strings:
            report.removed_empty_strings += 1
            return _DROP
        if isinstance(obj, dict):
            result = {}
            for key, item in obj.items():
                if key in config.noise_keys:
                    report.removed_noise_keys += 1
                    continue
                cleaned = walk(item)
                if cleaned is not _DROP:
                    result[key] = cleaned
            if not result and config.drop_empty_containers:
                report.removed_empty_containers += 1
                return _DROP
            return result
        if isinstance(obj, list):
            result = [v for item in obj if (v := walk(item)) is not _DROP]
            if not result and config.drop_empty_containers:
                report.removed_empty_containers += 1
                return _DROP
            return result
        return obj
    result = walk(value)
    return {} if result is _DROP else result
