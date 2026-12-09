from pathlib import Path

from specfirst_qa.benchmark import evaluate_specbench, load_specbench


BENCHMARK = Path(__file__).resolve().parents[1] / "benchmarks" / "specbench.jsonl"


def test_specbench_has_240_paired_scenarios():
    rows = load_specbench(BENCHMARK)
    assert len(rows) == 240
    assert len({row["base_task_id"] for row in rows}) == 60
    assert {row["quality"] for row in rows} == {"vague", "incomplete", "contradictory", "complete"}


def test_specbench_separates_complete_from_vague():
    result = evaluate_specbench(BENCHMARK)
    means = result["mean_score_by_quality"]
    assert means["complete"] > means["incomplete"] > means["vague"]
    assert result["contradiction_detection_rate"] == 1.0
    assert result["clarification_relevance_rate"] >= 0.9
