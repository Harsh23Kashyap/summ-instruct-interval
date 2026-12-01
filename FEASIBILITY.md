# FEASIBILITY

## Tools

- uv 0.11.31 (Homebrew build, 2026-07-22), CPython 3.13.14 selected by uv, numpy 2.3.5, pytest 8.4.2 (plus its 4 dependencies in uv.lock: 8 packages resolved).
- Install commands used: `cd environment && uv lock && uv sync`. Lockfile: environment/uv.lock.
- No npm, no release binaries, no model weights, no API calls.

## Pinned inputs

- likert_evaluation_results.json, github.com/Tiiiger/benchmark_llm_summarization at commit 4e87890ed070c7db3dd5c1125adb5bde0ccd2eb1, sha256 5f9936bb9c09877f758605a1767031d547db8edfd45ab1f93608a0fd6f56b56c, 11,100 rows. Stored in the shared cache only (no license).
- Paper: arXiv 2301.13848 v1, PDF sha256 9967e74224089e57fd4078e952666a2d1a4c6be01c0430addb91b24e87398f10; Table 2 values copied from tables/table1.tex in the arXiv source bundle.

## Preflight

- `environment/.venv/bin/python -c "import numpy, pytest"` printed 3.13.14 2.3.5 8.4.2.
- `environment/.venv/bin/python -m pytest -q tests`: 7 passed in 3.12 s.
- Row structure: 37 (dataset, model) groups x 300 rows; the baseline runner asserts 3 ratings per article per setting.

## Compute

- The replay and a 10,000-draw bootstrap over 100 articles x 6 settings run on one CPU core; the runners go through `prt heavy` as required.
- Working data inside the package is under 1 MB (JSON results); the 1 data file lives in the cache.

## Limits

- Single-sentence detection in the mechanism check is a regular expression on sentence-final punctuation followed by a capital letter. Abbreviations such as "Mr. Smith" count as a boundary, which can undercount single-sentence outputs. This is fixed in the code before the seal and reported with the result.
