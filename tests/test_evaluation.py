"""Unit tests for record validation, consistency rules, and Markdown rendering."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from reviewbench.evaluation import EvaluationError, load_record, render_markdown, validate_record

SAMPLE = Path(__file__).resolve().parents[1] / "examples" / "sample-evaluation.json"


@pytest.fixture()
def record() -> dict:
    return json.loads(SAMPLE.read_text(encoding="utf-8"))


def test_sample_record_is_valid(record: dict) -> None:
    validate_record(record)


def test_load_record_reads_sample() -> None:
    loaded = load_record(SAMPLE)
    assert loaded["task_id"] == "py-pagination-001"


def test_load_record_accepts_utf8_bom(tmp_path: Path, record: dict) -> None:
    path = tmp_path / "bom.json"
    path.write_text(json.dumps(record), encoding="utf-8-sig")
    assert load_record(path)["submission_id"] == "candidate-b"


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("{not json", "invalid JSON at line 1"),
        ("[]", "top-level JSON value must be an object"),
    ],
)
def test_load_record_rejects_bad_files(tmp_path: Path, content: str, message: str) -> None:
    path = tmp_path / "bad.json"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(EvaluationError, match=message):
        load_record(path)


def test_load_record_missing_file(tmp_path: Path) -> None:
    with pytest.raises(EvaluationError, match="cannot read"):
        load_record(tmp_path / "missing.json")


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda r: r.update(schema_version="2.0"), "schema_version must be '1.0'"),
        (lambda r: r.update(task_id="   "), r"record.task_id must be a non-empty string"),
        (lambda r: r.update(verdict="maybe"), "verdict must be one of"),
        (lambda r: r["dimensions"].pop("security"), "missing security"),
        (lambda r: r["dimensions"].update(style={"score": 3, "rationale": "x"}), "unknown style"),
        (lambda r: r["dimensions"]["testing"].update(score=6), "integer from 1 to 5"),
        (lambda r: r["dimensions"]["testing"].update(score=True), "integer from 1 to 5"),
        (lambda r: r["dimensions"]["testing"].update(score=3.5), "integer from 1 to 5"),
        (lambda r: r["dimensions"]["testing"].update(rationale=""), "rationale"),
        (lambda r: r.update(findings={}), "findings must be an array"),
        (lambda r: r["findings"][0].update(severity="urgent"), "severity must be one of"),
        (lambda r: r["findings"][0].update(dimension="style"), "supported dimension"),
        (lambda r: r["findings"][0].pop("evidence"), r"findings\[0\].evidence"),
        (lambda r: r.update(checks=[]), "checks must be a non-empty array"),
        (lambda r: r["checks"][0].update(status="skipped"), "passed, failed, or not_run"),
    ],
)
def test_validation_errors_are_specific(record: dict, mutate, message: str) -> None:
    broken = copy.deepcopy(record)
    mutate(broken)
    with pytest.raises(EvaluationError, match=message):
        validate_record(broken)


def test_accept_with_failed_check_is_inconsistent(record: dict) -> None:
    record["verdict"] = "accept"
    record["findings"] = []
    with pytest.raises(EvaluationError, match="contradicts failed check"):
        validate_record(record)


def test_accept_with_blocking_finding_is_inconsistent(record: dict) -> None:
    record["verdict"] = "accept"
    record["checks"] = [{"name": "Smoke", "status": "passed", "evidence": "ran ok"}]
    record["findings"][0]["severity"] = "high"
    with pytest.raises(EvaluationError, match="critical/high finding"):
        validate_record(record)


def test_accept_with_minor_finding_is_allowed(record: dict) -> None:
    record["verdict"] = "accept"
    record["checks"] = [{"name": "Smoke", "status": "passed", "evidence": "ran ok"}]
    record["findings"][0]["severity"] = "low"
    validate_record(record)


def test_reject_needs_supporting_evidence(record: dict) -> None:
    record["verdict"] = "reject"
    record["findings"] = []
    record["checks"] = [{"name": "Smoke", "status": "passed", "evidence": "ran ok"}]
    with pytest.raises(EvaluationError, match="needs at least one failed check"):
        validate_record(record)


def test_render_is_deterministic(record: dict) -> None:
    assert render_markdown(record) == render_markdown(copy.deepcopy(record))


def test_render_contains_every_section(record: dict) -> None:
    output = render_markdown(record)
    for heading in ("# Evaluation: py-pagination-001", "## Summary", "## Rubric",
                    "## Verification", "## Findings", "[MEDIUM] Reject non-positive page sizes"):
        assert heading in output
    assert output.endswith("\n") and not output.endswith("\n\n")


def test_render_escapes_table_breaking_text(record: dict) -> None:
    record["dimensions"]["security"]["rationale"] = "uses a | pipe\nand a newline"
    row = next(line for line in render_markdown(record).splitlines()
               if line.startswith("| Security"))
    assert row == "| Security | 4/5 | uses a \\| pipe and a newline |"


def test_render_without_findings(record: dict) -> None:
    record["verdict"] = "accept_with_changes"
    record["findings"] = []
    assert "No actionable findings recorded." in render_markdown(record)


def test_render_validates_before_rendering(record: dict) -> None:
    record["verdict"] = "unknown"
    with pytest.raises(EvaluationError):
        render_markdown(record)
