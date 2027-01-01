# AGENTS.md

> **Keep this file current.** If any future MR introduces a significant change to repository structure, tooling, conventions, or core workflows, update `AGENTS.md` (and the high-level system design diagram in `images/mass_handout_high_level_system_design_diagram.png` when architecture changes) within that same MR so agent context stays accurate.

AI Agent Context for `MassHandout` — A bilingual (English and Vietnamese) Catholic Mass booklet generator and liturgy data retrieval toolkit built with Python, Pydantic, Requests, `python-docx`, Streamlit, Pytest, and Ruff.

## Context

`MassHandout` is organized around modular Python packages under `src/` paired with a Streamlit entry point (`app.py`) and standardized developer tooling (`Makefile`, `pyproject.toml`, `requirements.txt`). As illustrated in `images/mass_handout_high_level_system_design_diagram.png` (embedded in `README.md`), the system assembles a bilingual **Mass Booklet** from **Liturgy of the Word** (CREA and CRVA), **Liturgy of the Eucharist** (congregation responses), and **Song(s)** (image/PDF uploads or typed lyrics), backed by **Bible API** integrations (`English: NABRE -> CAB`, `Vietnamese: CGKPV / KPA`), for delivery to the **Mass Handout (Frontend UI) - Dashboard** and **VEYM App**:

- **`src/liturgy_of_the_word/`**: Core Liturgy of the Word package containing CLI orchestration and service (`liturgy_of_the_word_service.py`), bilingual section enums (`liturgy_of_the_word_models.py`), Liturgical Calendar API integration (`ordo/`), and Catholic Readings API clients and retrieval services (`bible_reading_retrieval/`):
  - **`src/liturgy_of_the_word/ordo/`**: Liturgical Calendar API integration (`LiturgicalCalendarAPIWrapper`).
  - **`src/liturgy_of_the_word/bible_reading_retrieval/`**: Client integrations for the English (CREA) and Vietnamese (CRVA) Catholic Readings APIs, Pydantic data models (`catholic_readings_models.py`), and the unified reading retrieval service (`bible_reading_retrieval_service.py`).
- **`src/liturgy_of_the_eucharist/`**: Liturgy of the Eucharist models, Vietnamese responses, and assembly service (`liturgy_of_the_eucharist_service.py`).
- **`src/build_booklet/`**: Booklet template assembly (`build_booklet_template_data`) and `.docx` rendering (`create_booklet_docx`) in `builder.py`.
- **`src/bible_generate_json/`**: English (NABRE) and Vietnamese (KT2011) Catholic Bible JSON dataset generators, book normalization enums, and scripture verse parsing/lookup services (`bible_dataset_service.py`).
- **`src/config/`**: Configuration modules for single-date and batch booklet generation settings.
- **`src/main.py` / `src/run_all.py` / `src/run_experiment.py`**: Synchronous single-date and batch booklet generation entrypoints.
- **Tests**: Unit tests are colocated with their respective modules under `src/**/` using `test_*.py` naming and `@pytest.mark.unit()` markers.

## Key Paths

| Path | Purpose |
|------|---------|
| `AGENTS.md` | Primary AI agent context and repository conventions (`CLAUDE.md` and `GEMINI.md` symlink here). |
| `README.md` | Project overview, contributors, usage guide, and embedded high-level system design diagram. |
| `images/mass_handout_high_level_system_design_diagram.png` | High-level system design diagram (maintained in Excalidraw or an equivalent diagramming tool). |
| `Makefile` | Developer task runner (`tools`, `init`, `run`, `fmt`, `fmt-check`, `lint`, `lint-check`, `test`, `promote`, `clean`, dataset generation). |
| `Makefile.tools` | Downloads pinned external CLI tools (`.bin/gitversion`) used for semantic version bumping. |
| `.github/workflows/ci.yml` | Staged CI & Release Pipeline (branch & post-merge `fmt-check`, `lint-check`, `unit-test`; post-merge `detect-changes` + `promote`). |
| `pyproject.toml` | Ruff formatting/linting settings (`line-length = 120`, rules `F`, `W`, `I`) and Pytest discovery config. |
| `requirements.txt` | Pinned Python package dependencies. |
| `app.py` | Streamlit web application entrypoint for booklet generation (`ReadingLanguageMode` selector, date picker) and email delivery. |
| `src/main.py` | Synchronous single-date Mass booklet generation entrypoint (`internal_main`, `ReadingLanguageMode`, `CONSTANTS`). |
| `src/run_all.py` | Local batch booklet generator iterating over `EXPERIMENT_CONFIG["dates"]`. |
| `src/run_experiment.py` | Slurm array job generator for HPC batch booklet generation. |
| `src/build_booklet/builder.py` | Template data mapper (`build_booklet_template_data`) and `.docx` booklet builder (`create_booklet_docx`). |
| `src/liturgy_of_the_word/liturgy_of_the_word_service.py` | Service and CLI entrypoint (`generate_liturgy_of_the_word_section_content`) returning `LiturgyOfTheWordContent` (bilingual passages and Ordo celebrations). |
| `src/liturgy_of_the_word/liturgy_of_the_word_models.py` | Bilingual `StrEnum` mappings (`LiturgyOfTheWordSectionEnglish`, `LiturgyOfTheWordSectionVietnamese`) for Liturgy of the Word sections. |
| `src/liturgy_of_the_word/ordo/liturgical_calendar_api.py` | Wrapper for fetching and caching yearly/daily liturgical calendar celebrations. |
| `src/liturgy_of_the_word/bible_reading_retrieval/bible_reading_retrieval_service.py` | Unified service mapping English/Vietnamese API readings into `MassReadingPassages` (`readings`, `citations`, `psalm`, `additionalReadings`). |
| `src/liturgy_of_the_word/bible_reading_retrieval/catholic_readings_models.py` | Pydantic models (`DailyReading`, `HolySaturdayAdditionalReadings`) and JSON normalization helpers. |
| `src/liturgy_of_the_word/bible_reading_retrieval/english/english_catholic_readings_api.py` | HTTP client and parser for the English Catholic Readings API (CREA). |
| `src/liturgy_of_the_word/bible_reading_retrieval/vietnamese/vietnamese_catholic_readings_api.py` | HTTP client and parser for the Vietnamese Catholic Readings API (CRVA). |
| `src/liturgy_of_the_eucharist/` | Liturgy of the Eucharist models, Vietnamese responses, and service (`generate_liturgy_of_the_eucharist_section_content`). |
| `src/bible_generate_json/bible_dataset_service.py` | Bible language enum, Pydantic verse reference model, and reference parsing/lookup logic. |
| `src/config/` | Booklet generation configuration dictionaries (`single_config.py`, `experiment_config.py`). |

