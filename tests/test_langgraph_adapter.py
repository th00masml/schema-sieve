import json
from schema_sieve import SieveConfig
from schema_sieve.adapters import make_sieve_tool_wrapper, sieve_tool_messages


def test_wrapper_dict_and_json():
    cfg = SieveConfig(max_array_items=2)
    fn = make_sieve_tool_wrapper(lambda: {"rows": list(range(10))}, config=cfg)
    assert fn()["rows"]["_truncated"]["total"] == 10
    text = make_sieve_tool_wrapper(lambda: json.dumps({"rows": list(range(10))}), config=cfg)()
    assert json.loads(text)["rows"]["_truncated"]["total"] == 10
    assert make_sieve_tool_wrapper(lambda: "plain text")() == "plain text"


def test_messages_not_mutated():
    original = [{"role": "tool", "content": json.dumps({"rows": list(range(10))})}, {"role": "assistant", "content": "hi"}]
    result, report = sieve_tool_messages(original, config=SieveConfig(max_array_items=2))
    assert original[0]["content"] != result[0]["content"]
    assert report.summarized_arrays == 1
