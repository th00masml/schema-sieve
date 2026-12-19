from schema_sieve import sieve_payload, SieveConfig


def test_no_mutation_and_budget():
    data = {"important": "hello", "rows": [{"value": i, "noise": "z" * 30} for i in range(30)]}
    original = repr(data)
    result, report = sieve_payload(data, "important", SieveConfig(token_budget=80))
    assert repr(data) == original
    assert report.final_tokens <= 80
    assert report.original_tokens > report.final_tokens


def test_empty_dict():
    result, _ = sieve_payload({})
    assert result == {}
