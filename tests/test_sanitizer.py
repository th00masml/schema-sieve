from schema_sieve import SieveConfig, PruningReport
from schema_sieve.payload.sanitizer import sanitize


def test_clean_preserves_false_zero():
    data = {"a": None, "b": "", "c": [], "d": False, "e": 0, "debug": 7}
    report = PruningReport()
    assert sanitize(data, SieveConfig(), report) == {"d": False, "e": 0}
    assert (report.removed_nulls, report.removed_noise_keys) == (1, 1)


def test_flags_disabled():
    cfg = SieveConfig(drop_nulls=False, drop_empty_strings=False, drop_empty_containers=False)
    assert sanitize({"a": None, "b": "", "c": []}, cfg, PruningReport()) == {"a": None, "b": "", "c": []}
