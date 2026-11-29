"""Command-line interface for ReviewBench."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from reviewbench.evaluation import EvaluationError, load_record, render_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="reviewbench", description="Validate and render code evaluation records.")
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="validate an evaluation JSON file")
    validate.add_argument("record", type=Path)
    render = commands.add_parser("render", help="render an evaluation as Markdown")
    render.add_argument("record", type=Path)
    render.add_argument("--output", "-o", type=Path, help="write to a file instead of stdout")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        record = load_record(args.record)
        if args.command == "validate":
            print(f"Valid evaluation: {record['task_id']} / {record['submission_id']}")
            return 0
        markdown = render_markdown(record)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(markdown, encoding="utf-8")
            print(f"Wrote {args.output}")
        else:
            sys.stdout.write(markdown)
        return 0
    except EvaluationError as exc:
        print(f"reviewbench: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"reviewbench: cannot write output: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
