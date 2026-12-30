# Development Guide

> **Keep this guide current.** Whenever a merge request (MR) introduces significant changes to the repository layout, tooling, conventions, or development workflows, please update `DEVELOPMENT.md`, `AGENTS.md`, and (when architecture changes) the high-level system design diagram in `images/mass_handout_high_level_system_design_diagram.png` within that same MR.

Welcome to the developer guide for **`MassHandout`**, a bilingual (English and Vietnamese) Catholic Mass booklet generator and liturgy data retrieval toolkit built with Python, Pydantic, Requests, `python-docx`, Streamlit, Pytest, and Ruff.

---

## Overview & Repository Structure

The active codebase is organized into modular Python packages under `src/`, paired with a Streamlit web interface (`app.py`) and standardized task runners (`Makefile`, `pyproject.toml`, `requirements.txt`):

- **`src/liturgy_of_the_word/`** — Core Liturgy of the Word package containing CLI orchestration and service (`liturgy_of_the_word_service.py`), bilingual section enums (`liturgy_of_the_word_models.py`), Liturgical Calendar API integration (`ordo/`), and Catholic Readings API clients and retrieval services (`bible_reading_retrieval/`):
  - **`src/liturgy_of_the_word/ordo/`** — Integrates with the Liturgical Calendar API (`LiturgicalCalendarAPIWrapper`) for fetching daily liturgical celebrations.
  - **`src/liturgy_of_the_word/bible_reading_retrieval/`** — Integrates with the English (CREA) and Vietnamese (CRVA) Catholic Readings APIs, defines Pydantic data models (`catholic_readings_models.py`), and exposes the unified retrieval service (`bible_reading_retrieval_service.py`).
- **`src/liturgy_of_the_eucharist/`** — Liturgy of the Eucharist models, Vietnamese responses, and assembly service (`liturgy_of_the_eucharist_service.py`).
- **`src/build_booklet/`** — Booklet template assembly (`build_booklet_template_data`) and `.docx` rendering (`create_booklet_docx`) in `builder.py`.
- **`src/bible_generate_json/`** — Generates English (NABRE) and Vietnamese (KT2011) Catholic Bible JSON datasets, normalizes book names via enums, and exposes scripture verse parsing and lookup (`bible_dataset_service.py`).
- **`src/config/`** — Configuration dictionaries for single-date and batch booklet generation.
- **`src/main.py` / `src/run_all.py` / `src/run_experiment.py`** — Synchronous single-date and batch booklet generation entrypoints.
- **Colocated Unit Tests** — Tests live alongside their modules under `src/**/` using `test_*.py` naming and `@pytest.mark.unit()` markers.

### High-Level System Design Diagram

![Mass-Handout-High-Level-System-Design-Diagram](./images/mass_handout_high_level_system_design_diagram.png)

> **Diagram Maintenance:** Whenever an MR introduces or modifies major system components, data flows, or external integrations (e.g., `Liturgy of the Word` / CREA & CRVA, `Liturgy of the Eucharist`, `Song(s)`, `Bible API`, `Mass Handout` Dashboard, or `VEYM App`), update the diagram in Excalidraw (or your diagramming tool) and re-export `images/mass_handout_high_level_system_design_diagram.png` in the same MR.

### Key Paths

| Path | Purpose |
|------|---------|
| `DEVELOPMENT.md` | Human-friendly contributor and development workflow guide. |
| `AGENTS.md` | AI agent context and repository conventions (`CLAUDE.md` and `GEMINI.md` symlink here). |
| `README.md` | Project overview, contributors, usage guide, and embedded high-level system design diagram. |
| `images/mass_handout_high_level_system_design_diagram.png` | High-level system design diagram (maintained in Excalidraw or an equivalent diagramming tool). |
| `Makefile` | Common task commands (`tools`, `init`, `run`, `fmt`, `fmt-check`, `lint`, `lint-check`, `test`, `promote`, `clean`, dataset generation). |
| `Makefile.tools` | Downloads pinned external CLI tools (`.bin/gitversion`) used for semantic version bumping. |
| `.github/workflows/ci.yml` | Staged CI & Release Pipeline (`fmt-check`, `lint-check`, `unit-test` on PR and `main`; post-merge `detect-changes` + `promote`). |
| `pyproject.toml` | Ruff formatting/linting configuration (`line-length = 120`, rules `F`, `W`, `I`) and Pytest discovery settings. |
| `requirements.txt` | Pinned Python dependencies. |
| `app.py` | Streamlit web app entrypoint for generating (with `ReadingLanguageMode` radio selector and date picker) and emailing booklets. |
| `src/main.py` | Synchronous single-date Mass booklet generation entrypoint (`internal_main`, `ReadingLanguageMode`, `CONSTANTS`). |
| `src/run_all.py` | Local batch booklet generator iterating over `EXPERIMENT_CONFIG["dates"]`. |
| `src/run_experiment.py` | Slurm array job generator for HPC batch booklet generation. |
| `src/build_booklet/builder.py` | Template data mapper (`build_booklet_template_data`) and `.docx` booklet builder (`create_booklet_docx`). |
| `src/liturgy_of_the_word/liturgy_of_the_word_service.py` | Service and CLI entrypoint (`generate_liturgy_of_the_word_section_content`) returning `LiturgyOfTheWordContent` (bilingual passages and Ordo celebrations). |
| `src/liturgy_of_the_word/liturgy_of_the_word_models.py` | Bilingual `StrEnum` mappings (`LiturgyOfTheWordSectionEnglish`, `LiturgyOfTheWordSectionVietnamese`) for Liturgy of the Word sections. |
| `src/liturgy_of_the_word/ordo/liturgical_calendar_api.py` | Client wrapper for fetching and caching yearly/daily liturgical celebrations. |
| `src/liturgy_of_the_word/bible_reading_retrieval/bible_reading_retrieval_service.py` | Unified service mapping English and Vietnamese readings into `MassReadingPassages` (`readings`, `citations`, `psalm`, `additionalReadings`). |
| `src/liturgy_of_the_word/bible_reading_retrieval/catholic_readings_models.py` | Pydantic models (`DailyReading`, `HolySaturdayAdditionalReadings`) and JSON normalization helpers. |
| `src/liturgy_of_the_word/bible_reading_retrieval/english/english_catholic_readings_api.py` | HTTP client and parser for the English Catholic Readings API (CREA). |
| `src/liturgy_of_the_word/bible_reading_retrieval/vietnamese/vietnamese_catholic_readings_api.py` | HTTP client and parser for the Vietnamese Catholic Readings API (CRVA). |
| `src/liturgy_of_the_eucharist/` | Liturgy of the Eucharist models, Vietnamese responses, and service (`generate_liturgy_of_the_eucharist_section_content`). |
| `src/bible_generate_json/bible_dataset_service.py` | Bible language enum, Pydantic verse reference model, and reference parsing/lookup. |
| `src/config/` | Booklet generation settings (`single_config.py`, `experiment_config.py`). |

