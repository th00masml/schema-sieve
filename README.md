<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/readme/hero-light.svg">
  <img src="assets/readme/hero-dark.svg" width="100%" alt="SCHEMA-SIEVE: pixel-art data foundry">
</picture>

**Deterministic context-budget middleware for tool-heavy agents.** Two processing lanes: compress oversized JSON responses and select relevant tool definitions. No LLM calls or required runtime dependencies.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-signal-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/readme/divider-signal-light.svg">
  <img src="assets/readme/divider-signal-dark.svg" width="100%" alt="Animated data pulse">
</picture>

## Inside the foundry

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/flow-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/readme/flow-light.svg">
  <img src="assets/readme/flow-dark.svg" width="100%" alt="Payload lane: JSON, cleaning, sampling, budget. Tool lane: schemas, indexing, ranking, top-k.">
</picture>

**Payload lane:** deep-copy JSON → remove configurable noise, nulls and empty values → summarize long arrays with typical and anomalous samples → prune low-query-overlap leaves to meet an estimated token budget.

**Tool lane:** extract tool names, descriptions and parameters → tokenize and score overlap with the query → boost recently used tools → return deterministic top-k definitions.

## Install

Requires Python 3.10+.

```bash
pip install -e .
pip install -e '.[tiktoken,dev]'  # optional tokenizer and tests
```

## Compress a tool response

```python
from schema_sieve import SieveConfig, sieve_payload

payload = {
    "rows": [{"id": i, "value": i * 2} for i in range(80)],
    "debug": "discard",
}
compact, report = sieve_payload(
    payload, query="value", config=SieveConfig(token_budget=800)
)
print(compact)
print(report.reduction_percent)
```

The result is a new object plus a `PruningReport`. Long arrays become `{"_truncated": {"total": ..., "kept_indices": [...], "summary": {...}}, "samples": [...]}`. Profiles include numeric `min/max/mean`, boolean `true/false` counts, and string `unique` counts. This changes the original JSON shape, so downstream consumers must account for it.

## Select relevant tools

```python
from schema_sieve import prune_tools

tools = [
    {"name": "find_invoice", "description": "Find an invoice"},
    {"name": "get_weather", "description": "Get a forecast"},
]
selected = prune_tools(tools, "invoice", top_k=1, recent_tools=["find_invoice"])
```

Supports OpenAI-style `function` wrappers and schemas with `parameters.properties` or `input_schema.properties`. Tool names receive greater ranking weight, and ties are resolved deterministically. When the catalog already fits `top_k`, original order is preserved.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-sort-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/readme/divider-sort-light.svg">
  <img src="assets/readme/divider-sort-dark.svg" width="100%" alt="Animated sorting belt">
</picture>

## LangGraph-style integration

No LangGraph dependency: the adapter uses duck typing.

```python
from schema_sieve import SieveConfig
from schema_sieve.adapters import make_sieve_tool_wrapper, sieve_tool_messages

wrapped = make_sieve_tool_wrapper(
    lambda: {"rows": list(range(80))},
    config=SieveConfig(max_array_items=5),
)
compressed_result = wrapped()

messages = [{"role": "tool", "content": '{"rows":[1,2,3]}'}]
new_messages, report = sieve_tool_messages(messages, query="rows")
```

The wrapper processes dictionaries, lists and JSON strings; ordinary text passes through unchanged. Message sieving returns copies and an aggregated report without modifying original messages.

## Configuration

| Setting | Default |
|---|---|
| `token_budget` | `1500` |
| `max_array_items` | `5` |
| `typical_samples` / `anomaly_samples` | `2` / `2` |
| `drop_nulls` / `drop_empty_containers` / `drop_empty_strings` | `True` |
| `noise_keys` | `debug`, `trace`, `stack_trace` |

Sanitization preserves `False` and `0`. Token counting uses optional `tiktoken` (`cl100k_base`) with fallback `max(1, (len(text) + 3) // 4)`. These are estimates, not exact downstream-model token counts.

## Tests and benchmarks

```bash
python -m pytest -q
python benchmarks/run_all.py
```

The runner writes `benchmarks/results.json` and prints a Markdown table. Synthetic seeded fixtures evaluate **Tool Recall@k**, **Path Survival Rate**, **Token Reduction %**, and **Latency p95 (ms)**. See [PREREG.md](PREREG.md) for the evaluation design and fixed success thresholds. Latency varies by host; synthetic success does not establish real-world task quality.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-signal-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/readme/divider-signal-light.svg">
  <img src="assets/readme/divider-signal-dark.svg" width="100%" alt="Animated signal pulse">
</picture>

*Keep the signal. Shed the noise.*
