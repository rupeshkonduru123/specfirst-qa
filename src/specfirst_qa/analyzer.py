"""Specification-quality analysis for agentic AI development.

SpecFirst QA treats a task request as an engineering artifact that can be
measured before an AI agent starts work.  The analyzer is deliberately
deterministic and dependency-free: the same specification always receives the
same score, every deduction can be explained, and the method can be evaluated
without sending private requirements to an external model.
"""

from __future__ import annotations

import math
import re
from dataclasses import asdict, dataclass, field
from typing import Iterable


@dataclass(frozen=True)
class Dimension:
    """One weighted dimension of specification completeness."""

    key: str
    label: str
    weight: float
    signals: tuple[str, ...]
    question: str
    rationale: str


DIMENSIONS: tuple[Dimension, ...] = (
    Dimension(
        "goal",
        "Goal and outcome",
        15,
        (r"\bgoal\b", r"\bobjective\b", r"\bso that\b", r"\bbuild\b", r"\bcreate\b", r"\bimplement\b", r"\bfix\b", r"\bautomate\b"),
        "What exact outcome should exist when this task is finished, and why does it matter?",
        "Agents need a verifiable end state, not only an activity.",
    ),
    Dimension(
        "users",
        "Users and context",
        8,
        (r"\busers?\b(?!-friendly)", r"\bcustomers?\b", r"\badmins?\b", r"\banalysts?\b", r"\bdevelopers?\b", r"\bpatients?\b", r"\bstudents?\b", r"\boperators?\b", r"\bfor [a-z][a-z ]{2,30}\b"),
        "Who will use this, in what situation, and who must not use it?",
        "User context determines permissions, language, workflow, and acceptable trade-offs.",
    ),
    Dimension(
        "inputs",
        "Inputs and data",
        12,
        (r"\binput\b", r"\bdata\b", r"\bcsv\b", r"\bjson\b", r"\bapi\b", r"\bdatabase\b", r"\btable\b", r"\bfile\b", r"\bsource\b", r"\bfields?\b", r"\bschema\b"),
        "What are the exact inputs, sources, formats, fields, and example records?",
        "Missing input contracts are a common source of invented assumptions.",
    ),
    Dimension(
        "outputs",
        "Outputs and behaviour",
        12,
        (r"\boutput\b", r"\breturn\b", r"\bdisplay\b", r"\bexport\b", r"\breport\b", r"\bdashboard\b", r"\bemail\b", r"\bresponse\b", r"\bformat\b", r"\bshow\b"),
        "What exact output or behaviour should be produced, in what format, with an example?",
        "A concrete output contract makes success observable.",
    ),
    Dimension(
        "domain_rules",
        "Domain rules",
        15,
        (r"\brule\b", r"\bmust\b", r"\bonly\b", r"\bnever\b", r"\bif\b.*\bthen\b", r"\bwhen\b", r"\bcalculate\b", r"\bformula\b", r"\bthreshold\b", r"\beligib", r"\bpermission\b"),
        "What business or domain rules, formulas, thresholds, and permissions must never be violated?",
        "Domain expertise is the main planning input the human must supply to an agent.",
    ),
    Dimension(
        "constraints",
        "Constraints",
        10,
        (r"\bconstraint\b", r"\bwithin\b", r"\bdeadline\b", r"\bbudget\b", r"\bperformance\b", r"\blatency\b", r"\bsecurity\b", r"\bprivacy\b", r"\bpython\b", r"\btypescript\b", r"\bjava\b", r"\breact\b", r"\bno external\b", r"\boffline\b"),
        "What technical, security, privacy, performance, budget, or deadline constraints apply?",
        "Constraints prevent technically correct but unusable solutions.",
    ),
    Dimension(
        "edge_cases",
        "Edge cases and failure behaviour",
        10,
        (r"\bedge case\b", r"\binvalid\b", r"\bempty\b", r"\bduplicate\b", r"\bmissing\b", r"\berror\b", r"\bfailure\b", r"\btimeout\b", r"\bnull\b", r"\bzero\b", r"\bnegative\b", r"\bretry\b"),
        "What should happen for empty, invalid, duplicate, missing, delayed, or failed inputs?",
        "Failure behaviour is where underspecified agent work most often diverges.",
    ),
    Dimension(
        "acceptance",
        "Acceptance criteria",
        13,
        (r"\bacceptance\b", r"\bdone when\b", r"\bsuccess\b", r"\btest\b", r"\bverify\b", r"\bpass\b", r"\baccuracy\b", r"\bmeasure\b", r"\bexample\b", r"\bgiven\b.*\bwhen\b.*\bthen\b"),
        "How will we verify success? Provide measurable acceptance criteria and at least one example.",
        "Acceptance criteria convert an opinion about quality into a testable contract.",
    ),
    Dimension(
        "scope",
        "Scope boundaries",
        5,
        (r"\bscope\b", r"\bout of scope\b", r"\bnot include\b", r"\bexclude\b", r"\bonly\b", r"\bphase 1\b", r"\bmvp\b", r"\bdo not\b"),
        "What is explicitly out of scope for this task?",
        "Scope boundaries prevent gold-plating and unrelated changes.",
    ),
)

