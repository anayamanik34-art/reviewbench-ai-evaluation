# ReviewBench

[![CI](https://github.com/anayamanik34-art/reviewbench-ai-evaluation/actions/workflows/quality.yml/badge.svg)](https://github.com/anayamanik34-art/reviewbench-ai-evaluation/actions/workflows/quality.yml)

**A small, deterministic workbench for explaining whether code is correct and reviewable.** ReviewBench validates structured evaluation records and renders them as shareable Markdown. It never executes submitted code and does not use an LLM to invent a verdict: reviewers own the judgment, while the tool keeps the evidence and format consistent.

## Architecture

See [the architecture and processing-flow notes](docs/architecture.md) for the validation boundary, rendering pipeline, failure behavior, and scope.

## Why this project

AI code-evaluation work depends on spotting defects, weighing severity, checking edge cases, and explaining a decision clearly. ReviewBench makes those habits visible in a reproducible artifact. The included example is synthetic portfolio material, not a client or employer review.

## Quick start

Requires Python 3.11 or newer.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e .
reviewbench validate examples/sample-evaluation.json
reviewbench render examples/sample-evaluation.json --output review.md
```

To print the report to the terminal, omit `--output`.

## What it checks

- Versioned JSON schema with explicit rubric dimensions, 1–5 scores, verification checks, and findings.
- Clear, actionable errors for malformed files, missing evidence, unsupported statuses, and invalid scores.
- Deterministic Markdown output that preserves reviewer reasoning and verification evidence.
- No execution of candidate code, shell interpolation, network calls, credentials, or runtime model dependency.

## Example output

The sample record demonstrates an `accept_with_changes` review, with a failed boundary check tied to a severity-rated finding. See [`examples/task-py-pagination-001.md`](examples/task-py-pagination-001.md), [`examples/sample-evaluation.json`](examples/sample-evaluation.json), and [`docs/evaluation-format.md`](docs/evaluation-format.md).

## Project layout

```text
src/reviewbench/       Validation, report rendering, and CLI
examples/              Synthetic evaluation record
tests/                 pytest suite: validation, consistency rules, rendering, CLI
.github/workflows/     CI: ruff lint + pytest with coverage on Python 3.11–3.13
docs/                  Format and design notes
```

## Development

```bash
python -m pip install -e ".[dev]"
ruff check .
pytest --cov=reviewbench        # 35 tests, coverage gate at 90%
reviewbench validate examples/sample-evaluation.json
```

CI runs the same lint, tests and a CLI smoke test on every push across Python 3.11, 3.12 and 3.13.

The input format is documented in [`docs/evaluation-format.md`](docs/evaluation-format.md). The example report is a teaching aid, not an authoritative grading key. Reviewers should record what they actually verified and distinguish observed evidence from assumptions.

## Changelog

- **0.2.0**: verdict-consistency rules (an `accept` cannot hide a failed check or a critical/high finding; a `reject` must cite evidence), Markdown table escaping for `|` and line breaks, testable `main(argv)`, a pytest suite with a 90% coverage gate, and multi-version CI.
- **0.1.0**: initial schema validation, Markdown rendering and CLI.

## Roadmap

- Add task definitions with explicit acceptance criteria and edge-case prompts.
- Add optional JSON Schema export for editor integrations.
- Add a browser UI after the record format has settled.

## License

MIT. See [`LICENSE`](LICENSE).

## Screenshots and examples

ReviewBench is a command-line tool, so it has no graphical interface screenshot. Review the [sample evaluation record](examples/sample-evaluation.json) and its [rendered Markdown report](examples/task-py-pagination-001.md) to see the output format.

## Business value

A consistent, evidence-linked review format can make code assessments easier to explain, compare, and audit while keeping the final judgment with the human reviewer.

## Tech stack

Python 3.11+ · JSON evaluation records · command-line interface · pytest · Ruff.
