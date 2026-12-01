# Environment

Python 3.13 (uv picked CPython 3.13.14 on the build machine) with numpy 2.3.5 and pytest 8.4.2, pinned in pyproject.toml and locked in uv.lock.

Fresh machine:

1. Install uv (0.11.31 was used): `brew install uv` or the release binary from github.com/astral-sh/uv/releases.
2. `cd environment && uv sync --frozen` creates environment/.venv from uv.lock.
3. Put the data file at `cache/repos/benchmark_llm_summarization/likert_evaluation_results.json` relative to the folder two levels above this package: `git clone https://github.com/Tiiiger/benchmark_llm_summarization` and `git checkout 4e87890ed070c7db3dd5c1125adb5bde0ccd2eb1`. The loader refuses any file whose sha256 is not 5f9936bb9c09877f758605a1767031d547db8edfd45ab1f93608a0fd6f56b56c. The repository has no license, so the file is not copied into this package.
4. Tests: `environment/.venv/bin/python -m pytest -q tests`.
5. Baseline: `environment/.venv/bin/python scripts/run_baseline.py`. Extension (only after the seal): `environment/.venv/bin/python scripts/run_extension.py`.

The runners import the toolkit module `prt.integrity` from `../../toolkit` for write-once outputs and the seal check.
