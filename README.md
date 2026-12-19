<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/readme/hero-light.svg">
  <img src="assets/readme/hero-dark.svg" width="100%" alt="SCHEMA-SIEVE: pixel-art data foundry">
</picture>

**Keep the signal. Shed the noise.**

`schema-sieve` is a small, deterministic Python middleware library for **reducing the amount of tool-related context sent to an LLM**. It does two complementary jobs: compresses large JSON tool results and ranks tool definitions so an agent can pass along a smaller, more relevant subset.

It is **not an LLM**, an agent framework, a semantic embedding service or a lossless JSON compressor. It makes predictable, inspectable transformations using ordinary Python and lexical matching. Its core has **no required runtime dependencies** and does not call any model or external API.

> **In one sentence:** put `schema-sieve` between your tools and your model to reduce bulky tool outputs and noisy tool catalogs before they enter the context window.

**Development transparency:** Generative AI assisted with implementation and documentation, but the library makes no LLM calls at runtime. Read the [AI usage disclosure](AI_USAGE.md) for details.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-signal-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/readme/divider-signal-light.svg">
  <img src="assets/readme/divider-signal-dark.svg" width="100%" alt="Animated data pulse">
</picture>

## Why does this exist?

A production agent might call a search API, query a database, or fetch an observability report. The response can contain hundreds of records, repeated fields, nulls, debug traces and details unrelated to the user's question. Meanwhile, the model may also receive a catalog of dozens of available tools even when only a few are relevant.

That creates two kinds of context pressure:

1. **Tool-result bloat:** a useful answer is buried inside a large JSON payload. Sending everything increases token use and makes the relevant fields harder to find.
2. **Tool-catalog bloat:** a long list of tool schemas consumes context before the model even chooses a tool.

`schema-sieve` addresses both *before* the prompt is assembled. It does not promise to preserve every detail. The goal is to keep a useful, explainable subset while making the trade-off explicit.

### When to use it

- An agent receives long JSON arrays from APIs, SQL tools, search services or monitoring systems.
- A multi-tool assistant exposes more tool definitions than are useful for one user request.
- You want a repeatable baseline without embeddings, another model call or a heavyweight runtime.
- You want to inspect compression statistics and benchmark the effect on your own workload.

### When not to use it

- You need **lossless** archival, exact record reconstruction or a cryptographically stable representation.
- Every JSON field is contractually required by downstream code.
- A critical value might be omitted by lexical relevance pruning. For high-stakes workflows, explicitly protect or validate required fields outside this MVP.
- You need semantic understanding of synonyms or intent: the tool pruner is lexical, not an embedding-based retriever.

## The two processing lanes

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/flow-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/readme/flow-light.svg">
  <img src="assets/readme/flow-dark.svg" width="100%" alt="Payload lane: JSON, cleaning, sampling, budget. Tool lane: schemas, indexing, ranking, top-k.">
</picture>

### Lane A: PayloadSieve

**Input:** a JSON-compatible Python `dict` or `list`, the user's query and a `SieveConfig`.

1. **Copy:** work on a deep copy so the original input is not mutated.
2. **Sanitize:** recursively remove configured noise keys, nulls, empty strings and empty containers. Keep meaningful falsy values such as `False` and `0`.
3. **Summarize arrays:** if a list exceeds `max_array_items`, retain deterministic typical and anomalous samples. Add `_truncated` metadata with original size, retained indices and column summaries.
4. **Enforce a budget:** if the serialized result is still too large, score leaves using query-token overlap, remove lower-scoring leaves first and clean up newly empty containers.
5. **Report:** return the transformed payload together with a `PruningReport` describing the reduction.

**Output:** `(compact_payload, report)`. The output may have a different shape from the input, particularly where arrays are summarized.

### Lane B: ToolPruner

**Input:** a list of tool schema dictionaries, a query, `top_k` and optional recent tool names.

1. Extract tool names, descriptions and parameter names/descriptions from OpenAI-style or JSON Schema-like definitions.
2. Tokenize text with a small regex-based indexer.
3. Rank tools by query-token overlap, giving the tool name extra weight.
4. Add `recent_boost` for tools used in previous steps to help maintain continuity.
5. Sort deterministically by score descending and tool name ascending; return at most `top_k` definitions.

