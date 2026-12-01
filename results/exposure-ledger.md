# Exposure ledger

What was looked at before the protocol seal, so later readers can judge how much the design was shaped by the data.

| Date | What was looked at | Dataset | Why |
|---|---|---|---|
| 2026-12-01 | Table 2 point means (all 37 settings, from the paper) | CNN/DM and XSUM | Reading stage; public in the paper |
| 2026-12-01 | Row counts per (dataset, model), field names | both | Structure check, no scores |
| 2026-12-01 | All 57 CNN/DM setting means (baseline replay) | CNN/DM | Baseline fidelity; matches the published Table 2 |
| 2026-12-01 | CNN/DM article-level relevance for the 6 zero-shot OpenAI settings: D = 0.757, 95% CI 0.503 to 0.993, half-width 0.245 | CNN/DM | Discriminating-power check on the development slice |
| 2026-12-01 | No XSUM article-level score, interval or summary text was computed or read | XSUM | Evaluation dataset held out until the seal |