---

## Local Setup & Common Commands

1. **Create a virtual environment and install dependencies:**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Run the Streamlit app:**

   ```bash
   make run
   ```

3. **Run Python modules directly from the repo root:**

   Include `PYTHONPATH=.` when invoking modules under `src/`:

   ```bash
   PYTHONPATH=. python3 -m src.liturgy_of_the_word.liturgy_of_the_word_service
   PYTHONPATH=. python3 -m src.main
   ```

4. **Regenerate Bible JSON datasets (when needed):**

   ```bash
   make generate-english-bible-json
   make generate-vietnamese-bible-json
   ```

---

## Formatting, Linting & Testing

All formatting, linting, and unit test checks are wrapped in the `Makefile` and configured in `pyproject.toml`:

- **Format code & verify formatting** (Ruff, 120-char line length, double quotes, LF line endings, 4-space indentation):
  ```bash
  make fmt        # auto-format app.py and src/**/*.py
  make fmt-check  # verify formatting without modifying files
  ```
- **Lint code & auto-fix** (Ruff rules `F` Pyflakes, `W` pycodestyle warnings, `I` isort import sorting):
  ```bash
  make lint-check # check lint rules
  make lint       # apply lint fixes
  ```
- **Run unit tests** (discovers `src/**/test*.py` marked with `@pytest.mark.unit()`):
  ```bash
  make test
  ```

> **Tip:** When adding new top-level Python files or packages outside `app.py` and `src/**/*.py`, remember to add them to `[tool.ruff].include` in `pyproject.toml`.

### Testing Guidelines
- Write unit tests offline by mocking external HTTP requests (CREA, CRVA, and the Liturgical Calendar API) with `monkeypatch` rather than making live network calls.
- Place tests next to the module they cover using `test_<module>.py`.

---

## Python Coding Conventions

- **File Naming**: Use `snake_case.py` for Python modules and `test_<module>.py` for colocated unit tests.
- **Explicit `None` Checks**: Prefer `if obj is not None:` / `if obj is None:` over `!= None` or implicit truthiness checks on optional values.
- **Strong Typing**: Avoid `Any` wherever possible. Use concrete types, `object`, `Mapping[str, object]`, `TypedDict`, `StrEnum`, `Optional[T]`, Pydantic `BaseModel`, and explicit return type annotations (omit `-> None` on functions returning `None`).
- **Module Constants**: Use `@dataclass` `CONSTANTS` classes (via `dataclasses.dataclass`) for HTTP/API constants to stay consistent with CREA, CRVA, and dataset generator modules.
- **Generated Artifacts**: Do not commit generated `.docx`, `.txt`, or `.venv` files (already excluded in `.gitignore`).

---

## Git, Merge Request & Release Workflow

- **Never push directly to `main`.** Always work on a dedicated feature branch.
- **Branch Naming**: `mass-handout-####`
- **MR Title**: `[MH-####] <feature title>`
- **MR Description**: Briefly summarize all tasks completed in the MR.
- **Pre-Merge Checklist**:
  1. Ensure `make fmt-check`, `make lint-check`, and `make test` all pass.
  2. Verify functionality (include unit tests and/or UI screenshots when applicable).
  3. Update `DEVELOPMENT.md` and `AGENTS.md` if core modules, tooling, or workflows changed, and keep `images/mass_handout_high_level_system_design_diagram.png` (in Excalidraw or elsewhere) up to date when high-level system architecture or integrations change.
  4. Obtain MR approval before merging into `main`.
- **CI Policy**: `.github/workflows/ci.yml` runs `fmt-check`, `lint-check`, and `unit-test` on both `pull_request` (`main`) and post-merge `push` (`main`), and runs `detect-changes` + `promote` on post-merge `push` to `main` when releasable files (`src/*.*`, `AGENTS.md`, `DEVELOPMENT.md`, `README.md`, `pyproject.toml`, `requirements.txt`) change.
- **Version Tagging**: Tag releases on `main` using Semantic Versioning (`vMAJOR.MINOR.PATCH`) via `make promote` (`.bin/gitversion --prefix v bump auto`).
