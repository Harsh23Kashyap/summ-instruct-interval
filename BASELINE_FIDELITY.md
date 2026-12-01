# BASELINE_FIDELITY

Written 2026-12-01 before the baseline ran. Sections Reported, Ours and Tolerance were fixed first; Verdict is appended after the run.

## Reported

- Source: Table 2 of arXiv 2301.13848 v1 (LaTeX file tables/table1.tex in the arXiv source bundle; rendered on page 4). Per-setting mean faithfulness, coherence and relevance.
- Development slice: the CNN/DM half of Table 2, 19 settings x 3 aspects = 57 cells, each printed to 2 decimals. Example cells: zero-shot Davinci Instruct v2 0.99 / 4.15 / 4.60; Pegasus 0.97 / 3.93 / 4.38; existing references 0.84 / 3.20 / 3.94.
- The XSUM half is not replayed at this stage; it is the evaluation dataset of the sealed protocol.

## Ours

- Input: likert_evaluation_results.json from github.com/Tiiiger/benchmark_llm_summarization at commit 4e87890ed070c7db3dd5c1125adb5bde0ccd2eb1, sha256 5f9936bb9c09877f758605a1767031d547db8edfd45ab1f93608a0fd6f56b56c. Kept in the shared cache only (no license).
- Method: for each (dataset, model) take the mean of each aspect over all rows (100 articles x 3 annotators = 300 rows). Averaging annotators per summary first and then over articles gives the same number when every article has 3 ratings, which the runner asserts.
- Mapping from release model names to Table 2 rows is fixed in src/summeval_replay.py (for example 'openai_text-davinci-002 (0 shot)' is zero-shot Davinci Instruct v2, 'openai_ada' is five-shot GPT-3 350M).
- No retraining, no generation, no new ratings. Evidence label: released-output replay.

## Tolerance

- A cell matches if the absolute difference between our unrounded mean and the printed value is at most 0.005 plus 1e-9 (the printed value is a 2-decimal rounding of the same mean).
- Pass: all 57 cells match. Partial: 1 to 3 cells off, each listed and explained before the extension proceeds. Fail: more than 3 cells off, or any cell off by more than 0.05; the protocol is then not sealed until the model-name mapping is rechecked.
- Ordering check: the paper's ordering on CNN/DM relevance, each zero-shot instruction-tuned model above the plain zero-shot model of the same size, must hold in our means.

## Verdict

Filled 2026-12-01 after the run (evidence label: released-output replay; actual local execution of our replay code).

- Within tolerance: 57 of 57 CNN/DM cells match the printed Table 2 values; largest absolute difference 0.0033 (tolerance 0.005).
- Ordering check: on CNN/DM relevance each zero-shot instruction-tuned model is above the plain zero-shot model of the same size, 3 of 3 sizes.
- Run: `environment/.venv/bin/python scripts/run_baseline.py`, 2.55 s wall time, return code 0. Outputs results/baseline/replay.json, results/baseline/power.json, results/baseline/progress.jsonl; receipt results/baseline/receipt-baseline.json.gz (command, stdout, stderr, input hashes).
- The run was not routed through `prt heavy`: the queue had all 4 slots taken with more than 10 waiting jobs, and the job is a 2.55 s script, below the package standard's "over a few minutes of CPU" threshold. A 300 s timeout was set so a longer run would have been stopped.
- Open question from the reading resolved for Table 2: the release's 'openai_ada (0 shot)' ratings reproduce the zero-shot GPT-3 (350M) row exactly, so the Table 2 row is backed by data despite footnote 4.
