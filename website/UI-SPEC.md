# UI spec: instruction tuning against model size in news summary ratings

## Audience and job

A summarization researcher (the paper's authors and their students) who knows the benchmark. In under a minute they should see the question, what the paper reported, what our interval says, and the control. Then they pick a GPT-3 size, read its evidence, compare it with another size and export a record that a bundled checker accepts.

## Direction

- Product: an independent check of one claim from a news summarization benchmark, built on its released human ratings.
- Character: exact, editorial, a little dry.
- World: a newspaper copy desk. Proof sheets on warm newsprint, black body ink, a magenta proofreader's mark where an editor flags the one thing that matters.
- Moment: the gain ruler. Three bars (instruction-tuning gain at 350M, 6.7B and 175B, each with its 95% interval) drawn against a shaded magenta strip that marks S, the largest size difference among the instruction-tuned models. D is the distance from the shortest bar to that strip.
- Signature: the magenta proof strip for S. It appears in the ruler and as a thin left rule on the evidence sheet line that states the margin. Nowhere else.

## Type pairing

- Headings and body: Georgia (system serif, reads like newsprint), weights 400 and 700 for h1 only at regular size steps.
- Labels and controls: Franklin Gothic Medium, falling back to Arial Narrow and system sans, sentence case, normal tracking.
- Figures: ui-monospace with tabular numerals for every rating and interval.
- Scale (rem): 0.875, 1, 1.125, 1.375, 1.75, 2.25. Line height 1.55 body, 1.2 headings.

## Palette and contrast

Declared in palette.json, checked by `prt contrast`. Light: paper #f6f2ea, sheet #fffdf8, ink #1f1c18 (16.69 on sheet), muted #5b554b (7.26), accent ink #9a2a62 for links and selected controls (7.17), accent mark #d14b8f for the S strip only (4.04, ui). Dark: paper #171512, sheet #221f1b, ink #ece6db, muted #b5ac9e, accent ink #f08cbe, accent mark #e0609f. Gain bars are ink grey, never accent, so the strip is the only colour on the chart.

## Spacing

4px grid. Sheet padding 24, page edge 24 (16 on phones), gap inside a group 8 to 12, between sections 48. Controls at least 44px tall.

## Layout archetype

Copy-desk proof sheet. First screen is a two-column split above 900px: left column has the question, the paper's result, our finding with its denominator, the control, the saved example (175B, the size that sets D) and the action; right column holds the gain ruler. Below: the paper half beside our half, each under a heading that names its setting (CNN/DM Table 2 replay; XSUM zero-shot relevance, 100 articles). Then the size bench full width. Then closed disclosures for application, extension, reproduction, methods and limits, evidence, sources and licenses. Everything stacks to one column under 900px and at 200% and 250% text.

## Signature visualisation

Inline SVG gain ruler, built from data.json. X axis: Likert points from 0 to 2.5. One row per size; a bar to the gain, a whisker for the 95% interval, the value in mono. The S strip spans 0.303 to 0.643 (its interval) with a line at 0.467. Text alternative: an adjacent table with the same values, linked by aria-describedby.

## Control states

Size list: radio buttons styled as rows, selected row has the accent ink left rule and bold label. Compare picker: native select. Focus: 3px accent-ink outline with 2px offset on every control. Disabled: none needed. Buttons: walk-through Play, Pause, Reset; Export record.

## Motion

Only the walk-through moves: 3 steps (gain, subtract S, margin), 1.6 s each, user-started, pausable, stops on hidden tabs, ends after the last step. Under reduced motion the Play button is hidden and all 3 steps show at once. No load animations, no hover scaling.

## Copy tone

Plain declaratives with denominators. No exclamation marks, no hype, no em or en dashes. Headings name the setting they cover. The differing or failing result (the format mechanism) is stated in the study half, next to the claim it limits.

## References used

1. The paper's Table 2 layout (arXiv 2301.13848): rows per model setting informed the one-row-per-size ruler and table.
2. Newspaper proof marks in copy editing: the single magenta mark informed the one-accent rule and the S strip.
3. Unslop signs list by Damir Sokolovsky (CC BY 4.0): informed quiet chrome, sentence-case labels, one chart with one highlight colour.
4. W3C WCAG 2.2 focus appearance guidance: informed the 3px outline and 44px targets.
