import json
import time
from pathlib import Path
from typing import List
from .intents import extract_intent
from .design import design_architecture
from .generator import generate_app_config
from .validator import validate_config, repair_config
from .runtime import simulate_runtime
from .models import ValidationReport

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_prompts(filename: str) -> List[str]:
    path = DATA_DIR / filename
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def run_single(prompt: str) -> dict:
    start = time.perf_counter()
    intent = extract_intent(prompt)
    architecture = design_architecture(intent)
    config = generate_app_config(intent, architecture)
    report = validate_config(config)
    repairs = []
    if not report.valid:
        config = repair_config(config)
        repaired_report = validate_config(config)
        report = repaired_report
        repairs.append("auto-repaired")
    runtime_report = simulate_runtime(config)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
    return {
        "prompt": prompt,
        "valid": report.valid and runtime_report.valid,
        "issues": [issue.model_dump() for issue in report.issues],
        "runtime_issues": [issue.model_dump() for issue in runtime_report.issues],
        "repairs": repairs,
        "latency_ms": elapsed_ms,
    }


def evaluate_dataset() -> dict:
    prompts = load_prompts("prompts.json")
    edge_cases = load_prompts("edge_cases.json")
    results = []
    for dataset_name, dataset in [("real", prompts), ("edge", edge_cases)]:
        for prompt in dataset:
            item = run_single(prompt)
            item["dataset"] = dataset_name
            results.append(item)
    success_count = sum(1 for r in results if r["valid"])
    total = len(results)
    avg_latency = round(sum(r["latency_ms"] for r in results) / total, 2) if total else 0
    retries = sum(1 for r in results if r["repairs"])
    return {
        "total": total,
        "success_count": success_count,
        "success_rate": round(success_count / total * 100, 2) if total else 0,
        "average_latency_ms": avg_latency,
        "retry_count": retries,
        "results": results,
    }


def main() -> None:
    summary = evaluate_dataset()
    out_file = Path(__file__).resolve().parent.parent / "evaluation_report.json"
    with out_file.open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
    print(f"Evaluation complete. Success rate: {summary['success_rate']}%")
    print(f"Report written to {out_file}")


if __name__ == "__main__":
    main()
