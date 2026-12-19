import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "benchmarks"))
from eval_pruning import evaluate as eval_pruning
from eval_payload import evaluate as eval_payload


def run():
    results = {"tool_pruner": eval_pruning(), "payload_sieve": eval_payload()}
    path = ROOT / "benchmarks" / "results.json"
    path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print("| Benchmark | Metric | Value |\n|---|---|---:|")
    for benchmark, metrics in results.items():
        for name, value in metrics.items():
            print(f"| {benchmark} | {name} | {value} |")
    return results


if __name__ == "__main__":
    run()