AMBIGUOUS_TERMS = (
    "simple",
    "easy",
    "fast",
    "quickly",
    "soon",
    "asap",
    "good",
    "better",
    "best",
    "user-friendly",
    "robust",
    "scalable",
    "secure",
    "appropriate",
    "etc",
    "and so on",
    "somehow",
    "normal",
    "standard",
    "properly",
    "efficient",
    "modern",
    "smart",
    "intelligent",
    "handle it",
    "make it work",
)

HIGH_RISK_TERMS = (
    "payment",
    "bank",
    "medical",
    "patient",
    "health",
    "delete",
    "production",
    "password",
    "credential",
    "personal data",
    "salary",
    "legal",
    "compliance",
    "security",
)

CONTRADICTION_PAIRS: tuple[tuple[str, str, str], ...] = (
    ("real-time", "daily batch", "The specification asks for both real-time behaviour and a daily batch."),
    ("real time", "once a day", "The specification asks for both real-time behaviour and once-a-day processing."),
    ("no login", "authenticated users", "The specification says no login but also refers to authenticated users."),
    ("no authentication", "login required", "The specification both rejects and requires authentication."),
    ("delete permanently", "retain audit", "The specification asks for permanent deletion and retained audit records."),
    ("mobile only", "desktop", "The specification says mobile only but also requires desktop behaviour."),
    ("all users", "admins only", "The specification gives access to all users and restricts it to admins only."),
    ("free for everyone", "paid subscription", "The specification describes both free access and a paid subscription."),
    ("no external api", "third-party api", "The specification forbids external APIs but requires a third-party API."),
    ("offline", "cloud api", "The specification requires offline operation and a cloud API."),
)


@dataclass
class DimensionResult:
    key: str
    label: str
    weight: float
    coverage: float
    points: float
    evidence: list[str] = field(default_factory=list)


@dataclass
class Clarification:
    dimension: str
    question: str
    value_of_information: float
    rationale: str


@dataclass
class SpecReport:
    score: float
    grade: str
    readiness: str
    failure_risk: float
    dimensions: list[DimensionResult]
    ambiguous_terms: list[str]
    contradictions: list[str]
    clarifications: list[Clarification]
    acceptance_tests: list[str]
    assumptions_to_confirm: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


def _find_evidence(text: str, patterns: Iterable[str]) -> list[str]:
    evidence: list[str] = []
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL)
        if match:
            snippet = " ".join(match.group(0).split())
            if snippet.lower() not in {item.lower() for item in evidence}:
                evidence.append(snippet[:80])
    return evidence


def _coverage(evidence_count: int, text: str, dimension: Dimension) -> float:
    """Estimate coverage from independent signals and explicit headings.

    One weak signal is not treated as a complete specification.  An explicit
    section heading plus supporting detail receives full coverage.
    """

    heading = re.search(
        rf"(?im)^\s*(?:#+\s*)?{re.escape(dimension.label.split(' and ')[0])}\b.*$",
        text,
    )
    if evidence_count == 0:
        return 0.0
    if evidence_count == 1:
        coverage = 0.45
    elif evidence_count == 2:
        coverage = 0.75
    else:
        coverage = 1.0
    if heading and evidence_count >= 2:
        coverage = 1.0
    return coverage


def _grade(score: float) -> tuple[str, str]:
    if score >= 85:
        return "A", "ready"
    if score >= 70:
        return "B", "ready with minor clarification"
    if score >= 55:
        return "C", "clarify before execution"
    if score >= 40:
        return "D", "not ready"
    return "F", "not ready"


def _acceptance_tests(text: str, missing: set[str]) -> list[str]:
    lower = text.lower()
    tests = [
        "Given a representative valid input, when the task runs, then the stated output is produced exactly.",
        "Given an empty or missing input, when the task runs, then it fails safely with an actionable message.",
        "Given an invalid input, when the task runs, then no partial or misleading output is produced.",
    ]
    if any(term in lower for term in ("duplicate", "csv", "data", "table", "database")):
        tests.append("Given duplicate records, when the task runs, then duplicates are handled according to the stated rule.")
    if any(term in lower for term in ("api", "email", "payment", "external")):
        tests.append("Given the external service times out or returns an error, when the task runs, then retry and failure behaviour match the specification.")
    if any(term in lower for term in ("user", "admin", "permission", "login")):
        tests.append("Given an unauthorised user, when access is attempted, then access is denied without exposing protected data.")
    if "acceptance" in missing:
        tests.append("Define at least one measurable pass/fail threshold before implementation begins.")
    return tests


