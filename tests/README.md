# tests

`test_replay.py` has 7 unit tests: means and the Table 2 comparison, a missing-rating refusal, D on known values, the sentence counter, the cohort rule, the extension runner refusing to start without its seal, and the no-overwrite file helper. Run from the package folder: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests` (7 passed on 2026-12-01).
