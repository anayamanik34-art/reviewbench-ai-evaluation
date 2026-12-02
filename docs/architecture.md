# ReviewBench Architecture

## Processing flow

```mermaid
flowchart LR
    A[Evaluation JSON] --> B[Parse input]
    B --> C{Valid schema and values?}
    C -->|No| D[Actionable validation errors]
    C -->|Yes| E[Check verdict against evidence]
    E --> F{Consistent?}
    F -->|No| D
    F -->|Yes| G[Deterministic Markdown renderer]
    G --> H[Report to stdout or file]
```

## Boundaries

- The CLI validates records and renders reviewer-authored decisions; it does not execute submitted code or generate verdicts.
- Validation and rendering are separated from command-line argument handling.
- Input JSON is treated as data. Free text is escaped before Markdown rendering, including table delimiters.
- The output is deterministic for a given evaluation record.

## Failure behavior

Malformed JSON, unsupported schema values, missing evidence, and contradictions between verdicts and findings produce validation errors and a non-zero exit. The CLI reports what needs correction; it does not judge whether a review is technically right.

## Verification

The test suite covers evaluation rules, report formatting, and CLI behavior. GitHub Actions runs linting and coverage-gated tests across Python 3.11–3.13, then smoke-tests the installed CLI. See [quality.yml](../.github/workflows/quality.yml).

## Future scale

The current tool is intentionally a local CLI. A hosted review service would need identity and authorization, storage and retention rules, auditability, and isolation for untrusted inputs. Those are outside the present project scope.
