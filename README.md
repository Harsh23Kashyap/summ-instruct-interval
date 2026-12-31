# Instruction tuning versus size on XSUM: an interval check

This project reuses the human ratings released with "Benchmarking Large Language Models for News Summarization" (Zhang, Ladhak, Durmus, Liang, McKeown, Hashimoto; arXiv 2301.13848 v1, TACL 2024) and asks one question: on XSUM, does the paper's reading that instruction tuning matters more than model size survive an article-level confidence interval?

- [Live study and model comparison](https://harsh23kashyap.github.io/summ-instruct-interval/)
- [GitHub repository](https://github.com/Harsh23Kashyap/summ-instruct-interval)

## Finding

On zero-shot relevance ratings for 100 of 100 XSUM articles, the smallest instruction-tuning gain is larger than the largest size difference among the instruction-tuned models. D = 0.293 Likert points, 95% article-clustered bootstrap interval 0.027 to 0.517 (B = 10,000, seed 47). The sealed decision rule calls this "supported", by a thin margin: the lower bound is 0.027 from 0.

- Control: the plain GPT-3 model of the same API size on the same 100 articles, prompt and annotator pool. Instruction-tuned beats plain at 3 of 3 sizes. Gains: 350M 1.977 (1.687 to 2.257), 6.7B 0.953 (0.713 to 1.193), 175B 0.760 (0.577 to 0.953).
- Largest size difference among instruction-tuned models: S = 0.467 (0.303 to 0.643), 6.7B minus 350M.
- Our proposed mechanism (plain models lose points by breaking the one-sentence format) is not supported: it held at 1 of 3 sizes and the rule needed 2.

FINDINGS.md has the full numbers and limits. CLAIMS.md and claims.json list each claim with its evidence file.

## What was reproduced, extended and built

- Reproduced (released-output replay): Table 2 of the paper on CNN/DM from the released ratings, 57 of 57 cells within 0.005 (max difference 0.0033).
- Extended and measured: the XSUM interval test above, under PROTOCOL.md (sealed before the run) and AMENDMENT-1.md (empty summaries; the first sealed run crashed and is kept in results/extension/).
- Checked: an independent validator (25 of 25 checks, 8 of 8 planted corruptions rejected) and a clean rerun (508 of 508 fields exact).
- Application: website/ is a small page where a reader picks a model size, sees its gain with the article count behind it, compares two instruction-tuned sizes, and exports the comparison as JSON that website/tools/check_export.py can verify.

## Install and run

Commands run from this folder.

- Environment (Python 3.13, numpy 2.3.5, pytest 8.4.2, locked in environment/uv.lock): `uv sync --project environment --frozen`
- Tests: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests` (7 tests)
- Data: clone github.com/Tiiiger/benchmark_llm_summarization at commit 4e87890 into `../../cache/repos/benchmark_llm_summarization`. The repository has no license file, so the ratings are not included here.
- The runners refuse to overwrite saved results, so a rerun goes to a new folder:
  - Baseline replay: `environment/.venv/bin/python -B -c "import runpy; runpy.run_path('scripts/run_baseline.py')['main']('$(mktemp -d)/baseline')"`
  - Extension: `environment/.venv/bin/python -B -c "import runpy; runpy.run_path('scripts/run_extension_a1.py')['main']('$(mktemp -d)/extension-a1')"`
- Validator: `environment/.venv/bin/python -B validate/validate_extension.py --seeds`. It writes results/extension-a1-validation.json and stops if that file exists, so the saved copy must be moved aside first.
- Site: `cd website && npm ci && npm run build && npm run check && npm run preview` (preview binds 127.0.0.1)

## Evidence labels

- actual local execution: the extension run in results/extension-a1/
- separately implemented local validation: validate/validate_extension.py
- clean rerun: results/rerun.json
- released-output replay: the Table 2 baseline in results/baseline/

## Limits

- Existing ratings only. No new summaries or ratings were produced.
- Relevance, XSUM and the 6 zero-shot OpenAI settings only.
- 100 articles is the whole XSUM release, and annotators are averaged, not modeled, so rater variation is not in the interval.
- Model sizes are API names, as the paper infers them.
- The XSUM Table 2 means were public before the protocol was sealed, so the point estimate was known in advance; the interval was not.

## Licenses and credits

Our code is MIT (LICENSE). Data sources and their terms are in DATA_AND_LICENSES.md; third-party credits are in THIRD_PARTY_NOTICES.md.

This independent study has no affiliation with or endorsement from the paper’s authors or their institutions.
