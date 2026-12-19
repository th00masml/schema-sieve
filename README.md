# schema-sieve

Deterministic, dependency-free core middleware for trimming large JSON tool responses and selecting relevant tool definitions before sending context to a language model. No LLM calls inside the library. The aim is to reduce context pressure and tool-catalog noise in production agents while keeping inspectable, reproducible transformations.

## Install

```bash
pip install -e '.[dev]'
```

## JSON payloads

```python
from schema_sieve import SieveConfig, sieve_payload

payload = {"rows": [{"id": i, "value": i * 2} for i in range(80)], "debug": "discard"}
compact, report = sieve_payload(payload, query="value", config=SieveConfig(token_budget=800))
print(compact, report.reduction_percent)
```

`_truncated` metadata includes original length, selected indices and numeric, boolean or string column profiles. Original inputs are not modified. Token counting uses optional `tiktoken`, with a character-based fallback; these estimates are not interchangeable.

## Tool pruning

```python
from schema_sieve import prune_tools

tools = [{"name": "find_invoice", "description": "Find an invoice"},
         {"name": "get_weather", "description": "Get a forecast"}]
selected = prune_tools(tools, "invoice", top_k=1, recent_tools=["find_invoice"])
```

## LangGraph-style adapters (duck typing)

```python
from schema_sieve.adapters import make_sieve_tool_wrapper, sieve_tool_messages

wrapped = make_sieve_tool_wrapper(lambda: {"rows": list(range(80))})
compact_result = wrapped()
new_messages, report = sieve_tool_messages([{"role": "tool", "content": '{"rows":[1,2,3]}'}])
```

The adapters do not import LangGraph. They work with JSON strings and tool message dictionaries or objects.

## Tests and benchmarks

```bash
python -m pytest -q
python benchmarks/run_all.py
```

The benchmark runner prints a Markdown table and overwrites `benchmarks/results.json`. The synthetic fixtures are seeded, but measured latency varies by machine and load. See [PREREG.md](PREREG.md) for fixed metrics and thresholds.
