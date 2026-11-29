"""End-to-end tests for the reviewbench command-line interface."""

from __future__ import annotations

from pathlib import Path

import pytest

from reviewbench.cli import main

SAMPLE = Path(__file__).resolve().parents[1] / "examples" / "sample-evaluation.json"


def test_validate_success(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["validate", str(SAMPLE)]) == 0
    assert "Valid evaluation: py-pagination-001 / candidate-b" in capsys.readouterr().out


def test_validate_failure_exits_2(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text("{}", encoding="utf-8")
    assert main(["validate", str(bad)]) == 2
    assert capsys.readouterr().err.startswith("reviewbench: schema_version")


def test_render_to_stdout(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["render", str(SAMPLE)]) == 0
    assert capsys.readouterr().out.startswith("# Evaluation: py-pagination-001")


def test_render_to_nested_output_file(tmp_path: Path) -> None:
    target = tmp_path / "reports" / "nested" / "review.md"
    assert main(["render", str(SAMPLE), "--output", str(target)]) == 0
    assert target.read_text(encoding="utf-8").startswith("# Evaluation:")


def test_missing_command_is_usage_error() -> None:
    with pytest.raises(SystemExit) as exc:
        main([])
    assert exc.value.code == 2
