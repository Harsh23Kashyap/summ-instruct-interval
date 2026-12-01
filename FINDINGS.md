# Findings

Paper: Benchmarking Large Language Models for News Summarization (Zhang, Ladhak, Durmus, Liang, McKeown, Hashimoto; arXiv 2301.13848 v1, TACL 2024). Data: the released human ratings, likert_evaluation_results.json, github.com/Tiiiger/benchmark_llm_summarization at commit 4e87890. Depth: quick.

## Primary result

On XSUM zero-shot relevance ratings for 100 of 100 articles, the smallest instruction-tuning gain is larger than the largest size difference among the instruction-tuned models. D = 0.293 Likert points, 95% article-clustered bootstrap interval 0.027 to 0.517 (B = 10,000, seed 47). The lower bound is above 0, so the sealed decision rule says "supported". The margin is thin: the lower bound sits 0.027 from 0. Label: actual local execution, separately implemented local validation, clean rerun.

- Instruction-tuning gain G_s (instruction-tuned minus plain GPT-3 of the same API size, mean over 100 articles): 350M 1.977 (95% interval 1.687 to 2.257), 6.7B 0.953 (0.713 to 1.193), 175B 0.760 (0.577 to 0.953).
- Largest size difference among the instruction-tuned models, S = 0.467 (0.303 to 0.643), from the 6.7B minus 350M pair.
- Floor check: the instruction-minus-plain difference is nonzero for 97, 86 and 87 of 100 articles at 350M, 6.7B and 175B (floor 20).
- Precision: the 95% half-width of D is 0.245, inside the 0.25 floor set before the run.
- Seeds 1 to 5 move the interval ends by at most 0.0134 (limit 0.03). The lowest lower bound across those seeds is 0.013, still above 0.

## Control

The control is the plain GPT-3 model of the same API size on the same 100 articles, with the same prompt and the same annotator pool. Paired this way, the instruction-tuned models beat the plain ones at all 3 sizes. Size effect among the instruction-tuned models: 175B and 6.7B are equivalent within plus or minus 0.30 (mean -0.057, 90% interval -0.160 to 0.043). The other 2 pairs are not equivalent: 6.7B minus 350M 0.467 (0.320 to 0.613), 175B minus 350M 0.410 (0.273 to 0.557).

## Baseline replay

Before the extension, the same pipeline rebuilt Table 2 from the released ratings on CNN/DM. 57 of 57 cells match within 0.005, max difference 0.0033. Instruction-tuned is above plain on relevance at 3 of 3 sizes. Label: released-output replay.

## What failed

- The mechanism we proposed is not supported. We expected the gain to come from format: plain models often skip the one-sentence instruction, and raters mark that down. If so, G_s should be smaller where the plain output is already one sentence. That held at 1 of 3 sizes (6.7B: 0.752 on 35 single-sentence articles vs 0.878 on 60 multi-sentence ones), and the rule needed 2. At 350M it went the other way (2.351 on 37 single vs 1.733 on 60 multi). At 175B the single group has only 6 articles.
- Single-sentence rate by setting, out of 100 articles each: plain 350M 0.37, 6.7B 0.35, 175B 0.06; instruction-tuned 0.35, 0.63, 1.00.
- The first sealed runner crashed (exit 1, after 0.734 s) before it wrote any result. 24 of the 600 XSUM summary rows are empty in the release: 9 rows (3 articles) for the plain 350M model and 15 rows (5 articles) for the plain 6.7B model. AMENDMENT-1.md reads them as empty output, reports them as their own group, and adds a check for 3 ratings per article. The primary endpoint uses only ratings, so the amendment cannot move it. The first attempt is kept in results/extension/.

## Checks

- An independent validator (validate/validate_extension.py, which imports nothing from the runner) recomputes the result from the raw release file. 25 of 25 checks pass and 8 of 8 planted corruptions are rejected.
- Clean rerun in fresh directories: 508 of 508 compared fields match exactly.

## Limits

- This uses existing ratings again. No new summaries were generated and no new ratings were collected.
- It covers only relevance, only XSUM, and only the 6 zero-shot OpenAI settings. Faithfulness, coherence and CNN/DM were not tested under this protocol.
- 100 articles is the whole XSUM release, so we could not add more data. The lower bound of D is 0.027, which is close to 0.
- Annotator identity is not modeled, because the release does not give every setting the same 3 annotators.
- Model sizes are API names, and the paper infers them (its footnote 1).
- The sentence count comes from a regular expression that was never compared with human counts.
- The XSUM Table 2 means were public before the seal, so the point estimate (about 0.29) was known in advance. The interval was not.

## Unrun

- Novelty search for later interval analyses of these ratings. Not run at quick depth.
- Table 3 replay (Rouge-L system-level Kendall tau). Needs the rouge-score package and is outside this protocol.
- Faithfulness and coherence versions of the test. These would need a new protocol.
