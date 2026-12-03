PYTHON ?= python
PORT ?= 8000

.PHONY: docs docserve docbuild test
docs: docserve

docserve:
	$(PYTHON) -m mkdocs serve -a 127.0.0.1:$(PORT)

docbuild:
	$(PYTHON) -m mkdocs build --strict

test:
	$(PYTHON) code/sage/tests/smoke.py

