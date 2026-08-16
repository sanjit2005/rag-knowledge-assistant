import json
import time
from pathlib import Path


def load_cases(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


def source_hit(expected_sources: list[dict], retrieved_sources: list[dict]) -> bool:
    if not expected_sources:
        return not retrieved_sources
    retrieved = {(item.get("document"), item.get("page")) for item in retrieved_sources}
    return any((item.get("document"), item.get("page")) in retrieved for item in expected_sources)


def evaluate_static_dataset(path: Path) -> dict:
    started = time.perf_counter()
    cases = load_cases(path)
    return {
        "case_count": len(cases),
        "metrics_available": ["recall@k", "source_hit_rate", "latency_ms", "failures"],
        "note": "Wire this script to a configured RetrievalService to compute live metrics.",
        "latency_ms": round((time.perf_counter() - started) * 1000, 2),
    }


if __name__ == "__main__":
    dataset = Path(__file__).resolve().parents[1] / "datasets" / "qa.json"
    print(json.dumps(evaluate_static_dataset(dataset), indent=2))

