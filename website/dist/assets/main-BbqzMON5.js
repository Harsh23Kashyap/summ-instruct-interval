(function(){const s=document.createElement("link").relList;if(s&&s.supports&&s.supports("modulepreload"))return;for(const i of document.querySelectorAll('link[rel="modulepreload"]'))d(i);new MutationObserver(i=>{for(const r of i)if(r.type==="childList")for(const g of r.addedNodes)g.tagName==="LINK"&&g.rel==="modulepreload"&&d(g)}).observe(document,{childList:!0,subtree:!0});function l(i){const r={};return i.integrity&&(r.integrity=i.integrity),i.referrerPolicy&&(r.referrerPolicy=i.referrerPolicy),i.crossOrigin==="use-credentials"?r.credentials="include":i.crossOrigin==="anonymous"?r.credentials="omit":r.credentials="same-origin",r}function d(i){if(i.ep)return;i.ep=!0;const r=l(i);fetch(i.href,r)}})();async function I(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const s=await e.json();if(s.schema!==1||!Array.isArray(s.claims))throw new Error("unexpected data shape");return s}function X(e,s){try{const l=localStorage.getItem(e);if(!l)return s;const d=JSON.parse(l);return typeof d=="object"&&d!==null?{...s,...d}:s}catch{return s}}function A(e,s){try{localStorage.setItem(e,JSON.stringify(s))}catch{}}function B(e,s,l,d){const i={schema:1,package_version:l.package_version,data_sha256:l.data_sha256,claim_ids:d,exported_at:new Date().toISOString(),...s},r=new Blob([JSON.stringify(i,null,1)],{type:"application/json"}),g=document.createElement("a");g.href=URL.createObjectURL(r),g.download=e,g.click(),URL.revokeObjectURL(g.href)}const L=window.matchMedia("(prefers-reduced-motion: reduce)");class G{constructor(s,l,d,i){this.steps=s,this.intervalMs=l,this.onStep=d,this.onState=i,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(L.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(s){this.step=Math.max(0,Math.min(s,this.steps-1)),this.onStep(this.step)}stop(s){window.clearInterval(this.timer),this.timer=void 0,this.onState(s)}}const k="study-047-bench",w=document.querySelector("#status"),q=document.querySelector("#error"),p=document.querySelector("#app"),n=e=>e.toFixed(3),P=e=>e.toFixed(2),a=e=>`<span class="num">${e}</span>`,y=(e,s)=>e.claims.find(l=>l.id===s).text;function H(e){const s=e;return Array.isArray(s.sizes)&&s.sizes.length===3&&Array.isArray(s.pairs)&&typeof s.D=="number"&&Array.isArray(s.D_ci95)}function j(e,s){const o=c=>64+c/2.5*472,f=28+52*e.sizes.length+36,M=[0,.5,1,1.5,2,2.5],[z,S]=e.size_gap_ci95,x=e.sizes.map((c,_)=>{const u=28+_*52+12,[$,v]=c.gain_ci95,C=c.size===s?' font-weight="700"':"";return`<text x="54" y="${u+15}" text-anchor="end"${C}>${c.size}</text>
      <rect class="bar" x="${o(0)}" y="${u+4}" width="${o(c.gain)-o(0)}" height="16"${c.size===s?"":' opacity="0.55"'}/>
      <line class="whisker" x1="${o($)}" x2="${o(v)}" y1="${u+12}" y2="${u+12}"/>
      <line class="whisker" x1="${o($)}" x2="${o($)}" y1="${u+6}" y2="${u+18}"/>
      <line class="whisker" x1="${o(v)}" x2="${o(v)}" y1="${u+6}" y2="${u+18}"/>
      <text x="${Math.min(o(v)+8,510)}" y="${u+(o(v)+8>510?-2:16)}">${n(c.gain)}</text>`}).join(""),b=M.map(c=>`<line class="grid" x1="${o(c)}" x2="${o(c)}" y1="28" y2="${f-30}"/><text class="muted" x="${o(c)}" y="${f-12}" text-anchor="middle">${c}</text>`).join("");return`<figure class="ruler sheet" id="ruler">
    <p class="label">Instruction-tuning gain per size against the size strip, XSUM zero-shot relevance, ${e.n_articles} articles</p>
    <svg viewBox="0 0 560 ${f}" role="img" aria-labelledby="ruler-title" aria-describedby="ruler-table-wrap">
      <title id="ruler-title">Gain bars with 95% intervals for 350M, 6.7B and 175B, all to the right of the shaded strip for S</title>
      ${b}
      <rect class="strip" x="${o(z)}" y="20" width="${o(S)-o(z)}" height="${52*e.sizes.length+8}"/>
      <line class="strip-line" x1="${o(e.size_gap)}" x2="${o(e.size_gap)}" y1="20" y2="${f-30}"/>
      <text x="${o(e.size_gap)+4}" y="16">S ${n(e.size_gap)}</text>
      ${x}
      <line class="axis" x1="${o(0)}" x2="${o(0)}" y1="20" y2="${f-30}"/>
    </svg>
    <figcaption>Bars: instruction-tuned minus plain GPT-3 of the same size, Likert points, whiskers 95% intervals. Shaded strip: S, the largest size difference among the instruction-tuned models, with its 95% interval. D is the gap between the shortest bar and S.</figcaption>
    <div class="scroll-region" id="ruler-table-wrap" role="region" aria-label="Gain values as a table" tabindex="0">
      <table><thead><tr><th scope="col">Size</th><th scope="col" class="num">Gain</th><th scope="col" class="num">95% interval</th></tr></thead>
      <tbody>${e.sizes.map(c=>`<tr><td>${c.size}</td><td class="num">${n(c.gain)}</td><td class="num">${n(c.gain_ci95[0])} to ${n(c.gain_ci95[1])}</td></tr>`).join("")}
      <tr><td>S (size difference)</td><td class="num">${n(e.size_gap)}</td><td class="num">${n(e.size_gap_ci95[0])} to ${n(e.size_gap_ci95[1])}</td></tr></tbody></table>
    </div>
  </figure>`}function W(e){const s=e.sizes.map(t=>t.size),l=e.sizes.reduce((t,m)=>m.gain<t.gain?m:t),d=X(k,{size:l.size,compare:s[0]});let i=s.includes(d.size)?d.size:l.size,r=s.includes(d.compare)&&d.compare!==i?d.compare:s.find(t=>t!==i);const[g,T]=e.D_ci95;p.innerHTML=`
  <section class="lead" aria-labelledby="q">
    <div class="lead-text">
      <h1 id="q">Did instruction tuning matter more than model size?</h1>
      <p><strong>What the paper reported.</strong> Human raters scored instruction-tuned GPT-3 summaries higher than summaries from the corresponding plain models. The authors found that tuning mattered more than model size for zero-shot summarization.</p>
      <p class="finding"><strong>What we found, XSUM zero-shot relevance.</strong> ${y(e,"C1")} ${y(e,"C2")}</p>
      <p><strong>Control.</strong> Each instruction-tuned model is paired with the plain GPT-3 model of the same size on the same ${e.n_articles} articles, prompt and rater pool.</p>
      <div class="saved sheet">
        <p class="label">The smallest tuning gain</p>
        <p>At ${l.size} the gain is ${a(n(l.gain))} (95% interval ${a(n(l.gain_ci95[0]))} to ${a(n(l.gain_ci95[1]))}), the shortest of the 3 bars, and it still sits above S = ${a(n(e.size_gap))}.</p>
      </div>
      <div class="actions">
        <a class="button primary" href="#bench">Compare model sizes</a>
      </div>
    </div>
    ${j(e,i)}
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
      <p>${y(e,"C5")} This is a released-output replay: we recomputed the means from the released ratings; we did not collect new ratings.</p>
    </section>
    <section class="sheet" aria-labelledby="ours-h">
      <h2 id="ours-h">Our study: XSUM zero-shot relevance, ${e.n_articles} articles</h2>
      <h3>How tuning gains compared with size differences</h3>
      <p>The paper compares means. We asked whether the smallest instruction-tuning gain beats the largest size difference once the ${e.n_articles} articles are resampled. ${y(e,"C3")} ${y(e,"C4")}</p>
      <h3>Our format check, XSUM plain outputs</h3>
      <p>${y(e,"C6")} So these ratings do not show that the gain comes from plain models writing more than the one sentence XSUM asks for.</p>
      <h3>How the study handled empty summaries</h3>
      <p>${y(e,"C7")}</p>
      <h3>Checks</h3>
      <p>${y(e,"C8")} ${y(e,"C9")}</p>
    </section>
  </div>

  <section id="bench" aria-labelledby="bench-h">
    <h2 id="bench-h">Size bench: XSUM zero-shot relevance by GPT-3 size</h2>
    <p>Pick a size to read its evidence, compare it with another size, then export the record. Every value comes from the validated result file.</p>
    <div class="bench">
      <fieldset class="sheet">
        <legend>Model size (plain vs instruction-tuned)</legend>
        ${e.sizes.map(t=>`<label class="size-row"><input type="radio" name="size" value="${t.size}" data-size="${t.size}"${t.size===i?" checked":""}> ${t.size} <span class="num">${n(t.gain)}</span></label>`).join("")}
      </fieldset>
      <div class="sheet">
        <div id="evidence" aria-live="polite"></div>
        <h3>Compare</h3>
        <p><label for="compare">Compare with</label> <select id="compare">${s.map(t=>`<option value="${t}">${t}</option>`).join("")}</select></p>
        <div id="compare-result" aria-live="polite"></div>
        <h3>Walk-through: how D is formed</h3>
        <ol class="steps" id="steps">
          <li>The shortest gain bar is ${l.size}: ${a(n(l.gain))}.</li>
          <li>The largest size difference among instruction-tuned models is S = ${a(n(e.size_gap))}.</li>
          <li>D = ${a(n(e.D))}, 95% interval ${a(n(g))} to ${a(n(T))}; the lower bound is above ${a("0")}, so the sealed rule reads ${e.verdict}.</li>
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
    <details><summary>Extension: XSUM zero-shot relevance, sealed before the run</summary><div><p>Endpoint D = min over sizes of the instruction-tuning gain, minus the largest instruction-tuned size difference. Supported if the lower end of the 95% article-clustered bootstrap interval is above ${a("0")}. The protocol and code were sealed before the extension ran; one amendment, for the empty summary rows, was sealed before the second run.</p></div></details>
    <details><summary>Reproduction: CNN/DM Table 2, released-output replay</summary><div><p>${y(e,"C5")}</p></div></details>
    <details><summary>Methods and limits</summary><div>
      <p>This reuses existing ratings. No new summaries were generated and no new ratings were collected. It covers only relevance, only XSUM and only the zero-shot OpenAI settings; faithfulness, coherence and CNN/DM were not tested under this protocol.</p>
      <p>The interval resamples articles with the raters averaged; rater identity is not modelled because the release does not give every setting the same raters, so a lower bound this close to ${a("0")} could reach ${a("0")} under a rater-level model. Model sizes are API names that the paper infers. The XSUM Table 2 means were public before the seal, so the point estimate was known in advance; the interval was not.</p>
    </div></details>
    <details><summary>Evidence: claims behind every number</summary><div><ul>${e.claims.map(t=>`<li><span class="num">${t.id}</span> ${t.text}</li>`).join("")}</ul></div></details>
    <details><summary>Sources and licenses</summary><div>
      <p>Paper: <a href="https://arxiv.org/abs/2301.13848">arXiv 2301.13848</a>. Ratings: <a href="https://github.com/Tiiiger/benchmark_llm_summarization">github.com/Tiiiger/benchmark_llm_summarization</a>. The repository has no license file, so this site carries only our aggregates and no article text, summary text or individual ratings.</p>
      <p>Design audit list: Unslop by Damir Sokolovsky, CC BY 4.0.</p>
    </div></details>
  </section>`;const o=p.querySelector("#evidence"),f=p.querySelector("#compare"),M=p.querySelector("#compare-result"),z=[...p.querySelectorAll("#steps li")],S=p.querySelector("#playstate"),x=(t,m)=>e.pairs.find(h=>h.pair===`${t}-${m}`||h.pair===`${m}-${t}`),b=t=>e.sizes.find(m=>m.size===t);function c(){const t=b(i),m=t.size===l.size?`It is the shortest bar, so it sets D = ${a(n(e.D))}.`:`It clears the S strip; the shortest bar is ${l.size}.`;o.innerHTML=`<h3>${t.size}: instruction-tuned minus plain, ${e.n_articles} articles</h3>
      <dl class="pair-list">
        <dt>Gain</dt><dd>${a(n(t.gain))} Likert points, 95% interval ${a(n(t.gain_ci95[0]))} to ${a(n(t.gain_ci95[1]))}</dd>
        <dt>Articles with a nonzero difference</dt><dd>${a(String(t.nonzero))} of ${a(String(e.n_articles))}</dd>
        <dt>Plain outputs empty in the release</dt><dd>${a(String(t.empty_plain))} of ${a(String(e.n_articles))} articles</dd>
        <dt>Single-sentence rate</dt><dd>plain ${a(P(t.single_rate_plain))}, instruction-tuned ${a(P(t.single_rate_instruct))}</dd>
        <dt>Gain by plain output format</dt><dd>single sentence ${a(n(t.gain_single))} on ${a(String(t.n_single))} articles; multi-sentence ${a(n(t.gain_multi))} on ${a(String(t.n_multi))}</dd>
      </dl>
      <p class="margin-line">${m}</p>`,p.querySelectorAll("input[name=size]").forEach(h=>{h.checked=h.value===i}),[...f.options].forEach(h=>{h.disabled=h.value===i}),r===i&&(r=s.find(h=>h!==i)),f.value=r,_(),p.querySelector("#ruler").outerHTML=j(e,i),A(k,{size:i,compare:r})}function _(){const t=x(i,r),m=b(i),h=b(r),[O,U]=t.pair.split("-");M.innerHTML=`<dl class="pair-list">
      <dt>Gain, ${m.size} and ${h.size}</dt><dd>${a(n(m.gain))} and ${a(n(h.gain))}</dd>
      <dt>Instruction-tuned ${O} minus ${U}</dt><dd>${a(n(t.mean))}, 90% interval ${a(n(t.ci90[0]))} to ${a(n(t.ci90[1]))}</dd>
      <dt>Equivalent within ${a("0.30")}</dt><dd>${t.equivalent?"yes":"no"}</dd>
    </dl>`}p.querySelectorAll("input[name=size]").forEach(t=>t.addEventListener("change",()=>{i=t.value,c()})),f.addEventListener("change",()=>{r=f.value,_(),A(k,{size:i,compare:r})});const u=t=>z.forEach((m,h)=>m.classList.toggle("on",h<=t)),$=new G(z.length,1600,u,t=>{S.textContent=t}),v=p.querySelector("#play"),C=p.querySelector("#pause"),E=p.querySelector("#reset"),D=()=>{const t=L.matches;v.hidden=t,C.hidden=t,E.hidden=t,t?(u(z.length-1),S.textContent="all steps shown"):u(-1)};D(),L.addEventListener("change",D),v.addEventListener("click",()=>{S.textContent==="done"&&$.reset(),$.play()}),C.addEventListener("click",()=>$.pause()),E.addEventListener("click",()=>{$.reset(),u(-1)}),p.querySelector("#export").addEventListener("click",()=>{B(`study-047-${i}-vs-${r}.json`,{kind:"size comparison, XSUM zero-shot relevance",selected:i,compare:r,selected_values:b(i),compare_values:b(r),pair:x(i,r),D:e.D,D_ci95:e.D_ci95,size_gap:e.size_gap},e,["C1","C3","C4","C10","C11"])}),c()}async function N(){w.hidden=!1,w.setAttribute("aria-busy","true"),w.textContent="Loading saved results",q.hidden=!0;try{const e=await I();if(!H(e))throw new Error("unexpected data shape");W(e),p.hidden=!1,p.setAttribute("data-ready",""),w.setAttribute("aria-busy","false"),w.textContent="Saved results loaded"}catch{w.setAttribute("aria-busy","false"),w.textContent="",q.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{N()});N();
