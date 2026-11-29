# ReviewBench

**A small, deterministic workbench for explaining whether code is correct and reviewable.** ReviewBench validates structured evaluation records and renders them as shareable Markdown. It never executes submitted code and does not use an LLM to invent a verdict: reviewers own the judgment, while the tool keeps the evidence and format consistent.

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
.github/workflows/     Lightweight CI checks
docs/                  Format and design notes
```

## Development

```bash
python -m pip install -e .
python -m compileall -q src
reviewbench validate examples/sample-evaluation.json
```

The input format is documented in [`docs/evaluation-format.md`](docs/evaluation-format.md). The example report is a teaching aid, not an authoritative grading key. Reviewers should record what they actually verified and distinguish observed evidence from assumptions.

## Roadmap

- Add task definitions with explicit acceptance criteria and edge-case prompts.
- Add optional JSON Schema export for editor integrations.
- Add a browser UI after the record format has settled.

## License

MIT. See [`LICENSE`](LICENSE).

