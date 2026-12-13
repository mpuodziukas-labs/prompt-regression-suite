PYTHON ?= python3

.PHONY: test mutants

# what CI runs: lint and oracle, the planted regression check, then the pytest suite
test:
	$(PYTHON) lint.py
	$(PYTHON) evaluate.py
	$(PYTHON) -m pytest -q

# removes each defense in a scratch copy; exit 0 only if every mutant turns the suite red
mutants:
	$(PYTHON) mutants.py
