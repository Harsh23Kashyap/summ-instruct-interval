# AMENDMENT-1: missing summaries in the mechanism check

Written 2026-12-01, after the first extension attempt failed and before any primary-endpoint number was seen. PROTOCOL.md and every file it sealed are unchanged (results/freeze.json still matches).

## What failed

First attempt: `environment/.venv/bin/python scripts/run_extension.py`, started 2026-12-01T16:39:15+0530, exit code 1 after 0.734 s. Kept as is in results/extension/ (progress.jsonl, receipt-extension.json.gz) and results/extension-wrapper.log.

The traceback is in `sr.sentence_count`: `AttributeError: 'float' object has no attribute 'strip'`. The crash came in the mechanism step, after the bootstrap and before anything was written or printed, so no D, G_s or S value from that attempt exists.

Cause: in the release file, 24 of the 600 XSUM rows for the 6 zero-shot settings hold NaN in the `summary` field: 9 rows (3 articles) for 'openai_ada (0 shot)' and 15 rows (5 articles) for 'openai_curie (0 shot)'. Those rows still carry 3 relevance ratings per article. The sealed runner assumed every summary is a string.

## Changes

1. A missing summary is read as an empty string, so its sentence count is 0. It counts as "not single-sentence" in the single-sentence rate (denominator stays 100 articles per setting).
2. The mechanism split now has three groups by plain-model sentence count: single (1), multi (2 or more) and empty (0). The sealed runner put everything that was not single into "multi"; empty outputs are now reported on their own so they do not count as multi-sentence. The mechanism rule from PROTOCOL.md is unchanged: supported if G_s on single-sentence plain outputs is smaller than on multi-sentence ones at 2 or more of 3 sizes.
3. The runner checks that every XSUM setting has exactly 3 ratings per article before the analysis. PROTOCOL.md lists this check under Failure handling, but the sealed runner did not call it.
4. The result records the count of missing summary rows and empty-output articles per setting.

Unchanged: data file and hash, cohort rule (first 100 XSUM articles by sha256, which is all 100), D, G_s, S, the bootstrap (B = 10,000, seed 47, percentile 95% intervals), the 20-article nonzero floor, the 90% equivalence check with margin 0.30, and the decision rule. The primary endpoint uses only ratings, so changes 1, 2 and 4 cannot move it.

## New run

- Runner: scripts/run_extension_a1.py, run once through scripts/wrap_extension_a1.py (gzip receipt and progress JSONL).
- Directory: results/extension-a1/. The runner checks results/freeze.json and results/freeze-a1.json and refuses to overwrite result.json.
- Seal: this file and both scripts are sealed in results/freeze-a1.json before the run.
