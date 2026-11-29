# Evaluation record format

ReviewBench currently accepts one JSON object per file with `schema_version` set to `1.0`.

## Required top-level fields

- `task_id`, `submission_id`, `reviewer`: non-empty identifiers.
- `verdict`: `accept`, `accept_with_changes`, or `reject`.
- `summary`: the short decision rationale.
- `dimensions`: exactly five rubric dimensions: `correctness`, `testing`, `security`, `performance`, and `maintainability`. Each has an integer `score` from 1 to 5 and a non-empty `rationale`.
- `checks`: one or more checks with a `name`, a status (`passed`, `failed`, `not_run`), and `evidence`.
- `findings`: zero or more actionable issues. Each has `severity`, `dimension`, `title`, `evidence`, and `recommendation`.

## Consistency rules

Beyond shape, ReviewBench rejects records whose verdict contradicts their own evidence:

- `accept` is not allowed while any check is `failed`.
- `accept` is not allowed alongside a `critical` or `high` finding (use `accept_with_changes` or `reject`).
- `reject` must cite at least one `failed` check or one finding, so the decision is explainable.

Free-text rationales are rendered inside a Markdown table, so line breaks are collapsed and `|` characters are escaped automatically.

## Review principles

A score is not a substitute for evidence. A failed check should say what was exercised and what happened. A `not_run` check should explain why. Findings should describe an observable problem and a practical next step. Do not claim code was tested unless the check was actually run.

The CLI validates shape and allowed values. It does not decide whether the review is technically correct, and it does not execute source code from a submission.
