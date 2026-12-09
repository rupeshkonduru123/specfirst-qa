"""Run SpecBench and print a JSON evaluation report."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from specfirst_qa.benchmark import evaluate_specbench


if __name__ == "__main__":
    benchmark = Path(__file__).resolve().parents[1] / "benchmarks" / "specbench.jsonl"
    print(json.dumps(evaluate_specbench(benchmark), indent=2))
