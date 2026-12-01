# GAP: Benchmarking Large Language Models for News Summarization (arXiv 2301.13848 v1)

## Demonstrated

- Table 2 reports mean human ratings (faithfulness binary, coherence and relevance 1 to 5) for 19 CNN/DM settings and 18 XSUM settings, 100 validation articles per dataset, 3 Mechanical Turk annotators per summary.
- From Table 2 the paper claims that instruction tuning, not model size, drives zero-shot summary quality. Zero-shot XSUM relevance: GPT-3 350M 1.90, 6.7B 3.39, 175B 3.52; the instruction-tuned versions of the same sizes score 3.87, 4.34, 4.28.
- Assumptions: model sizes of the instruction-tuned API models are inferred from API names (footnote 1); the three annotator scores per summary are averaged; bolding uses a significance test the camera-ready caption does not name (a commented line in the LaTeX source says paired bootstrap).

## Reproducible here

- The released file likert_evaluation_results.json (repo commit 4e87890) holds all 11,100 ratings behind Table 2, so every Table 2 cell can be replayed on a CPU with no model calls (evidence label: released-output replay).
- Not reproducible here: generating new summaries (needs the retired OpenAI API models), new human ratings, and Section 4 (writer comparison, out of scope).

## Weakness

- Table 2 gives point means only. There are no intervals, so a reader cannot tell which instruction-versus-plain gaps and which size gaps are larger than the article-to-article and annotator-to-annotator spread at 100 articles.
- The "not model size" half of the claim is an absence of a difference among instruction-tuned models (4.34 vs 4.28 at 6.7B vs 175B on XSUM relevance). An absence needs an interval or an equivalence margin to mean anything; the paper gives neither.
- The paper does not test why plain GPT-3 fails zero-shot. Its Figure 2 example suggests plain models do not produce a summary in the requested form; this is not measured.

## Prior work

- The paper itself (Discussion) says human evaluation of near-human systems "requires a larger number of samples and less noisy measurement", which states the concern but does not quantify it for Table 2.
- Goyal, Li and Durrett 2022, "News summarization and evaluation in the era of GPT-3" (arXiv 2209.12356), cited by the paper, compares instruction-tuned GPT-3 with fine-tuned models but does not isolate instruction tuning against size.
- No later work was searched (quick depth). Whether an interval analysis of these released ratings exists is unknown.

## Outcomes

- Useful: the article-clustered interval of D (weakest instruction gap minus strongest size gap among instruction-tuned models, XSUM zero-shot relevance) lies above 0, and the format-compliance check accounts for part of the instruction gap.
- Tie: the interval of D contains 0 (inconclusive at 100 articles), reported as such.
- Failure: the interval of D lies below 0, or an instruction gap interval includes 0. Either is reported as evidence against the claim as stated.
