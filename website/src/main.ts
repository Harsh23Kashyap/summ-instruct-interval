import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Size {
  size: string; gain: number; gain_ci95: [number, number]; nonzero: number; empty_plain: number;
  single_rate_plain: number; single_rate_instruct: number; n_single: number; gain_single: number; n_multi: number; gain_multi: number;
}
interface Pair { pair: string; mean: number; ci90: [number, number]; equivalent: boolean }
interface Study extends StudyData {
  n_articles: number; D: number; D_ci95: [number, number]; size_gap: number; size_gap_ci95: [number, number];
  verdict: string; sizes: Size[]; pairs: Pair[];
}

const PREFS_KEY = "study-047-bench";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const f3 = (x: number) => x.toFixed(3);
const f2 = (x: number) => x.toFixed(2);
const n = (s: string) => `<span class="num">${s}</span>`;
const claim = (d: Study, id: string) => d.claims.find((c) => c.id === id)!.text;

function isStudy(d: StudyData): d is Study {
  const s = d as Study;
  return Array.isArray(s.sizes) && s.sizes.length === 3 && Array.isArray(s.pairs) && typeof s.D === "number" && Array.isArray(s.D_ci95);
}

function ruler(d: Study, selected: string): string {
  const W = 560, left = 64, right = 24, top = 28, row = 52, max = 2.5;
  const x = (v: number) => left + (v / max) * (W - left - right);
  const H = top + row * d.sizes.length + 36;
  const ticks = [0, 0.5, 1, 1.5, 2, 2.5];
  const [s0, s1] = d.size_gap_ci95;
  const rows = d.sizes.map((s, i) => {
    const y = top + i * row + 12;
    const [lo, hi] = s.gain_ci95;
    const weight = s.size === selected ? ' font-weight="700"' : "";
    return `<text x="${left - 10}" y="${y + 15}" text-anchor="end"${weight}>${s.size}</text>
      <rect class="bar" x="${x(0)}" y="${y + 4}" width="${x(s.gain) - x(0)}" height="16"${s.size === selected ? "" : ' opacity="0.55"'}/>
      <line class="whisker" x1="${x(lo)}" x2="${x(hi)}" y1="${y + 12}" y2="${y + 12}"/>
      <line class="whisker" x1="${x(lo)}" x2="${x(lo)}" y1="${y + 6}" y2="${y + 18}"/>
      <line class="whisker" x1="${x(hi)}" x2="${x(hi)}" y1="${y + 6}" y2="${y + 18}"/>
      <text x="${Math.min(x(hi) + 8, W - 50)}" y="${y + (x(hi) + 8 > W - 50 ? -2 : 16)}">${f3(s.gain)}</text>`;
  }).join("");
  const axis = ticks.map((t) => `<line class="grid" x1="${x(t)}" x2="${x(t)}" y1="${top}" y2="${H - 30}"/><text class="muted" x="${x(t)}" y="${H - 12}" text-anchor="middle">${t}</text>`).join("");
  return `<figure class="ruler sheet" id="ruler">
    <p class="label">Instruction-tuning gain per size against the size strip, XSUM zero-shot relevance, ${d.n_articles} articles</p>
    <svg viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="ruler-title" aria-describedby="ruler-table-wrap">
      <title id="ruler-title">Gain bars with 95% intervals for 350M, 6.7B and 175B, all to the right of the shaded strip for S</title>
      ${axis}
      <rect class="strip" x="${x(s0)}" y="${top - 8}" width="${x(s1) - x(s0)}" height="${row * d.sizes.length + 8}"/>
      <line class="strip-line" x1="${x(d.size_gap)}" x2="${x(d.size_gap)}" y1="${top - 8}" y2="${H - 30}"/>
      <text x="${x(d.size_gap) + 4}" y="${top - 12}">S ${f3(d.size_gap)}</text>
      ${rows}
      <line class="axis" x1="${x(0)}" x2="${x(0)}" y1="${top - 8}" y2="${H - 30}"/>
    </svg>
    <figcaption>Bars: instruction-tuned minus plain GPT-3 of the same size, Likert points, whiskers 95% intervals. Shaded strip: S, the largest size difference among the instruction-tuned models, with its 95% interval. D is the gap between the shortest bar and S.</figcaption>
    <div class="scroll-region" id="ruler-table-wrap" role="region" aria-label="Gain values as a table" tabindex="0">
      <table><thead><tr><th scope="col">Size</th><th scope="col" class="num">Gain</th><th scope="col" class="num">95% interval</th></tr></thead>
      <tbody>${d.sizes.map((s) => `<tr><td>${s.size}</td><td class="num">${f3(s.gain)}</td><td class="num">${f3(s.gain_ci95[0])} to ${f3(s.gain_ci95[1])}</td></tr>`).join("")}
      <tr><td>S (size difference)</td><td class="num">${f3(d.size_gap)}</td><td class="num">${f3(d.size_gap_ci95[0])} to ${f3(d.size_gap_ci95[1])}</td></tr></tbody></table>
    </div>
  </figure>`;
}