**Output:** a new list of selected tool definitions. If the catalog already fits the limit, its order is preserved. This is a **top-k selector**, not a strict token-budget optimizer for schemas.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-sort-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/readme/divider-sort-light.svg">
  <img src="assets/readme/divider-sort-dark.svg" width="100%" alt="Animated sorting belt">
</picture>

## Quick start

Requires **Python 3.10+**. From a checkout of this repository:

```bash
python -m pip install -e .
# Optional: exact tokenizer integration and test runner
python -m pip install -e '.[tiktoken,dev]'
```

There are no mandatory core dependencies. `tiktoken` is optional; `pytest` is in the `dev` extra.

### Example 1: Compress a large API response

```python
from schema_sieve import SieveConfig, sieve_payload

payload = {
    "service": "payments",
    "debug": "verbose internal trace",
    "rows": [
        {"id": i, "latency_ms": i * 3, "ok": i % 9 != 0, "note": None}
        for i in range(80)
    ],
}

config = SieveConfig(token_budget=800, max_array_items=5)
compact, report = sieve_payload(payload, query="latency payments", config=config)

print(compact)
print("Token reduction (%):", report.reduction_percent)
print("Final estimated tokens:", report.final_tokens)
```

For a long list, the output uses a structure like this (illustrative, not exact output):

```json
{
  "rows": {
    "_truncated": {
      "total": 80,
      "kept_indices": [0, 9, 40, 79],
      "summary": {"latency_ms": {"min": 0, "max": 237, "mean": 118.5}}
    },
    "samples": ["selected records go here"]
  }
}
```

The indices and samples shown above are illustrative. Actual selection is determined by the implementation and configuration. The summary can include numeric `min`, `max`, `mean`, boolean `true`/`false` counts and string `unique` counts. **Do not treat the summarized object as the original list.**

### Example 2: Shrink the tool catalog

```python
from schema_sieve import prune_tools

tools = [
    {"name": "find_invoice", "description": "Search invoices by customer"},
    {"name": "get_weather", "description": "Get a weather forecast"},
    {"name": "lookup_order", "description": "Find an order by ID"},
]

selected = prune_tools(
    tools,
    query="find customer invoice",
    top_k=2,
    recent_tools=["find_invoice"],
    recent_boost=0.25,
)
print([tool["name"] for tool in selected])
```

The selector also understands common schema wrappers such as `{"type": "function", "function": {...}}` and parameter definitions under `parameters.properties` or `input_schema.properties`. It does not modify the original tool definitions.

### Example 3: Integrate with LangGraph-style state

The adapter is **duck-typed**. You do not need to install or import LangGraph to use it.

```python
from schema_sieve import SieveConfig
from schema_sieve.adapters import make_sieve_tool_wrapper, sieve_tool_messages

config = SieveConfig(token_budget=800)

# Wrap a callable that returns structured data.
wrapped = make_sieve_tool_wrapper(
    lambda: {"rows": list(range(80))},
    config=config,
)
compressed_result = wrapped()

# Or post-process JSON content from tool messages in graph state.
messages = [
    {"role": "user", "content": "Summarize the rows"},
    {"role": "tool", "content": '{"rows":[1,2,3]}'},
]
new_messages, aggregate_report = sieve_tool_messages(
    messages, query="rows", config=config
)
```

The wrapper handles dictionaries, lists and valid JSON strings. Non-JSON text passes through. Message processing returns a new list and an aggregated report rather than mutating the original messages. Integrate this at the boundary where tool output enters the agent state, and test the expected message shape in your application.

## API reference

| API | What it does | Returns |
|---|---|---|
| `SieveConfig(...)` | Immutable settings for payload processing | Configuration object |
| `sieve_payload(payload, query="", config=None)` | Sanitize, summarize and budget-prune JSON-compatible data | `(payload, PruningReport)` |
| `prune_tools(tools, query, top_k=10, recent_tools=None, recent_boost=0.25)` | Rank and select relevant tool definitions | `list[dict]` |
| `make_sieve_tool_wrapper(tool_fn, query_getter=None, config=None)` | Wrap a tool callable and compress structured results | Wrapped callable |
| `sieve_tool_messages(messages, query="", config=None)` | Compress JSON content in tool messages | `(messages, PruningReport)` |

