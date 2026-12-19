from schema_sieve import SieveConfig, PruningReport
from schema_sieve.payload.arrays import summarize_arrays


def test_anomalies_and_profiles():
    data = [{"x": i if i < 9 else 999, "active": i % 2 == 0, "name": str(i)} for i in range(10)]
    output = summarize_arrays(data, SieveConfig(), PruningReport())
    assert output["_truncated"]["total"] == 10
    assert 9 in output["_truncated"]["kept_indices"]
    assert output["_truncated"]["summary"]["x"]["max"] == 999
    assert output["_truncated"]["summary"]["active"] == {"true": 5, "false": 5}
    assert output["_truncated"]["summary"]["name"]["unique"] == 10
