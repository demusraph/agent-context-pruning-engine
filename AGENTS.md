# AGENTS.md: ContextSieve Operating Manual

## 1. Project Overview & Core Mission
**ContextSieve** is a high-performance, deterministic context-window optimization engine. Its mission is to reduce LLM token consumption by 60-80% through semantic deduplication, AST-aware pruning, and relevance-weighted summarization. 

**Core Mission:** Maintain a zero-loss information retrieval pipeline that guarantees 100% semantic integrity while stripping redundant boilerplate, comments, and non-essential metadata from source code inputs.

## 2. Local PowerShell Commands
All agents must execute tasks via the following standardized PowerShell interface. Ensure the virtual environment is activated before execution.

*   **Setup:** `./scripts/init.ps1` (Installs `poetry` dependencies, configures pre-commit hooks).
*   **Test:** `pytest tests/ --cov=src --cov-report=term-missing` (Must maintain >95% coverage).
*   **Run:** `python -m contextsieve.cli --input ./data --output ./dist`
*   **Lint:** `ruff check . && mypy src/ --strict` (Zero warnings/errors permitted).
*   **Clean:** `Remove-Item -Recurse -Force .pytest_cache, .mypy_cache, dist/`

## 3. Engineering Invariants
Agents must adhere to these constraints without exception:

*   **Zero-Placeholder Mandate:** No `TODO`, `FIXME`, or `// TODO` comments are permitted in production code. If a feature is incomplete, it must be explicitly stubbed with `raise NotImplementedError("Feature X pending implementation")`.
*   **Typing Strictness:** Every function, method, and class attribute must be explicitly typed. Use `from __future__ import annotations`. No `Any` types allowed unless explicitly justified in a comment block.
*   **Encoding/Line Endings:** All files must be `UTF-8` encoded. Line endings must be `LF` (Unix-style). Agents must verify `.gitattributes` configuration before committing.
*   **Modularity:** Circular imports are forbidden. Use dependency injection for all I/O-bound services.
*   **Immutability:** Prefer `dataclasses(frozen=True)` for all state-carrying objects.

## 4. Self-Healing & Error Recovery Protocol
When a process fails, agents must follow this recursive diagnostic loop:

1.  **Traceback Analysis:** Extract the full stack trace. Identify the root cause (e.g., `AttributeError`, `ImportError`, `TypeMismatch`).
2.  **Contextual Inspection:** Read the relevant source file and the immediate dependencies. Do not rely on memory; re-read the file content using `cat` or `Get-Content`.
3.  **Hypothesis Generation:** Formulate a fix based on the `mypy` or `pytest` output.
4.  **Isolation Test:** Create a minimal reproduction script in `tests/repro_issue_#.py` that triggers the error.
5.  **Verification:** Apply the fix, run the reproduction script, and verify that the original test suite passes.
6.  **Cleanup:** Delete the reproduction script before committing.

## 5. Definition of Done (DoD) Quality Gate
A task is only considered "Done" when the following criteria are met:

*   **Functional:** All requirements in the PRD are implemented and verified by unit tests.
*   **Static Analysis:** `mypy --strict` returns zero errors. `ruff` reports zero violations.
*   **Documentation:** All public APIs have Google-style docstrings.
*   **Performance:** Execution time for the test suite is < 5 seconds.
*   **Integration:** The code is merged into the `develop` branch, and the CI pipeline (GitHub Actions) passes all stages.
*   **No Technical Debt:** No commented-out code, no unused imports, and no "magic numbers" (all constants must be defined in `src/contextsieve/config.py`).