# IDEAS

## Candidates

1. Interval test of the instruction-tuning claim. Article-clustered paired bootstrap of instruction-tuned minus plain zero-shot relevance at each of 3 model sizes on XSUM, plus an equivalence test of the size gap among instruction-tuned models. Mechanism check: share of each model's summaries that are a single sentence as XSUM's prompt asks.
2. Annotator agreement per setting. Krippendorff alpha for each of the 37 settings, testing whether agreement drops for the top systems where Table 2 differences are smallest.
3. Table 3 stability. Leave-one-system-out and bootstrap intervals for the system-level Kendall tau between Rouge-L and human relevance at 18 or 19 systems.
4. Length as a confound. Regress article-level relevance on summary word count within each dataset and check whether the instruction gap survives the length adjustment.
5. Reference demotion check. Paired bootstrap of reference minus best system on each aspect, testing the claim that references score below most systems.

## Novelty check

- Not searched (quick depth). No citing papers or later work were looked up.
- Closest paper met in the reading: Goyal, Li and Durrett 2022, "News summarization and evaluation in the era of GPT-3", arXiv 2209.12356 (https://arxiv.org/abs/2209.12356). It compares instruction-tuned GPT-3 with fine-tuned models and does not report intervals on the size-versus-instruction split in this release.
- Consequence: candidate 1 is labeled a check of a published claim, not a new finding, until a search is done.

## Chosen hypothesis

Candidate 1. Mechanism: plain GPT-3 zero-shot output often does not follow the "summarize in one sentence" instruction (it continues the article or runs long), and raters mark such output low on relevance; instruction tuning fixes the format, after which size adds little.

Predictions that can be told apart on XSUM zero-shot, 3 sizes (350M, 6.7B, 175B). Let G_s be the instruction-tuned minus plain relevance gap at size s, and S the largest absolute relevance gap between two instruction-tuned sizes (3 pairs). The contrast is D = min_s G_s minus S.

- H-supported: the 95% article-clustered bootstrap lower bound of D is above 0 (the weakest instruction effect beats the strongest size effect among instruction-tuned models).
- H-size-matters: the 95% upper bound of D is below 0.
- Inconclusive: the interval of D contains 0.
- Mechanism check: the plain models' single-sentence rate is lower than the instruction-tuned models' at every size, and the instruction gap shrinks among articles where the plain output is a single sentence. If the gap does not shrink, format compliance does not explain it.

Table 2 already publishes the point means, so the point estimate of D (0.76 minus 0.47 = 0.29 from rounded cells) is known before the run; the new information is its interval and the mechanism check.
