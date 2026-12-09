"""Command-line interface for SpecFirst QA."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .analyzer import SpecReport, analyze_specification, render_brief


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="specfirst",
        description="Score an AI-agent task specification before execution.",
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("text", nargs="?", help="Specification text")
    source.add_argument(
        "--file",
        type=Path,
        action="append",
        dest="files",
        help="Read a specification from a file; repeat to check multiple files",
    )
    parser.add_argument("--json", action="store_true", help="Emit the full report as JSON")
    parser.add_argument("--brief", action="store_true", help="Emit an agent-ready Markdown brief")
    parser.add_argument(
        "--min-score",
        type=float,
        default=None,
        help="Exit with status 2 when any score is below this threshold (0-100)",
    )
    parser.add_argument(
        "--max-questions",
        type=int,
        default=5,
        help="Maximum clarification questions to return (default: 5)",
    )
    return parser


def _print_report(report: SpecReport, label: str | None = None) -> None:
    if label:
        print(f"\n== {label} ==")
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


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.max_questions < 0:
        parser.error("--max-questions must be zero or greater")
    if args.min_score is not None and not 0 <= args.min_score <= 100:
        parser.error("--min-score must be between 0 and 100")

    inputs: list[tuple[str | None, str]] = []
    if args.files:
        for path in args.files:
            try:
                inputs.append((str(path), path.read_text(encoding="utf-8")))
            except OSError as exc:
                print(f"error: cannot read {path}: {exc.strerror or exc}", file=sys.stderr)
                return 2
    else:
        inputs.append((None, args.text))

    try:
        reports = [
            (label, text, analyze_specification(text, max_clarifications=args.max_questions))
            for label, text in inputs
        ]
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        if len(reports) == 1 and reports[0][0] is None:
            print(json.dumps(reports[0][2].to_dict(), indent=2))
        else:
            print(
                json.dumps(
                    [
                        {"file": label, "report": report.to_dict()}
                        for label, _text, report in reports
                    ],
                    indent=2,
                )
            )
    elif args.brief:
        for label, text, report in reports:
            if label and len(reports) > 1:
                print(f"\n<!-- Source: {label} -->")
            print(render_brief(text, report))
    else:
        for label, _text, report in reports:
            _print_report(report, label if len(reports) > 1 else None)

    if args.min_score is not None and any(
        report.score < args.min_score for _label, _text, report in reports
    ):
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
