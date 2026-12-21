# Preferable for Linux and MacOS
# Windows Configuration: https://www.tilburgsciencehub.com/topics/automation/automation-tools/makefiles/make/#installation

SHELL := /bin/bash

include Makefile.tools

GITVERSION := .bin/gitversion

.PHONY: tools
tools: .bin/gitversion

.PHONY: init
init: tools

.PHONY: all
all: init run

.PHONY: run
run:
	streamlit run app.py

.PHONY: fmt-check
fmt-check:
	ruff format --line-length=120 --no-cache --check

.PHONY: fmt
fmt:
	ruff format --line-length=120 --no-cache

.PHONY: lint-check
lint-check:
	ruff check

.PHONY: lint
lint:
	ruff check --fix --unsafe-fixes

.PHONY: generate-english-bible-json
generate-english-bible-json:
	time PYTHONPATH=. python3 src/bible_generate_json/english/generate_english_bible_dataset.py

.PHONY: generate-vietnamese-bible-json
generate-vietnamese-bible-json:
	time PYTHONPATH=. python3 src/bible_generate_json/vietnamese/generate_vietnamese_bible_dataset.py

.PHONY: test
test:
	time pytest -m unit -vv -rA

.PHONY: promote
promote: tools
	$(GITVERSION) --prefix v bump auto

.PHONY: clean
clean:
	-rm -rf .venv
	-rm -rf .bin
