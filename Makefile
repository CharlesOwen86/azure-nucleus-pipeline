PYTHON ?= python

.PHONY: help install test lint fmt run scan

help:
	@echo "install  pip install requirements-dev.txt"
	@echo "test     pytest (no Azure)"
	@echo "lint     ruff check"
	@echo "fmt      ruff format"
	@echo "run      on-prem CSVs -> bronze/silver/gold"
	@echo "scan     secret scan"

install:
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements-dev.txt

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check .

fmt:
	$(PYTHON) -m ruff format .

run:
	$(PYTHON) -m nucleus run

scan:
	$(PYTHON) -m nucleus scan
