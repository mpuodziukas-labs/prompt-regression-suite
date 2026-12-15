PYTHON ?= python3

.PHONY: test mutants regen check

# RESULTS_CMD prints the README results block from the oracle's own output
RESULTS_CMD ?= $(PYTHON) report.py

# what CI runs: lint and oracle, the planted regression check, then the pytest suite
test:
	$(PYTHON) lint.py
	$(PYTHON) evaluate.py
	$(PYTHON) -m pytest -q

# removes each defense in a scratch copy; exit 0 only if every mutant turns the suite red
mutants:
	$(PYTHON) mutants.py

# rewrite the README results block from the repo's own code and data
regen:
	$(PYTHON) tools/regen_table.py --cmd "$(RESULTS_CMD)"

# exit 1 if the README results block differs from what report.py prints
check:
	$(PYTHON) tools/regen_table.py --check --cmd "$(RESULTS_CMD)"

.PHONY: selftest
selftest: mutants  ## planted-bug run: every planted bug must be caught
