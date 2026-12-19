# Preregistered MVP evaluation protocol

## Fixed design

- Seed: **42** for both benchmark generators; no adaptive seed selection.
- ToolPruner: 40 synthetic tools across 10 domains, 20 fixed seeded queries, expected tool names; evaluate `k = 5, 10, 15`.
- PayloadSieve: 10 synthetic JSON payloads with 80 records each, explicit `required_json_paths`; budgets **800** and **1500** estimated tokens.
- No model calls, external API calls or manually relabeled benchmark outcomes.

## Metrics

1. **Tool Recall@k** = fraction of expected tool names present among the selected top-k, averaged over queries.
2. **Path Survival Rate** = fraction of required JSON paths still present in the output, averaged over payloads.
3. **Token Reduction %** = `100 * (original_tokens - final_tokens) / original_tokens`, averaged over payloads.
4. **Latency p95 (ms)** = nearest-rank-like sorted sample at index `floor(0.95 * (n-1))`, measured with `time.perf_counter()`; report per configuration.

## Frozen success criteria

- Tool Recall@10 **>= 0.90**.
- Path Survival Rate at budget 1500 **>= 0.90**.
- Mean Token Reduction % at budget 1500 **>= 50%**.
- ToolPruner p95 latency at k=10 **< 50 ms** and PayloadSieve p95 at budget 1500 **< 100 ms** on the evaluation host.

These thresholds are hypotheses, not claims of achievement. Baseline numbers are recorded separately in `benchmarks/results.json`; no tuning against those numbers should be disguised as preregistered evaluation. Timing is environment-dependent. Synthetic fixtures are not evidence of real-world agent task success.
