# Spec

Goal: lint versioned prompt templates and fail when a new template version regresses a recorded case that an older version passed.

Inputs: the templates under `prompts/`; the recorded synthetic cases and the planted regression list in `fixtures/cases.json`.

Outputs: the lint verdict per template, the per-version case scores, the regression list between neighbouring versions, and an exit code.

Success: `make test` exits 0 (lint clean, the planted regression caught, pytest green) and `make mutants` exits 0 (every removed defense turns the suite red).

Limits: live model behavior, tone, factual accuracy, paraphrase quality and injection-proof guarantees are out of scope. See the README Limitations section.

| step | command | what it proves |
|---|---|---|
| lint | `python3 lint.py` | every template declares its variables and names a JSON output format |
| oracle | `python3 evaluate.py` | the regressions found equal the planted list, last line `planted regression caught` |
| regression check | `python3 regress.py v1 v2` | a version pair with no regression exits 0 |
| test suite | `make test` | lint, oracle and pytest pass on the working tree and in a fresh clone |
| mutation pass | `make mutants` | each removed defense turns its tests red, exit 0 only when all are killed |