def analyze_specification(text: str, *, max_clarifications: int = 5) -> SpecReport:
    """Analyse a natural-language task specification.

    The returned score is a completeness measure, not a guarantee of agent
    success.  Failure risk is a transparent heuristic that must be calibrated
    on SpecBench and external task outcomes in future research.
    """

    if not text or not text.strip():
        raise ValueError("specification text must not be empty")

    dimension_results: list[DimensionResult] = []
    clarifications: list[Clarification] = []
    missing: set[str] = set()

    for dimension in DIMENSIONS:
        evidence = _find_evidence(text, dimension.signals)
        coverage = _coverage(len(evidence), text, dimension)
        points = round(dimension.weight * coverage, 2)
        dimension_results.append(
            DimensionResult(
                key=dimension.key,
                label=dimension.label,
                weight=dimension.weight,
                coverage=coverage,
                points=points,
                evidence=evidence,
            )
        )
        if coverage < 1.0:
            missing.add(dimension.key)
            # Value of information: expected risk reduction from asking now.
            # It rises with dimension importance and missing coverage.  Domain
            # rules and acceptance criteria receive an additional multiplier
            # because late discovery usually causes rework.
            multiplier = 1.25 if dimension.key in {"domain_rules", "acceptance"} else 1.0
            voi = dimension.weight * (1.0 - coverage) * multiplier
            clarifications.append(
                Clarification(
                    dimension=dimension.key,
                    question=dimension.question,
                    value_of_information=round(voi, 2),
                    rationale=dimension.rationale,
                )
            )

    lower = text.lower()
    ambiguous = sorted({term for term in AMBIGUOUS_TERMS if re.search(rf"\b{re.escape(term)}\b", lower)})
    contradictions = [
        message
        for left, right, message in CONTRADICTION_PAIRS
        if left in lower and right in lower
    ]

    raw_score = sum(result.points for result in dimension_results)
    penalty = min(12.0, len(ambiguous) * 1.5) + min(30.0, len(contradictions) * 12.0)
    score = round(max(0.0, min(100.0, raw_score - penalty)), 1)
    grade, readiness = _grade(score)
    if contradictions:
        readiness = "clarify before execution"

    high_risk_count = sum(term in lower for term in HIGH_RISK_TERMS)
    # Logistic heuristic centred near a score of 55.  Ambiguity,
    # contradictions, and high-risk domains increase predicted failure risk.
    logit = (55.0 - score) / 18.0 + 0.18 * len(ambiguous) + 0.65 * len(contradictions) + 0.12 * high_risk_count
    failure_risk = round(1.0 / (1.0 + math.exp(-logit)), 3)

    clarifications.sort(key=lambda item: item.value_of_information, reverse=True)
    assumptions = [
        f"Confirm the missing {item.dimension.replace('_', ' ')} details before execution."
        for item in clarifications[:3]
    ]
    if contradictions:
        assumptions.insert(0, "Resolve every detected contradiction before execution.")

    return SpecReport(
        score=score,
        grade=grade,
        readiness=readiness,
        failure_risk=failure_risk,
        dimensions=dimension_results,
        ambiguous_terms=ambiguous,
        contradictions=contradictions,
        clarifications=clarifications[:max_clarifications],
        acceptance_tests=_acceptance_tests(text, missing),
        assumptions_to_confirm=assumptions,
    )


def render_brief(text: str, report: SpecReport) -> str:
    """Render an agent-ready brief that preserves unresolved questions."""

    lines = [
        "# Agent Task Brief",
        "",
        "## Original request",
        text.strip(),
        "",
        "## Specification quality",
        f"- Score: {report.score}/100 ({report.grade})",
        f"- Readiness: {report.readiness}",
        f"- Predicted failure risk: {report.failure_risk:.1%}",
        "",
        "## Clarify before execution",
    ]
    if report.clarifications:
        lines.extend(
            f"{index}. {item.question} (value of information: {item.value_of_information})"
            for index, item in enumerate(report.clarifications, start=1)
        )
    else:
        lines.append("No blocking clarification detected.")

    lines.extend(["", "## Acceptance tests"])
    lines.extend(f"- {test}" for test in report.acceptance_tests)

    if report.ambiguous_terms:
        lines.extend(["", "## Ambiguous terms to replace with measurable definitions"])
        lines.append(", ".join(report.ambiguous_terms))

    if report.contradictions:
        lines.extend(["", "## Contradictions to resolve"])
        lines.extend(f"- {item}" for item in report.contradictions)

    lines.extend(
        [
            "",
            "## Execution rule",
            "Do not silently invent missing domain rules. State assumptions explicitly or ask the highest-value clarification question first.",
            "",
        ]
    )
    return "\n".join(lines)
