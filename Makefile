PYTHON ?= python3

.PHONY: install test lint extract-local bronze-local clean

install:
	$(PYTHON) -m pip install -e '.[dev]'

test:
	$(PYTHON) -m pytest -q

lint:
	ruff check src scripts tests

extract-local:
	PYTHONPATH=src $(PYTHON) scripts/run_extract.py --year 2025

bronze-local:
	PYTHONPATH=src $(PYTHON) scripts/run_bronze_local.py

clean:
	rm -rf artifacts data/landing .pytest_cache
