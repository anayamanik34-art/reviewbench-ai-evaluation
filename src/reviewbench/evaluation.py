"""Schema validation and rendering for ReviewBench evaluation records."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0"
DIMENSIONS = ("correctness", "testing", "security", "performance", "maintainability")
SEVERITIES = {"critical", "high", "medium", "low", "note"}
VERDICTS = {"accept", "accept_with_changes", "reject"}


class EvaluationError(ValueError):
    """Raised when an evaluation record is malformed or inconsistent."""


def load_record(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except OSError as exc:
        raise EvaluationError(f"cannot read {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise EvaluationError(f"invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}") from exc
    if not isinstance(value, dict):
        raise EvaluationError("the top-level JSON value must be an object")
    validate_record(value)
    return value


def _required_text(obj: dict[str, Any], key: str, location: str) -> str:
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise EvaluationError(f"{location}.{key} must be a non-empty string")
    return value.strip()


def validate_record(record: dict[str, Any]) -> None:
    """Validate the public evaluation format without executing submitted code."""
    if record.get("schema_version") != SCHEMA_VERSION:
        raise EvaluationError(f"schema_version must be {SCHEMA_VERSION!r}")
    for key in ("task_id", "submission_id", "reviewer", "summary"):
        _required_text(record, key, "record")
    verdict = record.get("verdict")
    if not isinstance(verdict, str) or verdict not in VERDICTS:
        raise EvaluationError(f"verdict must be one of: {', '.join(sorted(VERDICTS))}")

    dimensions = record.get("dimensions")
    if not isinstance(dimensions, dict):
        raise EvaluationError("record.dimensions must be an object")
    missing = [name for name in DIMENSIONS if name not in dimensions]
    extra = [name for name in dimensions if name not in DIMENSIONS]
    if missing or extra:
        details = []
        if missing:
            details.append("missing " + ", ".join(missing))
        if extra:
            details.append("unknown " + ", ".join(str(item) for item in extra))
        raise EvaluationError("record.dimensions: " + "; ".join(details))
    for name in DIMENSIONS:
        item = dimensions[name]
        if not isinstance(item, dict):
            raise EvaluationError(f"dimensions.{name} must be an object")
        score = item.get("score")
        if isinstance(score, bool) or not isinstance(score, int) or not 1 <= score <= 5:
            raise EvaluationError(f"dimensions.{name}.score must be an integer from 1 to 5")
        _required_text(item, "rationale", f"dimensions.{name}")

    findings = record.get("findings")
    if not isinstance(findings, list):
        raise EvaluationError("record.findings must be an array")
    for index, finding in enumerate(findings):
        location = f"findings[{index}]"
        if not isinstance(finding, dict):
            raise EvaluationError(f"{location} must be an object")
        _required_text(finding, "title", location)
        _required_text(finding, "evidence", location)
        _required_text(finding, "recommendation", location)
        severity = finding.get("severity")
        if not isinstance(severity, str) or severity not in SEVERITIES:
            raise EvaluationError(f"{location}.severity must be one of: {', '.join(sorted(SEVERITIES))}")
        dimension = finding.get("dimension")
        if not isinstance(dimension, str) or dimension not in DIMENSIONS:
            raise EvaluationError(f"{location}.dimension must name a supported dimension")

    checks = record.get("checks")
    if not isinstance(checks, list) or not checks:
        raise EvaluationError("record.checks must be a non-empty array")
    for index, check in enumerate(checks):
        location = f"checks[{index}]"
        if not isinstance(check, dict):
            raise EvaluationError(f"{location} must be an object")
        _required_text(check, "name", location)
        status = check.get("status")
        if not isinstance(status, str) or status not in {"passed", "failed", "not_run"}:
            raise EvaluationError(f"{location}.status must be passed, failed, or not_run")
        _required_text(check, "evidence", location)

    _validate_consistency(record)


BLOCKING_SEVERITIES = {"critical", "high"}


def _validate_consistency(record: dict[str, Any]) -> None:
    """Reject records whose verdict contradicts their own evidence.

    An ``accept`` verdict cannot coexist with a failed check or a blocking
    (critical/high) finding, and a ``reject`` verdict must point to at least one
    failed check or finding so the decision is explainable.
    """
    failed = [check["name"] for check in record["checks"] if check["status"] == "failed"]
    blocking = [f["title"] for f in record["findings"] if f["severity"] in BLOCKING_SEVERITIES]
    verdict = record["verdict"]
    if verdict == "accept" and failed:
        raise EvaluationError(
            "verdict 'accept' contradicts failed check(s): " + ", ".join(failed)
        )
    if verdict == "accept" and blocking:
        raise EvaluationError(
            "verdict 'accept' contradicts critical/high finding(s): " + ", ".join(blocking)
        )
    if verdict == "reject" and not failed and not record["findings"]:
        raise EvaluationError("verdict 'reject' needs at least one failed check or finding")


def _cell(text: str) -> str:
    """Make free text safe inside a single Markdown table cell."""
    return " ".join(text.split()).replace("|", "\\|")


def render_markdown(record: dict[str, Any]) -> str:
    """Render a validated record as a portable Markdown review report."""
    validate_record(record)
    lines = [
        f"# Evaluation: {record['task_id']}",
        "",
        f"- **Submission:** `{record['submission_id']}`",
        f"- **Reviewer:** {record['reviewer']}",
        f"- **Verdict:** **{record['verdict'].replace('_', ' ')}**",
        "",
        "## Summary",
        "",
        record["summary"],
        "",
        "## Rubric",
        "",
        "| Dimension | Score | Rationale |",
        "| --- | ---: | --- |",
    ]
    for name in DIMENSIONS:
        item = record["dimensions"][name]
        lines.append(f"| {name.title()} | {item['score']}/5 | {_cell(item['rationale'])} |")
    lines.extend(["", "## Verification", ""])
    for check in record["checks"]:
        lines.append(f"- **{check['status'].replace('_', ' ').title()} — {check['name']}:** {check['evidence']}")
    lines.extend(["", "## Findings", ""])
    if not record["findings"]:
        lines.append("No actionable findings recorded.")
    else:
        for finding in record["findings"]:
            lines.extend([
                f"### [{finding['severity'].upper()}] {finding['title']}",
                "",
                f"**Area:** {finding['dimension'].title()}",
                "",
                f"**Evidence:** {finding['evidence']}",
                "",
                f"**Recommendation:** {finding['recommendation']}",
                "",
            ])
    lines.append(
        "---\nGenerated by ReviewBench. Review conclusions are human-authored; "
        "checks are evidence, not a substitute for judgment."
    )
    return "\n".join(lines).rstrip() + "\n"
