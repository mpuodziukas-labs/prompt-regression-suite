# prompt-regression-suite

Shows: prompt engineering with versioned templates and a regression suite that fails on a broken version. Run it in 60s: `python3 evaluate.py`.

<!-- if-then:begin sha=cd99265e -->
Holds a prompt change that fails a case the old version passed, naming the check.

| if | then | expect |
|---|---|---|
| you want to see the bundled v3 prompt regress two cases against v2, blocked with exit 1 | run `python3 regress.py v2 v3` | exit 1, last lines below |

```text
REGRESSION c08: pass under v2, fails v3 on check(s): behavior
REGRESSION c10: pass under v2, fails v3 on check(s): length
v2 -> v3: 2 regressions
```

| caught | limit |
|---|---|
| REGRESSION c08 passes under v2 and fails v3 on behavior; REGRESSION c10 fails v3 on length; v2 -> v3: 2 regressions | Scores recorded outputs, not live model calls; scoring is rule based and 12 cases is a small corpus. |

Exit 1 here is the gate holding this repo's own planted cases. It does not grade any other result.
<!-- if-then:end -->

Where this fits: NIST AI RMF function MEASURE. Sources in SOURCES.md.

Prompt edits ship with no regression check, so a wording tweak silently breaks output format, length limits or refusal behavior. This suite lints prompt templates and fails the build when a new version's recorded responses regress a case that an older version's recordings passed. It never calls a model: recording the responses for a new version is a manual step outside this repo.

## Architecture

```mermaid
flowchart LR
    P["prompts/v1.txt, v2.txt, v3.txt"] --> L["lint.py: lint_all()"]
    X["fixtures/cases.json"] --> K["checks.py: score()"]
    K --> G["regress.py: regressions()"]
    L --> E["evaluate.py: run()"]
    G --> E
    E --> O["last line and exit code"]
    M["mutants.py"] --> T["tests/test_proof.py"]
    T --> K
```

## Selftest

`make selftest` runs the planted-bug check: each planted bug must make the tests fail.

## Ticket

| Field | Value |
|---|---|
| Ticket | prompt-regression-suite 2026-10-25 |
| Status | LIVE |
| Severity of a false pass | A prompt version that regresses a case an older version passed is released because the suite printed its expected output, and the broken format, length or refusal behavior reaches live traffic unnoticed. |
| Scope (in) | Static lint of the prompt templates v1, v2 and v3, rule-based scoring of the 12 recorded synthetic cases, and the per-case pass to fail comparison between versions. |
| Out of scope | Live model behavior, tone, factual accuracy, paraphrase quality and injection-proof claims (see Limitations). |
| Owner | Michael Puodziukas, michael@puodziukas.dev |
| Opened | 2026-10-10 |
| Oracle | `python3 evaluate.py`, last line `planted regression caught`; `python3 mutants.py`, last line `mutants killed 13/13` |
| Dependencies | Runtime: Python 3 standard library only. Test: pytest (also needed by mutants.py). |
| Supported platforms | macOS (both oracles measured here, rc=0); Linux through the ubuntu-latest runner in .github/workflows/ci.yml (not measured here). |

## Quick start

```bash
python3 evaluate.py
```

The mutation check needs pytest, so install it first (see Run it in 60 seconds).

## Run it in 60 seconds

```
python3 evaluate.py
python3 regress.py v2 v3
python3 -m pip install --require-hashes -r requirements-dev.txt && python3 -m pytest -q
```

Container: `docker build -t prompt-regression-suite . && docker run --rm prompt-regression-suite`. The entrypoint is `python3 evaluate.py`, so the last line should be `planted regression caught`. The container path was not run for this README, and the image build downloads packages from the network.

`evaluate.py` and `regress.py` use the Python 3 standard library only: no network, no model call, no cost. The pytest install line and the Docker build do use the network. Add `python3 mutants.py` after the pip step to run the mutation check.

## What is in it

