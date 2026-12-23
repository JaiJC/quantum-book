// Workshop pages: book/workshop/NNN.txt -> site/w/NNN.html
// A small text format (see README). Every "@answer" must carry an "@verify" formula; the build recomputes it and stops on a mismatch.
import fs from "node:fs";
import katex from "katex";

const esc = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const attr = s => esc(s).replace(/"/g, "&quot;");
const K = (t, d) => katex.renderToString(t, { displayMode: d, output: "htmlAndMathml", throwOnError: true, strict: "error" });

// Constants usable in @verify formulas (CODATA 2022; SI unless the name says otherwise)
const C = { h: 6.62607015e-34, hbar: 1.054571817e-34, e: 1.602176634e-19, me: 9.1093837139e-31, mp: 1.67262192595e-27, c: 299792458, kB: 1.380649e-23, a0: 5.29177210544e-11,
  Ry: 13.605693, hc: 1239.84198 /* eV nm */, hbarc: 197.3269804 /* MeV fm */, box: 0.376030 /* h^2/8m_e in eV nm^2 */, kap: 5.12317 /* sqrt(2 m_e x 1 eV)/hbar in 1/nm */ };
const evaluate = f => new Function(...Object.keys(C), "M", `with(M){return (${f})}`)(...Object.values(C), Math);

function inline(s) {
  return s.split(/(\$[^$]+\$[.,;:?)]*)/).map(p => p[0] === "$" && p.length > 2 ? (e => p.length > e + 1 ? `<span class="nb">${K(p.slice(1, e), false)}${p.slice(e + 1)}</span>` : K(p.slice(1, e), false))(p.lastIndexOf("$"))
    : esc(p).replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>").replace(/\*([^*]+)\*/g, "<em>$1</em>")
      .replace(/Chapter (\d+)/g, (m, n) => `<a class="xr" href="../c/${n.padStart(3, "0")}.html">${m}</a>`)).join("");
}
function blocks(src) {
  let out = "";
  for (const b of src.trim().split(/\n\s*\n/)) {
    const t = b.trim(); if (!t) continue;
    if (t.startsWith("$$")) out += `<div class="eq">${K(t.replace(/^\$\$|\$\$$/g, ""), true)}</div>`;
    else if (t.startsWith("> ")) out += `<div class="plain"><span class="mark">In plain words</span><p>${inline(t.replace(/^> ?/gm, "").replace(/\n/g, " "))}</p></div>`;
    else if (t.startsWith("? ")) { const [q, a] = t.slice(2).replace(/\n/g, " ").split(" || "); if (!a) throw new Error("no answer: " + t); out += `<details class="ask"><summary>${inline(q)}</summary><p>${inline(a)}</p></details>`; }
    else if (t.startsWith("- ")) out += `<ul>${t.split(/\n(?=- )/).map(l => `<li>${inline(l.slice(2).replace(/\n/g, " "))}</li>`).join("")}</ul>`;
    else if (t.startsWith("@viz ")) out += `<figure class="viz" data-viz="${t.slice(5).split(/\s/)[0]}"><canvas></canvas><div class="ctl"></div><div class="rd" aria-live="off"></div><figcaption>${inline(t.slice(5).replace(/^\S+\s*/, "").replace(/\n/g, " "))}</figcaption></figure>`;
    else out += `<p>${inline(t.replace(/\n/g, " "))}</p>`;
  }
  return out;
}

const LV = { warm: "Warm-up", core: "Core", stretch: "Stretch" };
export function workshop(file, n) {
  const src = fs.readFileSync(file, "utf8").replace(/\r/g, ""), fail = m => { throw new Error(`${file}: ${m}`); };
  const title = /^# (.+)$/m.exec(src)[1];
  const parts = src.slice(src.indexOf("\n")).split(/^(?=## |### |@problem |@sources )/m);
  let html = "", step = 0, np = 0, checked = 0;
  html += `<div class="lede">${blocks(parts.shift())}</div>`;
  for (const p of parts) {
    const nl = p.indexOf("\n"), head = p.slice(0, nl), body = p.slice(nl + 1);
    if (head.startsWith("## ")) { step = 0; html += `<h2>${inline(head.slice(3))}</h2>${blocks(body)}`; continue; }
    if (head.startsWith("### ")) { html += `<section class="step"><h3><span class="sn">${++step}</span>${inline(head.slice(4))}</h3>${blocks(body)}</section>`; continue; }
    if (head.startsWith("@sources ")) { html += `<p class="sources">Sources for the history and measured values: ${inline((head.slice(9) + " " + body).trim().replace(/\n/g, " "))}</p>`; continue; }
    const m = /^@problem (\w+) (.+)$/.exec(head); if (!m || !LV[m[1]]) fail("bad problem head: " + head);
    const f = {}; let key = "q"; f.q = "";
    for (const l of body.split("\n")) { const k = /^@(answer|verify|alt|hint|solution|plain)\b ?(.*)$/.exec(l); if (k) { key = k[1]; f[key] = (f[key] ? f[key] + "\n" : "") + k[2] + "\n"; } else f[key] += l + "\n"; }
    for (const k of ["q", "answer", "verify", "hint", "solution", "plain"]) if (!f[k] || !f[k].trim()) fail(`problem "${m[2]}" has no ${k}`);
    np++;
    const [label, val, tol, unit = ""] = f.answer.trim().split("|").map(s => s.trim()), got = evaluate(f.verify.trim());
    if (!(Math.abs(got - +val) <= +tol / 2)) fail(`problem "${m[2]}": key ${val}, formula gives ${got}`);
    checked++;
    const alts = (f.alt || "").trim().split("\n").filter(Boolean).map(a => a.trim());
    for (const a of alts) { const v = +a.split("~")[0]; if (!isFinite(v)) fail("bad alt " + a); if (Math.abs(v - +val) <= +tol) fail("alt equals the answer: " + a); }
    html += `<section class="prob" data-p="${np}"><div class="ph"><span class="pn">${np}</span><span class="lv ${m[1]}">${LV[m[1]]}</span><h3>${inline(m[2])}</h3></div>${blocks(f.q)}
<form class="calc" data-answer="${val}" data-tol="${tol}" data-alt="${attr(alts.join("@@"))}"><span>${inline(label)}</span><input inputmode="text" autocomplete="off" aria-label="Your answer"><span>${inline(unit)}</span><button type="submit">check</button></form><div class="fb" aria-live="polite"></div>
<details class="hintd"><summary>Give me a hint</summary>${blocks(f.hint)}</details>
<details class="sol"><summary>Show the full solution</summary>${blocks(f.solution)}<div class="plain"><span class="mark">What it means</span><p>${inline(f.plain.trim().replace(/\n/g, " "))}</p></div></details></section>`;
  }
  return { title, html, problems: np, checked };
}
