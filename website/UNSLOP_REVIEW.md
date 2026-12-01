# Unslop review

Checked against the Unslop signs list (Damir Sokolovsky, CC BY 4.0, commit 620163e) on 2026-12-01, using 3 views: qa/screenshots/desktop-home.png, qa/screenshots/phone-text-250.png (top 2,600 px cropped) and the tablet 200% QA check.

## Signs found and fixed

- Spacing: the size list sheet stretched to the height of the evidence sheet and left a tall empty block. Fixed with `align-self: start`.
- Type: automatic hyphenation split many words at 250% text ("pa-per", "in-struction"), which read as broken copy. Hyphenation is now manual for body text.
- Layout at large text: label and value pairs in the evidence sheet squeezed the values into a narrow column at 200% text (first QA run). The facts now stack, label above value.
- Layout at large text: default figure margins plus page and sheet padding left the chart 148 px wide on a 390 px phone at 250% text. Figure margins removed and phone padding reduced.
- Motion and stability: the footer moved when results loaded (CLS 0.197 mobile, 0.147 desktop in the first run). The main column now reserves the viewport height.

## Signs checked and absent

No gradients, glows, gradient text, emoji, badges, pills, uppercase tracked labels, exclamation marks, hype words, load animations, hover scaling or decorative blobs. One accent (magenta proof mark) appears only on the S strip, the finding rule and the margin line; links and the primary buttons use the darker accent ink. One chart with one highlight colour.

## Left as is

- The gap under the first-screen text on desktop, beside the taller chart sheet, is kept so the paper half and our half start on one line.
- SEO scores 60 in Lighthouse because the pages carry `noindex` on purpose.

## QA record

Run 1: 35 of 40 checks passed (squeezed text at 200% and 250%, phone overflow at 250%, layout shift in both Lighthouse runs). Run 2 after fixes: 40 of 40. Run 3 after the Unslop fixes: 40 of 40. Earlier reports are in qa/history/.