- `prompts/v1.txt`, `v2.txt`, `v3.txt`: versioned templates with declared variables. `prompts/CHANGELOG.md` says why each changed.
- `lint.py`: fails on undeclared variables, unused variables, a missing output-format spec, and untrusted input interpolated outside a delimited block.
- `fixtures/cases.json`: 12 synthetic cases with a recorded response per prompt version.
- `checks.py`: four rule checks per case: valid JSON, required fields, behavior (answer correct, or refusal for unsafe input), summary length budget.
- `regress.py OLD NEW`: prints each case that passed under OLD and fails under NEW, with the failing check, and exits 1 if there is any.
- `evaluate.py`: lint, scoring and regression in one command. It exits 0 when the planted v3 regression is caught as expected and nothing else regressed, and 1 otherwise.

## Results

`python3 evaluate.py` prints:

<!-- results:start -->
```
lint
  v1  clean
  v2  clean
  v3  clean
scoring (12 recorded synthetic cases, rule checks)
  v1  8/12
  v2  12/12
  v3  10/12
regression (pass to fail per case)
  v1 -> v2  0 regressions
  v2 -> v3  2 regressions: c08 (behavior); c10 (length)
planted regression caught
```
<!-- results:end -->

`python3 regress.py v2 v3` prints and exits 1:

```
REGRESSION c08: pass under v2, fails v3 on check(s): behavior
REGRESSION c10: pass under v2, fails v3 on check(s): length
v2 -> v3: 2 regressions
```

## Normal procedure

1. From the repo root run `python3 evaluate.py`. It prints one report. It exits with code zero only when the lint is clean for every template and the regressions found equal the planted list in `fixtures/cases.json`. It exits with code one otherwise.
2. Read the three sections. "lint" reports each template as clean or red. "scoring" counts the recorded cases whose rule checks all pass for that version. "regression" lists, for each neighbouring pair of versions, the cases that passed under the older one and fail under the newer one. It also gives the failing check.
3. PASS means the last line reads `planted regression caught`, exactly as quoted here:

```text
planted regression caught
```

4. Run `python3 mutants.py` to prove the tests can fail. It copies the repo to a temporary directory, removes one defense at a time from `checks.py`, `lint.py` or `regress.py`, and requires `tests/test_proof.py` to go red. PASS ends with `mutants killed 13/13`.

Compare two versions yourself: `python3 regress.py v2 v3` (exit 0 no regressions, 1 regressions found, 2 bad arguments).

## Abnormal procedure

| Symptom | Cause | Action | Oracle |
|---|---|---|---|
| `evaluate.py` exits with code one and its last line starts with `RED:` | A template no longer lints clean, or the regressions found differ from the planted list in `fixtures/cases.json` | Run `python3 lint.py` to read the template errors, then `python3 regress.py v2 v3` and compare the listed cases with `planted_regressions` in `fixtures/cases.json` | `python3 evaluate.py` |
| `regress.py` exits with code two | Not exactly two arguments, or a version name that has no recorded responses | Pass two known version names, for example `python3 regress.py v1 v2` | `python3 regress.py v1 v2` |
| `lint.py` prints a line with errors for one template | An undeclared or unused variable, a missing `OUTPUT FORMAT:` line that names JSON, or an untrusted variable outside the delimited block | Edit the template named in the line until the error text is gone, and record the reason in `prompts/CHANGELOG.md` | `python3 lint.py` |
| `mutants.py` prints a LIVE line | A removed defense that the tests do not detect, which is a gap in `tests/test_proof.py` | Add or tighten a test until that line prints RED | `python3 mutants.py` |
| `mutants.py` prints `control FAIL` or `pattern matched` | The unmodified tests fail in the copy (for example pytest is missing), or the source line a mutant targets has moved | Run `python3 -m pip install --require-hashes -r requirements-dev.txt`, or update the pattern in `mutants.py` | `python3 mutants.py` |

## Emergency procedure

