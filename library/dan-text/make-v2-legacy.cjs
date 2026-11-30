#!/usr/bin/env node
// Dan Mejia text system -> HyperFrames overlay project.
//   node make.cjs <edit_dir> <project_dir> [--keep-plan]
// Reads  <edit_dir>/captions.json (+ plan.json captions emph, optional)
// Writes <project_dir>/tierplan.json (auto unless --keep-plan and it exists)
//        <project_dir>/index.html  (transparent 1080x1920, duration = clip)
// Spec: library/TEXT_BLUEPRINT.md
const fs = require("fs"), path = require("path");
const [editDir, proj] = process.argv.slice(2);
const keep = process.argv.includes("--keep-plan");
if (!editDir || !proj) { console.error("usage: make.cjs <edit_dir> <project_dir> [--keep-plan]"); process.exit(1); }
fs.mkdirSync(proj, { recursive: true });

const STOP = new Set("a an the and or but so to of in on at for with from by is are was were be been being i you he she it we they me my your our their this that these those not no do does did have has had will would can could should just like really very uh um um, oh ok okay yeah what when where which who how there here then than as if about into out up down all some any more most because also get got one thing things going gonna wanna want know think it's that's don't there's we're you're they're i'm let's right well even still".split(" "));
const clean = (t) => t.replace(/^[^\w']+|[^\w'?!.,]+$/g, "");
const bare = (t) => t.toLowerCase().replace(/[^\w']/g, "");
const isContent = (t) => { const b = bare(t); return b.length >= 4 && !STOP.has(b); };

const caps = JSON.parse(fs.readFileSync(path.join(editDir, "captions.json"), "utf8"));
const words = caps.filter((w) => (w.type || "word") === "word" && w.text.trim())
  .map((w) => ({ text: clean(w.text.trim()), start: +w.start, end: +w.end }))
  .filter((w) => w.text && !/^(uh|um|uhm|erm)[,.]?$/i.test(w.text));
let emph = new Set();
try {
  const plan = JSON.parse(fs.readFileSync(path.join(editDir, "plan.json"), "utf8"));
  for (const c of plan.captions?.chunks || []) for (const w of c.words || []) if (w.emph) emph.add(bare(w.text));
} catch {}
let dur = words.length ? words[words.length - 1].end + 0.6 : 5;
try {
  const p = JSON.parse(fs.readFileSync(path.join(editDir, "plan.json"), "utf8"));
  if (p.durationInFrames && p.fps) dur = p.durationInFrames / p.fps;
} catch {}
words.forEach((w, i) => (w.i = i));

// ---------- auto tier plan ----------
const WEAK_END = new Set(["give","get","make","take","say","tell","go","come","see","look","put","keep","feel","try","need","every","much","many","maybe","actually","basically","little","enough","something","gonna","just","life","the","a","an","to","of","and","but","so","is","are","was","that","my","your","i","you","it","in","on","for","with","like","be","not","can","will","really","very","this","we","they","going","want","wanna","gotta"]);
function autoPlan() {
  // v2 density: B every 5-7 s, C every 12-15 s, D every 10-12 s (half behind), never two blocks co-visible
  const clauses = [], sents = []; let cur = [], cs = [];
  words.forEach((w, i) => {
    cur.push(w); cs.push(w); const nx = words[i + 1];
    if (/[.?!,;:]$/.test(w.text) || !nx || nx.start - w.end > 0.35) { clauses.push(cur); cur = []; }
    if (/[.?!]$/.test(w.text) || !nx || nx.start - w.end > 0.6) { sents.push(cs); cs = []; }
  });
  const sentOf = (w) => sents.find((s) => s.includes(w));
  const spans = [], used = new Set();
  const key = (w) => bare(w.text).replace(/s$/, "");
  const isEmph = (w) => emph.has(bare(w.text));
  const weak = (w) => WEAK_END.has(bare(w.text)) || STOP.has(bare(w.text));
  const winOf = (tier, a, e) => [Math.max(0, a - 0.05), Math.min(dur, tier === "D" ? Math.max(e + 0.7, a + 1.1) : tier === "C" ? e + 0.9 : Math.max(e + 0.6, a + 1.4))];
  const wins = () => spans.map((s) => winOf(s.tier, words[s.from].start, words[s.to].end));
  const fits = (tier, from, to) => {
    if (to >= words.length || words[to].end > dur - 0.6) return false;
    for (let i = from; i <= to; i++) if (used.has(i)) return false;
    const [a, b] = winOf(tier, words[from].start, words[to].end);
    return !wins().some(([x, y]) => a < y + 0.15 && b > x - 0.15);
  };
  const freq = {};
  for (const w of words) if (isContent(w.text)) freq[key(w)] = (freq[key(w)] || 0) + 1 + (isEmph(w) ? 1.5 : 0);
  function shape(c) {
    if (c.length > 7) return null;
    let p = c.slice();
    while (p.length > 2 && weak(p[p.length - 1]) && !/[.?!]$/.test(p[p.length - 1].text)) p = p.slice(0, -1);
    if (p.length < 3 || !p.some((w) => isContent(w.text)) || weak(p[p.length - 1])) return null;
    return p;
  }
  // 2-4 (or up to 5 for the hook) word phrase ending on a strong content word
  function nounPhrase(sent, minLen, maxLen, from0) {
    const out = [];
    for (let e = 0; e < sent.length; e++) {
      if (!isContent(sent[e].text) || weak(sent[e])) continue;
      for (let n = maxLen; n >= minLen; n--) {
        const s0 = e - n + 1; if (s0 < 0) continue;
        if (from0 && s0 !== 0) continue;
        const p = sent.slice(s0, e + 1);
        if (p.length >= minLen && !/[,;:]$/.test(p.slice(0, -1).map((w) => w.text).join(" "))) out.push(p);
      }
    }
    return out;
  }
  const mkB = (p, upper) => {
    const content = p.filter((w) => isContent(w.text));
    const yel = content.find(isEmph) || content.find((w) => /^[A-Z]/.test(w.text) && w !== p[0]) || content.slice().sort((a, b) => bare(b.text).length - bare(a.text).length)[0];
    spans.push({ tier: "B", from: p[0].i, to: p[p.length - 1].i, yellow: yel ? [yel.i] : [], upper: !!upper });
    for (const w of p) used.add(w.i);
  };
  // ---- hook: B starting inside the first 3 s, from the opening sentence
  {
    const s0 = sents[0] || [];
    const q = s0.length && /\?$/.test(s0[s0.length - 1].text);
    let p = null;
    if (q && s0.length <= 7 && s0[0].start < 3) p = s0;
    if (!p) { const c = clauses.find((c) => c[0].start < 3 && shape(c)); if (c && c.length >= 3 && c.length <= 5) p = shape(c); }
    if (!p) p = nounPhrase(s0.filter((w) => w.start < 3.5), 3, 5).sort((a, b) => (b.some(isEmph) - a.some(isEmph)) || a[0].start - b[0].start)[0];
    if (!p) p = nounPhrase(s0, 2, 5).filter((x) => x[0].start < 3)[0];
    if (!p && words.length) { // last resort: first 3-5 words, trimmed back to a strong word
      let x = words.slice(0, 5); while (x.length > 1 && weak(x[x.length - 1])) x = x.slice(0, -1); p = x;
    }
    if (p && p.length) mkB(p, q && /\?$/.test(p[p.length - 1].text));
  }
  // ---- scheduler
  const iv = { B: 6, C: 13.5, D: 11 };
  const due = { B: (spans[0] ? words[spans[0].from].start : 0) + 6, C: 5, D: 3.5 };
  let dCount = 0;
  const pickB = (lo, hi) => {
    let c = clauses.filter((c) => c[0].start >= lo && c[0].start <= hi).map(shape).filter((p) => p && fits("B", p[0].i, p[p.length - 1].i));
    if (!c.length) c = sents.flatMap((s) => nounPhrase(s, 2, 4)).filter((p) => p[0].start >= lo && p[0].start <= hi && fits("B", p[0].i, p[p.length - 1].i));
    c.sort((x, y) => (y.some(isEmph) - x.some(isEmph)) || (y.length - x.length) * 0.1 || x[0].start - y[0].start);
    return c[0];
  };
  const pickC = (lo, hi) => {
    const shownB = (t) => { const b = spans.filter((s) => s.tier === "B" && words[s.to].end <= t).pop(); return b ? new Set(words.slice(b.from, b.to + 1).map(key)) : new Set(); };
    const c = words.filter((w) => w.start >= lo && w.start <= hi && isContent(w.text) && !weak(w) && !shownB(w.start).has(key(w)) && !spans.some((s) => s.tier === "C" && key(words[s.to]) === key(w)))
      .map((w) => { let f = w.i; while (f > 0 && w.i - f < 3 && !used.has(f - 1) && words[f - 1].end > w.start - 1.2 && !/[.?!,]$/.test(words[f - 1].text)) f--; return { w, f }; })
      .filter(({ w, f }) => fits("C", f, w.i));
    c.sort((a, b) => (freq[key(b.w)] || 0) - (freq[key(a.w)] || 0) || bare(b.w.text).length - bare(a.w.text).length);
    return c[0];
  };
  const pickD = (lo, hi) => {
    const shown = new Set(spans.flatMap((s) => words.slice(s.from, s.to + 1).map(key)));
    const score = (w) => (isEmph(w) ? 100 : 0) + (freq[key(w)] || 0) * 5 + (/[.?!,]$/.test(w.text) ? 3 : 0) + (/(ing|ly)$/.test(bare(w.text)) ? -4 : 0) + bare(w.text).length * 0.3;
    const c = words.filter((w) => w.start >= Math.max(1, lo) && w.start <= hi && isContent(w.text) && !weak(w) && !shown.has(key(w)) && fits("D", w.i, w.i));
    c.sort((a, b) => score(b) - score(a));
    return c[0];
  };
  for (let guard = 0; guard < 400; guard++) {
    const tier = ["B", "D", "C"].sort((a, b) => due[a] - due[b])[0];
    const t = due[tier];
    if (t > dur - 1.2) break;
    const lo = t - 1, hi = t + 2.5;
    if (tier === "B") { const p = pickB(lo, hi); if (p) { mkB(p, /\?$/.test(p[p.length - 1].text)); due.B = p[0].start + iv.B; } else due.B += 1.5; }
    else if (tier === "C") { const c = pickC(lo, hi); if (c) { spans.push({ tier: "C", from: c.f, to: c.w.i, accent: c.w.i }); for (let i = c.f; i <= c.w.i; i++) used.add(i); due.C = c.w.start + iv.C; } else due.C += 1.5; }
    else { const w = pickD(lo, hi); if (w) { spans.push({ tier: "D", from: w.i, to: w.i, behind: !process.env.DAN_D_FRONT && dCount % 2 === 0 }); used.add(w.i); dCount++; due.D = w.start + iv.D; } else due.D += 1.5; }
  }
  spans.sort((a, b) => a.from - b.from);
  return { duration: +dur.toFixed(3), spans };
}

const planPath = path.join(proj, "tierplan.json");
const plan = keep && fs.existsSync(planPath) ? JSON.parse(fs.readFileSync(planPath, "utf8")) : autoPlan();
plan.duration = plan.duration || dur;
plan.words = words.map((w) => ({ text: w.text, start: w.start, end: w.end }));
fs.writeFileSync(planPath, JSON.stringify(plan, null, 1));

// ---------- A rail chunks for unclaimed words ----------
const claimed = new Set(); for (const s of plan.spans.filter((s) => s.tier !== "D")) for (let i = s.from; i <= s.to; i++) claimed.add(i);
const spanWin = plan.spans.filter((s) => s.tier !== "D").map((s) => win(s)); // D slams coexist with the rail (DZBzfjLRdhD 11.5 s)
function win(s) {
  const a = Math.max(0, words[s.from].start - 0.05), e = words[s.to].end;
  const hold = s.tier === "D" ? Math.max(e + 0.7, a + 1.1) : s.tier === "C" ? e + 0.9 : Math.max(e + 0.6, a + 1.4);
  return [a, Math.min(hold, plan.duration)];
}
const chunks = []; let cur = [];
words.forEach((w, i) => {
  if (claimed.has(i)) { if (cur.length) chunks.push(cur), (cur = []); return; }
  cur.push(w);
  const len = cur.map((x) => x.text).join(" ").length, nx = words[i + 1];
  if (cur.length >= 9 || len > 44 || /[.?!]$/.test(w.text) || (nx && nx.start - w.end > 0.5)) { chunks.push(cur); cur = []; }
});
if (cur.length) chunks.push(cur);
const rail = chunks.map((c, k) => {
  const nextStart = chunks[k + 1] ? chunks[k + 1][0].start : Infinity;
  let end = Math.min(c[c.length - 1].end + 0.35, nextStart, plan.duration);
  let start = c[0].start;
  // never under a B/C block
  for (const [a, b] of spanWin) { if (start >= a && start < b) start = b; if (a > start && a < end) end = a; }
  return { text: c.map((w) => w.text).join(" "), start, end };
}).filter((r) => r.end - r.start > 0.3);

// ---------- HTML ----------
const esc = (t) => t.replace(/&/g, "&amp;").replace(/</g, "&lt;");
function build(layer) {
let html = "", js = "";
if (layer === "front") rail.forEach((r, k) => {
  html += `<div class="clip railc" id="a${k}" data-start="${r.start.toFixed(3)}" data-duration="${(r.end - r.start).toFixed(3)}" data-track-index="1"><div class="A">${esc(r.text.toLowerCase().replace(/^i /, "I ").replace(/ i /g, " I ").replace(/ i'/g, " I'"))}</div></div>\n`;
});
plan.spans.forEach((s, k) => {
  if ((layer === "back") !== !!s.behind) return;
  const [a, b] = win(s);
  const ws = words.slice(s.from, s.to + 1);
  const id = `s${k}`;
  let inner = "";
  if (s.tier === "B") {
    inner = `<div class="B">` + ws.map((w, j) => `<span class="w${(s.yellow || []).includes(s.from + j) ? " y" : ""}" id="${id}w${j}">${esc(s.upper ? w.text.toUpperCase() : w.text.toLowerCase())}</span>`).join(" ") + `</div>`;
  } else if (s.tier === "C") {
    const lead = ws.slice(0, -1), acc = ws[ws.length - 1];
    inner = `<div class="Cwrap">${lead.length ? `<div class="Clead">` + lead.map((w, j) => `<span class="w" id="${id}w${j}">${esc(w.text.toLowerCase().replace(/[.,?!]$/, ""))}</span>`).join(" ") + `</div>` : ""}<div class="C"><span class="w" id="${id}w${lead.length}">${esc(acc.text.replace(/[.,?!]$/, "").replace(/^./, (c) => c.toUpperCase()))}</span></div></div>`;
  } else {
    inner = `<div class="D${s.red ? " red" : ""}"><span class="w" id="${id}w0">${esc(ws[0].text.replace(/[.,?!]$/, "").toUpperCase())}</span></div>`;
  }
  html += `<div class="clip blk ${s.tier}blk${s.behind ? " behind" : ""}" id="${id}" data-start="${a.toFixed(3)}" data-duration="${(b - a).toFixed(3)}" data-track-index="${s.tier === "D" ? 3 : 2}">${inner}</div>\n`;
  ws.forEach((w, j) => {
    const t = Math.max(a, w.start - 0.04);
    js += `tl.fromTo("#${id}w${j}",{opacity:0,filter:"blur(14px)",scale:${s.tier === "A" ? 1 : 1.14}},{opacity:1,filter:"blur(0px)",scale:1,duration:0.2,ease:"power2.out"},${t.toFixed(3)});\n`;
  });
  js += `tl.to("#${id} .w",{opacity:0,filter:"blur(12px)",duration:0.18,ease:"power2.in"},${Math.max(a + 0.3, b - 0.2).toFixed(3)});\n`;
});

const tpl = fs.readFileSync(path.join(__dirname, "template.html"), "utf8");
const out = tpl.replace("{{DUR}}", plan.duration.toFixed(3)).replace("{{CLIPS}}", html).replace("{{TWEENS}}", js);
const dir = path.join(proj, layer);
fs.mkdirSync(path.join(dir, "fonts"), { recursive: true });
fs.writeFileSync(path.join(dir, "index.html"), out);
for (const f of fs.readdirSync(path.join(__dirname, "fonts"))) fs.copyFileSync(path.join(__dirname, "fonts", f), path.join(dir, "fonts", f));
}
build("front"); build("back");
// behind windows for the compositor
fs.writeFileSync(path.join(proj, "behind.txt"), plan.spans.filter((s) => s.behind).map((s) => win(s).map((x) => x.toFixed(3)).join(" ")).join("\n"));
console.log(`[dan-text] ${plan.spans.length} spans (${plan.spans.map((s) => s.tier).join("")}), ${rail.length} rail chunks, ${plan.duration.toFixed(2)} s`);
