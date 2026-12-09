"""Evaluation helpers for SpecBench."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from statistics import mean

from .analyzer import analyze_specification


BANDS = {
    "vague": (0, 44.9),
    "incomplete": (35, 69.9),
    "contradictory": (0, 79.9),
    "complete": (70, 100),
}


def load_specbench(path: str | Path) -> list[dict]:
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def evaluate_specbench(path: str | Path) -> dict:
    rows = load_specbench(path)
    by_quality: dict[str, list[float]] = defaultdict(list)
    band_hits = 0
    contradiction_rows = 0
    contradiction_hits = 0
    clarification_hits = 0
    clarification_total = 0

    for row in rows:
        report = analyze_specification(row["specification"], max_clarifications=9)
        quality = row["quality"]
        by_quality[quality].append(report.score)
        low, high = BANDS[quality]
        band_hits += int(low <= report.score <= high)
        if row.get("expected_contradiction"):
            contradiction_rows += 1
            contradiction_hits += int(bool(report.contradictions))
        expected_missing = set(row.get("expected_missing", []))
        if expected_missing:
            clarification_total += 1
            asked = {item.dimension for item in report.clarifications}
            clarification_hits += int(bool(expected_missing & asked))

    return {
        "scenarios": len(rows),
        "mean_score_by_quality": {
            quality: round(mean(scores), 2) for quality, scores in sorted(by_quality.items())
        },
        "band_accuracy": round(band_hits / len(rows), 4) if rows else 0,
        "contradiction_detection_rate": (
            round(contradiction_hits / contradiction_rows, 4) if contradiction_rows else None
        ),
        "clarification_relevance_rate": (
            round(clarification_hits / clarification_total, 4) if clarification_total else None
        ),
    }