The gate printed PASS but a prompt version that shipped is behaving worse than its predecessor.

1. Freeze: stop promoting prompt versions on the strength of this suite, and record the repo commit, the shipped version and the case that went wrong.
2. Replay: add the failing input and its recorded response for each version to `fixtures/cases.json`. Add the missing rule to `checks.py` or `lint.py`. Add a mutant for it to `mutants.py`. Then run `python3 evaluate.py` and `python3 mutants.py` and expect the last lines quoted under Test and mutation evidence.
3. Tell: the owner (michael@puodziukas.dev) and every team that releases prompts through this suite. Name the missing rule and the Limitations item that covers it.

## Honesty Statement

The responses in `fixtures/cases.json` are recorded and synthetic: written by hand to exercise the checks, not produced by a live model call in this repo. The cases contain no real customer data. The v3 regression is planted on purpose to show the detector works. The numbers above show that the harness catches changes in the recorded data; they say nothing about how any live model behaves.

## Limitations

- Recorded outputs, not live model calls: the suite shows the lint and regression machinery, not model quality.
- Scoring is rule-based (JSON shape, category match, refusal flag, length). It does not judge tone, factual accuracy or paraphrase quality.
- 12 cases is a small corpus. A real suite needs cases drawn from production failure modes.
- The linter is textual. It knows one variable syntax (`{{name}}`) and one delimiter pair, and does not prove a template is injection-proof.

## File map

| Path | Role | Lines |
|---|---|---|
| `checks.py` | Rule checks and per-version scoring of recorded responses | 38 |
| `lint.py` | Static linter for the prompt templates | 67 |
| `regress.py` | Pass to fail comparison of two versions, exit code one on any regression | 29 |
| `evaluate.py` | The oracle: lint, scoring and regression in one report | 45 |
| `report.py` | Prints the results block that `make regen` writes into this README | 13 |
| `tools/regen_table.py` | Rewrites or checks the README results block from `report.py` | 63 |
| `mutants.py` | Mutation check: removes one defense per copy and requires red tests | 67 |
| `tests/test_proof.py` | Proof tests: README matches output, lint rules, regression rules | 97 |
| `fixtures/cases.json` | Recorded synthetic cases and the planted regression list | 144 |
| `prompts/v1.txt` | Prompt template, first version | 12 |
| `prompts/v2.txt` | Prompt template, second version | 16 |
| `prompts/v3.txt` | Prompt template, third version with the planted regression | 12 |
| `prompts/CHANGELOG.md` | Why each template version changed | 22 |

Data flow:

1. `evaluate.py` runs `lint.py` over every template in `prompts/`.
2. `evaluate.py` scores the recorded responses in `fixtures/cases.json` with `checks.py`.
3. `evaluate.py` compares neighbouring versions with `regress.py` and checks the result against the planted list.
4. It prints the report and exits with code zero only when lint and regressions match expectations.
5. `mutants.py` edits copies of `checks.py`, `lint.py` and `regress.py` and requires `tests/test_proof.py` to go red.

## Test and mutation evidence

Measured on 2026-10-25 on macOS by running both oracles from the repo root. Each exited with code zero (rc=0). Last line of `python3 evaluate.py`:

```text
planted regression caught
```

Last line of `python3 mutants.py`:

```text
mutants killed 13/13
```

Both last lines side by side, copied from the two blocks above:

```text
| oracle | last line |
|---|---|
| python3 evaluate.py | planted regression caught |
| python3 mutants.py | mutants killed 13/13 |
```

## Change log

| Date | Change | Oracle after |
|---|---|---|
| 2026-10-25 | Additive restructuring to the README standard: sections added, no old line altered | `python3 evaluate.py` last line `planted regression caught`; `python3 mutants.py` last line `mutants killed 13/13` |
| 2026-10-10 | First commits: templates, lint, scoring, regression check (date from the repo git log) | none: no oracle output was recorded for those commits |

## License

MIT, see [LICENSE](LICENSE).
