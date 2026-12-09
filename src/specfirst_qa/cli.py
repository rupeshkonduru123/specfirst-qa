"""Command-line interface for SpecFirst QA."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .analyzer import analyze_specification, render_brief


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="specfirst",
        description="Score an AI-agent task specification before execution.",
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("text", nargs="?", help="Specification text")
    source.add_argument("--file", type=Path, help="Read the specification from a file")
    parser.add_argument("--json", action="store_true", help="Emit the full report as JSON")
    parser.add_argument("--brief", action="store_true", help="Emit an agent-ready Markdown brief")
    parser.add_argument(
        "--min-score",
        type=float,
        default=None,
        help="Exit with status 2 when the score is below this threshold",
    )
    parser.add_argument(
        "--max-questions",
        type=int,
        default=5,
        help="Maximum clarification questions to return (default: 5)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    text = args.file.read_text(encoding="utf-8") if args.file else args.text
    report = analyze_specification(text, max_clarifications=args.max_questions)

    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
    elif args.brief:
        print(render_brief(text, report))
    else:
        print(f"Score: {report.score}/100 ({report.grade})")
        print(f"Readiness: {report.readiness}")
        print(f"Predicted failure risk: {report.failure_risk:.1%}")
        print("\nDimensions:")
        for dimension in report.dimensions:
            print(
                f"- {dimension.label}: {dimension.points:g}/{dimension.weight:g} "
                f"({dimension.coverage:.0%} coverage)"
            )
        if report.clarifications:
            print("\nAsk first:")
            for index, item in enumerate(report.clarifications, start=1):
                print(f"{index}. {item.question}")
        if report.ambiguous_terms:
            print("\nAmbiguous terms: " + ", ".join(report.ambiguous_terms))
        if report.contradictions:
            print("\nContradictions:")
            for item in report.contradictions:
                print(f"- {item}")

    if args.min_score is not None and report.score < args.min_score:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