### Configuration defaults

| Setting | Default | Meaning |
|---|---|---|
| `token_budget` | `1500` | Target token estimate for a payload |
| `max_array_items` | `5` | Maximum retained array samples |
| `typical_samples` | `2` | Number of typical examples to select |
| `anomaly_samples` | `2` | Number of anomalous examples to select |
| `drop_nulls` | `True` | Remove null values |
| `drop_empty_containers` | `True` | Remove empty lists and dictionaries |
| `drop_empty_strings` | `True` | Remove empty strings |
| `noise_keys` | Configurable set | Remove known noisy fields, such as debug/trace metadata |

The `PruningReport` exposes reduction metrics including `reduction_ratio` and `reduction_percent`, along with token counts and removal statistics.

## Design principles and limitations

- **Deterministic:** the same input, query and configuration produce the same selection under the same runtime/tokenizer setup. No randomness or model sampling in the library.
- **Dependency-light:** standard-library core; optional `tiktoken` for token estimation.
- **Non-mutating inputs:** payload processing copies input; adapters return new message data.
- **Lossy by design:** dropped keys, pruned leaves and summarized arrays cannot be reconstructed from the output.
- **Lexical relevance:** token overlap is fast and inspectable but can miss synonyms and semantically related terms.
- **Approximate budgets:** `count_tokens` uses optional `tiktoken` with `cl100k_base`; otherwise it falls back to `max(1, (len(text) + 3) // 4)`. This is not a guarantee of the exact token count of a particular model.
- **Not a security filter:** do not rely on this middleware to redact secrets, enforce authorization or prevent prompt injection. Apply dedicated validation and data protection separately.

## Testing and evaluation

```bash
python -m pytest -q
python benchmarks/run_all.py
```

The benchmark runner prints a Markdown table and saves `benchmarks/results.json`. The seeded synthetic evaluation covers a catalog of 40 tools, 20 queries and JSON payloads with arrays of 80 records. Metrics include:

| Metric | Question it answers |
|---|---|
| **Tool Recall@k** | Did the expected tool survive top-k selection? |
| **Path Survival Rate** | Were required JSON paths retained after payload compression? |
| **Token Reduction %** | How much smaller is the estimated token footprint? |
| **Latency p95 (ms)** | What is the 95th-percentile processing time? |

See [PREREG.md](PREREG.md) for the preregistered seeds, definitions and success thresholds. Synthetic benchmarks are useful regression checks, **not evidence of downstream answer quality**. Latency depends on the machine, workload and tokenizer; evaluate your own data before deployment.

## Repository map

```text
src/schema_sieve/
  config.py             Configuration and pruning report
  tokens.py             Token estimator and fallback
  payload/
    sanitizer.py        Recursive cleanup
    arrays.py           Array sampling and profiling
    sieve.py            Budget-aware orchestration
  tools/
    schema_index.py     Tool metadata indexing
    pruner.py           Top-k ranking with recent-tool boost
  adapters/
    langgraph.py        Duck-typed wrappers and message processing
tests/                  Unit tests
benchmarks/             Synthetic evaluation and baseline results
assets/readme/          Theme-aware pixel-art SVG illustrations
PREREG.md               Evaluation protocol and thresholds
```

## Frequently asked questions

**Does it make LLM calls?** No. All compression and ranking decisions are local and deterministic.

**Is the JSON compression reversible?** No. It deliberately removes or summarizes content. Keep the original payload if you need an audit trail or exact values later.

**Does it require LangGraph?** No. The adapter accepts ordinary callables and message-like objects.

**Will it always fit a model's context window?** No. The payload budget uses an estimate, and the tool selector uses a top-k limit rather than a combined model-context budget.

**Can I use it with any agent framework?** The core functions are plain Python; you can call them wherever your application assembles tool definitions and processes tool results. Framework-specific integration still needs testing.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-signal-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/readme/divider-signal-light.svg">
  <img src="assets/readme/divider-signal-dark.svg" width="100%" alt="Animated signal pulse">
</picture>

*The foundry keeps the signal and sheds the noise.*
