# SELECTION

Speed-first selection (Harsh, 1 Dec): 2 candidates, take the first that passes the feasibility gate. The pre-screen file at tracker/eligibility/kathy-mckeown-columbia.json does not exist (checked 2026-12-01), so nothing was taken from it.

Chosen paper: Benchmarking Large Language Models for News Summarization (candidate 1).

## Candidate 1: Benchmarking Large Language Models for News Summarization

- Venue and year: Transactions of the ACL, 2024, DOI 10.1162/tacl_a_00632 (OpenAlex record). Preprint arXiv 2301.13848 v1 (only version on arXiv, checked 2026-12-01).
- Authors (from the arXiv source author block): Tianyi Zhang (Stanford), Faisal Ladhak (Columbia), Esin Durmus (Stanford), Percy Liang (Stanford), Kathleen McKeown (Columbia), Tatsunori B. Hashimoto (Stanford). McKeown is fifth of 6 authors, the Columbia senior author. Zhang and Ladhak are equal-contribution first authors.
- Open-access URL: https://arxiv.org/abs/2301.13848
- Code and data: https://github.com/Tiiiger/benchmark_llm_summarization, commit 4e87890ed070c7db3dd5c1125adb5bde0ccd2eb1. The repo is a data release (3 JSON files and a README), no analysis code.
- License: no LICENSE file in the repo (checked raw path and a shallow clone; the README states none). The articles inside the data come from CNN/DailyMail and BBC (XSUM). Consequence: the released data stays in private/ and the cache; public files carry only aggregate numbers we compute and our own code.
- Feasibility gate:
  - Authorship: pass (verified above).
  - Access: pass (arXiv PDF and LaTeX source downloaded).
  - Artifact: pass. likert_evaluation_results.json holds 11,100 ratings: 37 settings (19 CNN/DM incl. reference, 18 XSUM incl. reference) x 100 articles x 3 annotators, with summary text, article text and the 3 scores per annotator.
  - Data: pass with the license caveat above (private use only).
  - Compute fit: pass. The primary result to reproduce is Table 2 (per-system means of faithfulness, coherence, relevance) and the Rouge-L row of Table 3 (system-level Kendall tau). Both need pandas, scipy and the rouge-score pip package over 37 x 100 short summaries: seconds to a few minutes on a CPU, no model inference, no paid API.
  - Scale: full scale. Every rating the paper used for these tables is in the release.
- Substance scores: scientific value 22/30 (tests whether a widely cited benchmark result rests on its released ratings), centrality 22/25 (summarization evaluation, her core area), headroom 14/20 (per-annotator variance, bootstrap intervals and the Table 3 correlations at 16 to 19 systems are open to check), scale invariance 15/15 (full data), application and fit 8/10. Total 81/100.

## Candidate 2: Faithful or Extractive? On Mitigating the Faithfulness-Abstractiveness Trade-off in Abstractive Summarization

- Venue and year: ACL 2022 (long), DOI 10.18653/v1/2022.acl-long.100 (OpenAlex record).
- Authors (OpenAlex): Faisal Ladhak (Columbia), Esin Durmus (Stanford), He He (NYU), Claire Cardie (Cornell), Kathleen R. McKeown (Columbia). McKeown is last author.
- Code: https://github.com/fladhak/effective-faithfulness. The README on both branches checked (main and the older default) says code is "coming soon"; no LICENSE file.
- Feasibility gate: fail on artifact (no code or released outputs). Not scored further.

## Why the winner won

Candidate 1 passed every gate item and its primary result is a released-output replay that runs on a CPU in minutes. Candidate 2 failed the artifact check, so no further candidates were needed.
