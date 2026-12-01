# Data and licenses

| Item | Source | License | Where it lives |
|---|---|---|---|
| Human ratings, likert_evaluation_results.json (11,100 rows) | github.com/Tiiiger/benchmark_llm_summarization, commit 4e87890 | No license file in the repository | Shared cache only (`../../cache/repos/benchmark_llm_summarization`); never copied here. Public files carry only our aggregates (means, intervals, counts). |
| Paper, arXiv 2301.13848 v1 | arxiv.org/abs/2301.13848 | arXiv distribution license as listed on the abstract page | Shared cache only; cited, not copied |
| Our code (src/, scripts/, validate/, tests/, website/ source, build/ and tools/) | this package | MIT (LICENSE) | here |
| Our results (results/) | computed here from the ratings | MIT, as aggregates | here |
| numpy 2.3.5 | PyPI | BSD-3-Clause | installed by uv from environment/uv.lock, not vendored |
| pytest 8.4.2 | PyPI | MIT | installed by uv, not vendored |
| Vite, TypeScript | npm | MIT | website/node_modules, not part of the built site |
| Unslop signs list | heydamir.design/unslop, commit 620163e | CC BY 4.0 | used as a review checklist only; see THIRD_PARTY_NOTICES.md |

The summaries inside the ratings file are model outputs and article text from CNN/DM and XSUM. None of that text is in this package or on the site.
