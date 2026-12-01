# Claims

Every sentence and number that may appear on the site or in the email. Machine-readable copy: claims.json. Evidence paths are package-relative.

## C1

On XSUM zero-shot relevance ratings for 100 of 100 articles, the smallest instruction-tuning gain is larger than the largest size difference among the instruction-tuned models: D = 0.293 Likert points, 95% interval 0.027 to 0.517.

- Label: actual local execution; separately implemented local validation; clean rerun
- Evidence: results/extension-a1/result.json#/D, results/extension-a1/result.json#/bootstrap/D, results/extension-a1/result.json#/n_articles, results/extension-a1-validation.json#/recomputed/primary_interval_95
- Display values: 100, 0.293, 95%, 0.027, 0.517

## C2

The lower bound is above 0, so the sealed decision rule says supported, by a thin margin of 0.027.

- Label: actual local execution
- Evidence: results/extension-a1/result.json#/verdict, results/extension-a1/result.json#/bootstrap/D/0
- Display values: 0, 0.027

## C3

Instruction-tuning gain over the plain model of the same size: 1.977 at 350M, 0.953 at 6.7B, 0.760 at 175B.

- Label: actual local execution
- Evidence: results/extension-a1/result.json#/gaps
- Display values: 1.977, 350M, 0.953, 6.7B, 0.760, 175B

## C4

The largest size difference among instruction-tuned models is 0.467 (95% interval 0.303 to 0.643), and 175B vs 6.7B is equivalent within 0.30 (90% interval -0.160 to 0.043).

- Label: actual local execution
- Evidence: results/extension-a1/result.json#/size_gap, results/extension-a1/result.json#/bootstrap/size_gap, results/extension-a1/result.json#/instruct_size_pairs/175B-6.7B
- Display values: 0.467, 95%, 0.303, 0.643, 175B, 6.7B, 0.30, 90%, -0.160, 0.043

## C5

The pipeline rebuilt 57 of 57 Table 2 cells on CNN/DM within 0.005 before the extension ran.

- Label: released-output replay
- Evidence: results/baseline/replay.json#/n_match, results/baseline/replay.json#/max_abs_diff
- Display values: 57, 2, 0.005

## C6

Our format mechanism was not supported: the gain was smaller on single-sentence plain outputs at 1 of 3 sizes, and the rule needed 2.

- Label: actual local execution
- Evidence: results/extension-a1/result.json#/mechanism_sizes_single_smaller_than_multi, results/extension-a1/result.json#/mechanism_supported
- Display values: 1, 3, 2

## C7

24 of 600 XSUM summary rows are empty in the release, which crashed the first sealed runner; an amendment handled them without touching the primary endpoint.

- Label: actual local execution
- Evidence: AMENDMENT-1.md, results/extension-a1/result.json#/missing_summary_rows, results/extension-wrapper.log
- Display values: 24, 600

## C8

An independent validator passed 25 of 25 checks and rejected 8 of 8 planted corruptions; a clean rerun matched 508 of 508 fields exactly.

- Label: separately implemented local validation; clean rerun
- Evidence: results/extension-a1-validation.json#/passed, results/extension-a1-validation.json#/corruption_tests, results/rerun.json#/n_compared, results/rerun.json#/matched
- Display values: 25, 8, 508

## C9

Seeds 1 to 5 move the interval ends of D by at most 0.0134, and every lower bound stays above 0.

- Label: separately implemented local validation
- Evidence: results/extension-a1-validation.json#/recomputed/seed_check
- Display values: 1, 5, 0.0134, 0

## C10

Per size on XSUM zero-shot relevance (100 articles each): gain 95% intervals 1.687 to 2.257 at 350M, 0.713 to 1.193 at 6.7B, 0.577 to 0.953 at 175B; nonzero differences on 97, 86 and 87 of 100 articles; plain outputs empty on 3, 5 and 0 articles; single-sentence rate plain 0.37, 0.35, 0.06 and instruction-tuned 0.35, 0.63, 1.00; gain on single vs multi-sentence plain outputs 2.351 (37) vs 1.733 (60), 0.752 (35) vs 0.878 (60), 0.889 (6) vs 0.752 (94).

- Label: actual local execution; separately implemented local validation
- Evidence: results/extension-a1/result.json#/bootstrap/gaps, results/extension-a1/result.json#/nonzero_articles, results/extension-a1/result.json#/empty_summary_articles, results/extension-a1/result.json#/single_sentence_rate, results/extension-a1/result.json#/mechanism
- Display values: 100, 95%, 1.687, 2.257, 0.713, 1.193, 0.577, 0.953, 97, 86, 87, 3, 5, 0, 0.37, 0.35, 0.06, 0.63, 1.00, 2.351, 37, 1.733, 60, 0.752, 35, 0.878, 0.889, 6, 94

## C11

Instruction-tuned size pairs on XSUM zero-shot relevance, mean difference with 90% interval: 6.7B minus 350M 0.467 (0.320 to 0.613), 175B minus 350M 0.410 (0.273 to 0.557), 175B minus 6.7B -0.057 (-0.160 to 0.043); only the last is equivalent within 0.30.

- Label: actual local execution
- Evidence: results/extension-a1/result.json#/instruct_size_pairs
- Display values: 0.467, 90%, 0.320, 0.613, 0.410, 0.273, 0.557, -0.057, -0.160, 0.043, 0.30
