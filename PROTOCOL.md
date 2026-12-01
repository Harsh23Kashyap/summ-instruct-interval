# PROTOCOL: interval test of "instruction tuning, not model size" on XSUM zero-shot ratings

## Status at registration

UNRUN; locally frozen. Registered 2026-12-01 at quick depth. Sealed files: this protocol, src/summeval_replay.py, scripts/run_extension.py, scripts/run_baseline.py, tests/test_replay.py, environment/uv.lock, environment/pyproject.toml. The baseline replay ran before the seal (BASELINE_FIDELITY.md, 57 of 57 cells match); the extension has not run.

## Question

In the released human ratings of arXiv 2301.13848 v1, is the weakest zero-shot instruction-tuning gain on XSUM relevance larger than the largest size difference among the instruction-tuned models, once article-to-article variation is taken into account?

## Hypothesis

Plain GPT-3 zero-shot output often does not follow the one-sentence summary instruction, and raters score such output low on relevance; instruction tuning fixes the format, after which size adds less than instruction tuning does. Prediction: the 95% interval of D (defined under Primary endpoint) lies above 0.

## Data

likert_evaluation_results.json, github.com/Tiiiger/benchmark_llm_summarization at commit 4e87890ed070c7db3dd5c1125adb5bde0ccd2eb1, sha256 5f9936bb9c09877f758605a1767031d547db8edfd45ab1f93608a0fd6f56b56c (checked by the loader). XSUM rows of 6 settings: 'openai_ada (0 shot)', 'openai_curie (0 shot)', 'openai_davinci (0 shot)', 'openai_text-ada-001 (0 shot)', 'openai_text-curie-001 (0 shot)', 'openai_text-davinci-002 (0 shot)'. Each has 100 articles x 3 annotators. No license: data stays in the shared cache; outputs carry only aggregates.

## Evaluation cohort

- Rule fixed now: XSUM articles ordered by sha256 of the article text, first N, with N = 100 (all XSUM articles).
- N is the smallest cohort that clears the precision floor (95% half-width of D at most 0.25 Likert points). On the CNN/DM development slice the half-width at 100 articles was 0.245, so the sqrt(100/n) scaling rule gives n_min = 100; no smaller cohort clears the floor.
- Development slice used before the seal: CNN/DM only (baseline replay and the discriminating-power check). No XSUM article-level number was computed before the seal (results/exposure-ledger.md). The XSUM point means are public in Table 2.

## Methods

- Per article and setting, average the 3 annotators' relevance scores.
- G_s = mean over articles of (instruction-tuned minus plain) for size s in 350M, 6.7B, 175B. S = largest absolute difference between the mean relevance of two instruction-tuned sizes (3 pairs). D = min_s G_s minus S.
- Article-clustered nonparametric bootstrap: resample the N articles with replacement, recompute D, G_s and S on the same draw. B = 10,000, numpy default_rng seed 47, percentile 95% intervals.
- Mechanism check: single-sentence rate per setting (regular expression on sentence-final punctuation followed by whitespace and a capital letter, in src/summeval_replay.py), and G_s split by whether the plain model's output for that article is a single sentence.
- Runner: scripts/run_extension.py. It exits if results/freeze.json is missing or any sealed file changed, and refuses to overwrite results/extension/result.json.

## Control

The strongest equally informed comparison in the release: the same 100 articles, the same prompt and the same annotator pool, rated for the plain GPT-3 model of the same API size. Size is controlled by pairing each instruction-tuned model with its same-size plain model; the size effect is measured among the instruction-tuned models on the same articles.

## Primary endpoint

D on XSUM zero-shot relevance, with its 95% bootstrap interval. Numerical target: lower bound above 0 (supported). Upper bound below 0: size matters more than the weakest instruction gain (refuted). Interval containing 0: inconclusive. From rounded Table 2 cells the point estimate is about 0.29 (0.76 minus 0.47); the test is whether the interval excludes 0.

## Analysis plan

- Independent unit: the article (100). Annotators are nested in summaries; the 3 scores are averaged per summary before resampling, and all 6 settings are resampled together per article, keeping the pairing.
- Clustering: by article, as above. Annotator identity is not modeled (the release does not assign the same 3 annotators to every setting).
- Minimum detectable effect and sample size: with the development half-width 0.245 at 100 articles, the smallest D whose interval excludes 0 is about 0.25 Likert points; 100 articles is the full release, so no larger sample exists.
- Discordant-pair floor: not applicable to a Likert mean difference; instead, at least 20 of 100 articles must have a nonzero instruction-minus-plain difference at every size, else the result is reported as inconclusive.
- Equivalence margin for a tie: none for D; the decision rule is the sign of the interval. Secondary: each instruction-tuned size pair is called equivalent if its 90% interval lies within plus or minus 0.30.
- Seeds: 47 for the primary bootstrap. Inconclusive: the 95% interval of D contains 0, or the floor above fails.

## Secondary measures

- G_s intervals for each of 3 sizes, and the S interval.
- Single-sentence rate for each of 6 settings, and G_s among articles where the plain output is single-sentence versus multi-sentence. The mechanism is supported if G_s is smaller on single-sentence plain outputs at 2 or more of 3 sizes.
- The same analysis for faithfulness and coherence is not run; it would be a new protocol.

## Costs

Under 10 s of CPU on one core (the baseline, which reads the same file and runs the same bootstrap on CNN/DM, took 2.55 s). No network, no model calls, no money.

## Rerun tolerance

A clean rerun with the same seed must reproduce D, G_s and S exactly (identical floats) and the interval ends exactly. A rerun with seeds 1 to 5 must give interval ends within 0.03 of the seed-47 ends.

## Failure handling

- Loader hash mismatch, missing ratings (not 3 per article) or a broken seal: stop, record the error log in results/extension/, write AMENDMENT-1.md and use a new run directory. No silent fix.
- A code bug found after the run: keep the first result file, write an amendment with the fix and rerun into a new directory; both are reported.

## Validation scope

- Covered: the arithmetic of D and the bootstrap (unit test with known values), the 3-ratings assertion, write-once outputs and the seal check (tests/test_replay.py), and the pipeline's agreement with Table 2 on CNN/DM (57 of 57 cells).
- Not covered: whether the sentence regex matches a human count (no human labels), and any claim about models outside the 6 zero-shot OpenAI settings.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- Seed rerun check (seeds 1 to 5), not yet scripted.
- Novelty search for later work on intervals for these ratings (quick depth, not searched).
- Table 3 (Rouge-L Kendall tau) replay: needs the rouge-score package; not part of this protocol.