## Coding Conventions

- **Version Tagging**: Use Semantic Versioning (`vMAJOR.MINOR.PATCH`) via annotated Git tags on the `main` branch for releases. Post-merge releases are automated via `make promote` (`.bin/gitversion --prefix v bump auto`) in `.github/workflows/ci.yml` whenever releasable files change.
- **Formatting & Linting**: Governed by `pyproject.toml` and `Makefile` using `ruff`:
  - Line length: `120` characters; double quotes; LF line endings; 4-space indentation; docstring code formatting enabled.
  - Lint rule selection: `F` (Pyflakes), `W` (pycodestyle warnings), `I` (isort import sorting).
  - Scope: `app.py` and `src/**/*.py`.
  - Commands: `make fmt` / `make fmt-check` and `make lint` / `make lint-check`.
- **File Naming Conventions**:
  - Python modules and scripts: `snake_case.py` (e.g., `bible_dataset_service.py`).
  - Unit tests: `test_<module>.py` colocated inside `src/**/` (matched by `testpaths = ["src/**/test*.py"]` in `pyproject.toml`).
  - Agent documentation: `AGENTS.md` (with `CLAUDE.md` and `GEMINI.md` symlinks).
- **MR Expectations & Python Best Practices**:
  - All changes must pass `make fmt-check` and `make lint-check`.
  - Use explicit `None` comparisons (`if obj is not None:` / `if obj is None:`) instead of `!= None` or implicit truthy checks on optional values.
  - Avoid `Any` wherever possible; prefer concrete types, `object`, `Mapping[str, object]`, `TypedDict`, `StrEnum`, `Optional[T]`, Pydantic `BaseModel`, and explicit return type annotations (omit `-> None` on functions returning `None`).
  - Use `@dataclass` `CONSTANTS` classes (via `dataclasses.dataclass`) for module HTTP/API constants where matching existing CREA/CRVA and dataset generator patterns.
  - Verify functionality before requesting review (run `make test`, include screenshots for UI changes, and add/update unit tests as coverage expands).
  - Always develop on a dedicated feature branch (never push directly to `main`), ensure all branch checks pass, and obtain an MR approval before merging into `main`.

## AI-Specific Guidance

- **Verification after edits**: Run `make fmt-check`, `make lint-check`, and `make test` after modifying Python files. When invoking `src/` modules directly, run with `PYTHONPATH=.` (e.g., `PYTHONPATH=. python3 -m src.liturgy_of_the_word.liturgy_of_the_word_service` or `PYTHONPATH=. python3 -m src.main`).
- **Offline/Mocked testing**: Unit tests must mock external HTTP calls (such as CREA, CRVA, and Liturgical Calendar endpoints) via `monkeypatch` rather than making live network requests.
- **Tooling scope**: `pyproject.toml` limits `ruff` to `app.py` and `src/**/*.py`; if adding new top-level Python packages or entrypoints, update `[tool.ruff].include` accordingly.
- **Generated & ignored artifacts**: Do not commit generated `.docx`, `.txt`, or `.venv` outputs (already ignored in `.gitignore`).
- **Documentation & diagram parity**: Update `AGENTS.md` and `DEVELOPMENT.md` in the same MR whenever you add core modules, change `Makefile` targets, or introduce new CI checks. When changes affect high-level architecture, component boundaries, or external integrations, also update `images/mass_handout_high_level_system_design_diagram.png` (in Excalidraw or elsewhere) — or explicitly notify the user if the binary diagram needs to be re-exported.

## Commit & MR Conventions

- **Branch Naming**: `mass-handout-####`
- **MR Title**: `[MH-####] <feature title>`
- **MR Description**: Briefly describe all tasks completed in that MR.
- **CI Policy**: `.github/workflows/ci.yml` runs `fmt-check`, `lint-check`, and `unit-test` on both `pull_request` (`main`) and post-merge `push` (`main`), and runs `detect-changes` + `promote` (bumping/pushing a `v*` tag and creating a GitHub Release) on post-merge `push` to `main` when releasable files (`src/*.*`, `AGENTS.md`, `DEVELOPMENT.md`, `README.md`, `pyproject.toml`, `requirements.txt`) change.