function render(d: Study): void {
  const sizes = d.sizes.map((s) => s.size);
  const smallest = d.sizes.reduce((a, b) => (b.gain < a.gain ? b : a));
  const prefs = readPrefs(PREFS_KEY, { size: smallest.size, compare: sizes[0] });
  let selected = sizes.includes(prefs.size) ? prefs.size : smallest.size;
  let compare = sizes.includes(prefs.compare) && prefs.compare !== selected ? prefs.compare : sizes.find((s) => s !== selected)!;
  const [dlo, dhi] = d.D_ci95;

  app.innerHTML = `
  <section class="lead" aria-labelledby="q">
    <div class="lead-text">
      <h1 id="q">Did instruction tuning matter more than model size?</h1>
      <p><strong>What the paper reported.</strong> Human raters scored instruction-tuned GPT-3 summaries higher than summaries from the corresponding plain models. The authors found that tuning mattered more than model size for zero-shot summarization.</p>
      <p class="finding"><strong>What we found, XSUM zero-shot relevance.</strong> ${claim(d, "C1")} ${claim(d, "C2")}</p>
      <p><strong>Control.</strong> Each instruction-tuned model is paired with the plain GPT-3 model of the same size on the same ${d.n_articles} articles, prompt and rater pool.</p>
      <div class="saved sheet">
        <p class="label">The smallest tuning gain</p>
        <p>At ${smallest.size} the gain is ${n(f3(smallest.gain))} (95% interval ${n(f3(smallest.gain_ci95[0]))} to ${n(f3(smallest.gain_ci95[1]))}), the shortest of the 3 bars, and it still sits above S = ${n(f3(d.size_gap))}.</p>
      </div>
      <div class="actions">
        <a class="button primary" href="#bench">Compare model sizes</a>
      </div>
    </div>
    ${ruler(d, selected)}
  </section>

  <div class="halves">
    <section class="sheet" aria-labelledby="paper-h">
      <h2 id="paper-h">The paper, and our replay of its CNN/DM Table 2</h2>
      <p class="label">Benchmarking Large Language Models for News Summarization, Zhang, Ladhak, Durmus, Liang, McKeown and Hashimoto, TACL 2024</p>
      <h3>Why collect human ratings?</h3>
      <p>Measure how good large language model news summaries really are by collecting fresh human ratings, because the reference summaries in standard datasets are themselves weak.</p>
      <h3>How the summaries were rated</h3>
      <p>Crowd workers rated each model's summaries of news articles from CNN/DM and XSUM for faithfulness, coherence and relevance on a Likert scale. Settings include plain and instruction-tuned GPT-3 models at several sizes, prompted zero-shot or with examples.</p>
      <h3>What we reproduced, CNN/DM</h3>
      <p>${claim(d, "C5")} This is a released-output replay: we recomputed the means from the released ratings; we did not collect new ratings.</p>
    </section>
    <section class="sheet" aria-labelledby="ours-h">
      <h2 id="ours-h">Our study: XSUM zero-shot relevance, ${d.n_articles} articles</h2>
      <h3>How tuning gains compared with size differences</h3>
      <p>The paper compares means. We asked whether the smallest instruction-tuning gain beats the largest size difference once the ${d.n_articles} articles are resampled. ${claim(d, "C3")} ${claim(d, "C4")}</p>
      <h3>Our format check, XSUM plain outputs</h3>
      <p>${claim(d, "C6")} So these ratings do not show that the gain comes from plain models writing more than the one sentence XSUM asks for.</p>
      <h3>How the study handled empty summaries</h3>
      <p>${claim(d, "C7")}</p>
      <h3>Checks</h3>
      <p>${claim(d, "C8")} ${claim(d, "C9")}</p>
    </section>
  </div>

  <section id="bench" aria-labelledby="bench-h">
    <h2 id="bench-h">Size bench: XSUM zero-shot relevance by GPT-3 size</h2>
    <p>Pick a size to read its evidence, compare it with another size, then export the record. Every value comes from the validated result file.</p>
    <div class="bench">
      <fieldset class="sheet">
        <legend>Model size (plain vs instruction-tuned)</legend>
        ${d.sizes.map((s) => `<label class="size-row"><input type="radio" name="size" value="${s.size}" data-size="${s.size}"${s.size === selected ? " checked" : ""}> ${s.size} <span class="num">${f3(s.gain)}</span></label>`).join("")}
      </fieldset>
      <div class="sheet">
        <div id="evidence" aria-live="polite"></div>
        <h3>Compare</h3>
        <p><label for="compare">Compare with</label> <select id="compare">${sizes.map((s) => `<option value="${s}">${s}</option>`).join("")}</select></p>
        <div id="compare-result" aria-live="polite"></div>
        <h3>Walk-through: how D is formed</h3>
        <ol class="steps" id="steps">
          <li>The shortest gain bar is ${smallest.size}: ${n(f3(smallest.gain))}.</li>
          <li>The largest size difference among instruction-tuned models is S = ${n(f3(d.size_gap))}.</li>
          <li>D = ${n(f3(d.D))}, 95% interval ${n(f3(dlo))} to ${n(f3(dhi))}; the lower bound is above ${n("0")}, so the sealed rule reads ${d.verdict}.</li>
        </ol>
        <div class="controls">
          <button type="button" id="play">Play</button>
          <button type="button" id="pause">Pause</button>
          <button type="button" id="reset">Reset</button>
          <span id="playstate" class="label" role="status">paused</span>
        </div>
        <div class="actions"><button type="button" class="primary" id="export">Export comparison record</button></div>
        <p class="label">The record carries the package version, the data sha256 and claim ids; <span class="num">tools/check_export.py</span> checks it against data.json.</p>
      </div>
    </div>
  </section>

  <section aria-labelledby="more-h">
    <h2 id="more-h">Details</h2>
    <details><summary>Application: what the size bench does</summary><div><p>It reads data.json, which the build writes only from the validated result file and only after the validator passed and the input hashes matched. Selecting a size shows that size's gain, interval, article counts and format split; comparing shows the instruction-tuned size difference for the pair. The export is a JSON record that the bundled checker recomputes field by field.</p></div></details>
    <details><summary>Extension: XSUM zero-shot relevance, sealed before the run</summary><div><p>Endpoint D = min over sizes of the instruction-tuning gain, minus the largest instruction-tuned size difference. Supported if the lower end of the 95% article-clustered bootstrap interval is above ${n("0")}. The protocol and code were sealed before the extension ran; one amendment, for the empty summary rows, was sealed before the second run.</p></div></details>
    <details><summary>Reproduction: CNN/DM Table 2, released-output replay</summary><div><p>${claim(d, "C5")}</p></div></details>
    <details><summary>Methods and limits</summary><div>
      <p>This reuses existing ratings. No new summaries were generated and no new ratings were collected. It covers only relevance, only XSUM and only the zero-shot OpenAI settings; faithfulness, coherence and CNN/DM were not tested under this protocol.</p>
      <p>The interval resamples articles with the raters averaged; rater identity is not modelled because the release does not give every setting the same raters, so a lower bound this close to ${n("0")} could reach ${n("0")} under a rater-level model. Model sizes are API names that the paper infers. The XSUM Table 2 means were public before the seal, so the point estimate was known in advance; the interval was not.</p>
    </div></details>
    <details><summary>Evidence: claims behind every number</summary><div><ul>${d.claims.map((c) => `<li><span class="num">${c.id}</span> ${c.text}</li>`).join("")}</ul></div></details>
    <details><summary>Sources and licenses</summary><div>
      <p>Paper: <a href="https://arxiv.org/abs/2301.13848">arXiv 2301.13848</a>. Ratings: <a href="https://github.com/Tiiiger/benchmark_llm_summarization">github.com/Tiiiger/benchmark_llm_summarization</a>. The repository has no license file, so this site carries only our aggregates and no article text, summary text or individual ratings.</p>
      <p>Design audit list: Unslop by Damir Sokolovsky, CC BY 4.0.</p>
    </div></details>
  </section>`;

  const evidence = app.querySelector<HTMLElement>("#evidence")!;
  const compareSel = app.querySelector<HTMLSelectElement>("#compare")!;
  const compareOut = app.querySelector<HTMLElement>("#compare-result")!;
  const steps = [...app.querySelectorAll<HTMLLIElement>("#steps li")];
  const playstate = app.querySelector<HTMLElement>("#playstate")!;

  const pairFor = (a: string, b: string) => d.pairs.find((p) => p.pair === `${a}-${b}` || p.pair === `${b}-${a}`)!;
  const sizeOf = (s: string) => d.sizes.find((x) => x.size === s)!;

  function showEvidence(): void {
    const s = sizeOf(selected);
    const sets = s.size === smallest.size ? `It is the shortest bar, so it sets D = ${n(f3(d.D))}.` : `It clears the S strip; the shortest bar is ${smallest.size}.`;
    evidence.innerHTML = `<h3>${s.size}: instruction-tuned minus plain, ${d.n_articles} articles</h3>
      <dl class="pair-list">
        <dt>Gain</dt><dd>${n(f3(s.gain))} Likert points, 95% interval ${n(f3(s.gain_ci95[0]))} to ${n(f3(s.gain_ci95[1]))}</dd>
        <dt>Articles with a nonzero difference</dt><dd>${n(String(s.nonzero))} of ${n(String(d.n_articles))}</dd>
        <dt>Plain outputs empty in the release</dt><dd>${n(String(s.empty_plain))} of ${n(String(d.n_articles))} articles</dd>
        <dt>Single-sentence rate</dt><dd>plain ${n(f2(s.single_rate_plain))}, instruction-tuned ${n(f2(s.single_rate_instruct))}</dd>
        <dt>Gain by plain output format</dt><dd>single sentence ${n(f3(s.gain_single))} on ${n(String(s.n_single))} articles; multi-sentence ${n(f3(s.gain_multi))} on ${n(String(s.n_multi))}</dd>
      </dl>
      <p class="margin-line">${sets}</p>`;
    app.querySelectorAll<HTMLInputElement>("input[name=size]").forEach((r) => { r.checked = r.value === selected; });
    [...compareSel.options].forEach((o) => { o.disabled = o.value === selected; });
    if (compare === selected) compare = sizes.find((x) => x !== selected)!;
    compareSel.value = compare;
    showCompare();
    app.querySelector("#ruler")!.outerHTML = ruler(d, selected);
    writePrefs(PREFS_KEY, { size: selected, compare });
  }

  function showCompare(): void {
    const p = pairFor(selected, compare);
    const a = sizeOf(selected), b = sizeOf(compare);
    const [hiS, loS] = p.pair.split("-");
    compareOut.innerHTML = `<dl class="pair-list">
      <dt>Gain, ${a.size} and ${b.size}</dt><dd>${n(f3(a.gain))} and ${n(f3(b.gain))}</dd>
      <dt>Instruction-tuned ${hiS} minus ${loS}</dt><dd>${n(f3(p.mean))}, 90% interval ${n(f3(p.ci90[0]))} to ${n(f3(p.ci90[1]))}</dd>
      <dt>Equivalent within ${n("0.30")}</dt><dd>${p.equivalent ? "yes" : "no"}</dd>
    </dl>`;
  }

  app.querySelectorAll<HTMLInputElement>("input[name=size]").forEach((r) => r.addEventListener("change", () => { selected = r.value; showEvidence(); }));
  compareSel.addEventListener("change", () => { compare = compareSel.value; showCompare(); writePrefs(PREFS_KEY, { size: selected, compare }); });

  const highlight = (i: number) => steps.forEach((li, k) => li.classList.toggle("on", k <= i));
  const play = new Playback(steps.length, 1600, highlight, (st) => { playstate.textContent = st; });
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = app.querySelector<HTMLButtonElement>("#pause")!;
  const resetBtn = app.querySelector<HTMLButtonElement>("#reset")!;
  const motionPath = () => {
    const still = reducedMotion.matches;
    playBtn.hidden = still; pauseBtn.hidden = still; resetBtn.hidden = still;
    if (still) { highlight(steps.length - 1); playstate.textContent = "all steps shown"; } else highlight(-1);
  };
  motionPath();
  reducedMotion.addEventListener("change", motionPath);
  playBtn.addEventListener("click", () => { if (playstate.textContent === "done") play.reset(); play.play(); });
  pauseBtn.addEventListener("click", () => play.pause());
  resetBtn.addEventListener("click", () => { play.reset(); highlight(-1); });

  app.querySelector("#export")!.addEventListener("click", () => {
    downloadJson(`study-047-${selected}-vs-${compare}.json`, {
      kind: "size comparison, XSUM zero-shot relevance",
      selected, compare, selected_values: sizeOf(selected), compare_values: sizeOf(compare), pair: pairFor(selected, compare),
      D: d.D, D_ci95: d.D_ci95, size_gap: d.size_gap,
    }, d, ["C1", "C3", "C4", "C10", "C11"]);
  });

  showEvidence();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!isStudy(data)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
