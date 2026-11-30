#!/usr/bin/env node
// Dan Mejia text system v3 -> HyperFrames overlay projects (front/ and back/).
//   node make.cjs <edit_dir> <project_dir> [--keep-plan] [--mode monk|civilian] [--front-only]
// Mode: --mode, else saffron outfit score of <edit_dir>/base-nocap.mp4 (outfit.py, >= 0.08 = monk).
// MONK: Public Sans Italic rail + opening hook (YU-Helvetica caps) + 1-2 big caps words (behind the head).
// CIVILIAN: no rail; word-by-word YU-Helvetica phrases, one yellow keyword each, BodoniH yellow lockups.
// Spec and measurements: library/TEXT_BLUEPRINT.md
const fs = require("fs"), path = require("path"), cp = require("child_process"), os = require("os");
const args = process.argv.slice(2);
const [editDir, proj] = args.filter((a) => !a.startsWith("--") && !["monk", "civilian"].includes(a));
const keep = args.includes("--keep-plan");
const frontOnly = args.includes("--front-only") || !!process.env.DAN_D_FRONT;
const mi = args.indexOf("--mode");
let mode = mi >= 0 ? args[mi + 1] : process.env.DAN_MODE || "";
if (!editDir || !proj) { console.error("usage: make.cjs <edit_dir> <project_dir> [--keep-plan] [--mode monk|civilian] [--front-only]"); process.exit(1); }
fs.mkdirSync(proj, { recursive: true });

const STOP = new Set("a an the and or but so to of in on at for with from by is are was were be been being i you he she it we they me my your our their this that these those not no do does did have has had will would can could should just like really very uh um oh ok okay yeah what when where which who how there here then than as if about into out up down all some any more most because also get got one thing things going gonna wanna want know think it's that's don't there's we're you're they're i'm let's right well even still".split(" "));
const WEAK = new Set([...STOP, "give", "make", "take", "say", "tell", "go", "come", "see", "look", "put", "keep", "feel", "try", "need", "every", "much", "many", "maybe", "actually", "basically", "little", "enough", "something"]);
const clean = (t) => t.replace(/^[^\w']+|[^\w'?!.,]+$/g, "");
const bare = (t) => t.toLowerCase().replace(/[^\w']/g, "");
const isContent = (t) => { const b = bare(t); return b.length >= 4 && !WEAK.has(b); };
const esc = (t) => t.replace(/&/g, "&amp;").replace(/</g, "&lt;");
const hash = (s) => { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return h >>> 0; };

const caps = JSON.parse(fs.readFileSync(path.join(editDir, "captions.json"), "utf8"));
const words = caps.filter((w) => (w.type || "word") === "word" && w.text.trim())
  .map((w) => ({ text: clean(w.text.trim()), start: +w.start, end: +w.end }))
  .filter((w) => w.text && !/^(uh|um|uhm|erm)[,.]?$/i.test(w.text));
words.forEach((w, i) => (w.i = i));
let emph = new Set(), dur = words.length ? words[words.length - 1].end + 0.6 : 5;
try {
  const p = JSON.parse(fs.readFileSync(path.join(editDir, "plan.json"), "utf8"));
  for (const c of p.captions?.chunks || []) for (const w of c.words || []) if (w.emph) emph.add(bare(w.text));
  if (p.durationInFrames && p.fps) dur = p.durationInFrames / p.fps;
} catch {}
const isEmph = (w) => emph.has(bare(w.text));
const key = (w) => bare(w.text).replace(/s$/, "");
const freq = {}; for (const w of words) if (isContent(w.text)) freq[key(w)] = (freq[key(w)] || 0) + 1 + (isEmph(w) ? 1.5 : 0);

// ---------- mode ----------
let score = null;
if (!mode) {
  const vid = ["base-nocap.mp4", "render.mp4", "cut.mp4"].map((f) => path.join(editDir, f)).find((f) => fs.existsSync(f));
  const venv = path.join(os.homedir(), ".ai-video-editor/venv/bin/python3");
  try { score = parseFloat(cp.execFileSync(fs.existsSync(venv) ? venv : "python3", ["-W", "ignore", path.join(__dirname, "outfit.py"), vid]).toString()); } catch { score = 0; }
  mode = score >= 0.08 ? "monk" : "civilian";
}

// ---------- sentences / clauses ----------
const sents = []; { let c = []; words.forEach((w, i) => { c.push(w); const nx = words[i + 1]; if (/[.?!]$/.test(w.text) || !nx || nx.start - w.end > 0.6) { sents.push(c); c = []; } }); }
const keyword = (ws) => { const c = ws.filter((w) => isContent(w.text)); return c.find(isEmph) || c.slice().sort((a, b) => (freq[key(b)] || 0) - (freq[key(a)] || 0) || bare(b.text).length - bare(a.text).length)[0]; };
const strip = (t) => t.replace(/[.,!;:]+$/, "");

// ---------- plan ----------
function planMonk() {
  const spans = [];
  // hook: first sentence (caps, question or short statement), <= 9 words, else its first 3-6 word clause
  const s0 = sents[0] || [];
  let h = s0.length <= 9 ? s0 : s0.slice(0, Math.min(6, (s0.findIndex((w) => /[,;:]$/.test(w.text)) + 1) || 6));
  while (h.length > 3 && WEAK.has(bare(h[h.length - 1].text)) && !/\?$/.test(h[h.length - 1].text)) h = h.slice(0, -1);
  if (h.length) spans.push({ tier: "hook", from: h[0].i, to: h[h.length - 1].i, yellow: [] });
  // 1-2 big caps words, >= 6 s apart, after the hook, behind the head
  const hookEnd = h.length ? h[h.length - 1].end + 0.6 : 0;
  const sc = (w) => (isEmph(w) ? 100 : 0) + (freq[key(w)] || 0) * 5 + (/[.?!,]$/.test(w.text) ? 3 : 0) + (/(ing|ly)$/.test(bare(w.text)) ? -4 : 0) + bare(w.text).length * 0.3;
  const cands = words.filter((w) => w.start > Math.max(3.5, hookEnd + 1) && w.end < dur - 1.2 && isContent(w.text) && bare(w.text).length <= 10 && !h.includes(w)).sort((a, b) => sc(b) - sc(a));
  const maxBig = dur > 25 ? 2 : 1;
  for (const w of cands) {
    if (spans.filter((s) => s.tier === "big").length >= maxBig) break;
    if (spans.some((s) => s.tier === "big" && (Math.abs(words[s.from].start - w.start) < 6 || key(words[s.from]) === key(w)))) continue;
    spans.push({ tier: "big", from: w.i, to: w.i, behind: !frontOnly });
  }
  return spans;
}
function planCivilian() {
  // phrases: break at . ? ! , or gap > 0.3 s or 5 words; then lines of 1-3 words
  const spans = []; let c = [];
  words.forEach((w, i) => {
    c.push(w); const nx = words[i + 1];
    const brk = !nx || /[.?!]$/.test(w.text) || (/[,;:]$/.test(w.text) && c.length >= 2) || nx.start - w.end > 0.3 || c.length >= 5;
    if (brk) { spans.push({ tier: "phrase", from: c[0].i, to: c[c.length - 1].i }); c = []; }
  });
  // merge 1-word phrases into the previous one when it is short
  for (let k = spans.length - 1; k > 0; k--) if (spans[k].to === spans[k].from && spans[k - 1].to - spans[k - 1].from < 3 && words[spans[k].from].start - words[spans[k - 1].to].end < 0.3) { spans[k - 1].to = spans[k].to; spans.splice(k, 1); }
  // keyword + BodoniH lockup about every 6-8 s (on a strong content word)
  let nextBod = 1.2;
  spans.forEach((s, k) => {
    const ws = words.slice(s.from, s.to + 1), kw = keyword(ws);
    s.yellow = kw ? [kw.i] : [];
    s.motion = ["blur", "mask", "scale", "letters"][(hash(ws.map((w) => w.text).join(" ")) + k) % 4];
    if (kw && words[s.from].start >= nextBod && bare(kw.text).length >= 5 && !WEAK.has(bare(kw.text))) { s.bodoni = kw.i; nextBod = words[s.from].start + 6.5; }
  });
  return spans;
}
const planPath = path.join(proj, "tierplan.json");
let plan;
if (keep && fs.existsSync(planPath)) { plan = JSON.parse(fs.readFileSync(planPath, "utf8")); mode = plan.mode || mode; }
else plan = { mode, outfit_score: score, duration: +dur.toFixed(3), spans: mode === "monk" ? planMonk() : planCivilian() };
plan.words = words.map((w) => ({ text: w.text, start: w.start, end: w.end }));
fs.writeFileSync(planPath, JSON.stringify(plan, null, 1));

// ---------- HTML ----------
const T = (x) => Math.max(0, x).toFixed(3);
function build(layer) {
  let html = "", js = "";
  const clip = (id, a, b, track, inner, cls = "") => { if (b - a > 0.05) html += `<div class="clip ${cls}" id="${id}" data-start="${T(a)}" data-duration="${(b - a).toFixed(3)}" data-track-index="${track}">${inner}</div>\n`; };
  const blurIn = (sel, t, d = 0.2, from = 14, sc = 1.12) => (js += `tl.fromTo("${sel}",{opacity:0,filter:"blur(${from}px)",scale:${sc}},{opacity:1,filter:"blur(0px)",scale:1,duration:${d},ease:"power2.out"},${T(t)});\n`);
  const blurOut = (sel, t, d = 0.16) => (js += `tl.to("${sel}",{opacity:0,filter:"blur(10px)",duration:${d},ease:"power2.in"},${T(t)});\n`);

  if (plan.mode === "monk") {
    const hook = plan.spans.find((s) => s.tier === "hook");
    const hookWin = hook ? [Math.max(0, words[hook.from].start - 0.05), Math.min(dur, Math.max(words[hook.to].end + 0.7, words[hook.from].start + 2.2))] : null;
    if (layer === "front") {
      // rail: every word, chunks <= 2 lines (~52 chars, 10 words), hard cuts like Dan's
      const chunks = []; let c = [];
      words.forEach((w, i) => {
        c.push(w); const nx = words[i + 1], len = c.map((x) => x.text).join(" ").length;
        if (!nx || len > 46 || c.length >= 10 || /[.?!]$/.test(w.text) || nx.start - w.end > 0.5) { chunks.push(c); c = []; }
      });
      chunks.forEach((ch, k) => {
        const a = ch[0].start, nx = chunks[k + 1];
        const b = Math.min(nx ? nx[0].start : dur, ch[ch.length - 1].end + 0.6, dur);
        // Dan's rail is all lower case except "I" / "I'm" / "I've" (na3UVU-ZgKM, DZBzfjLRdhD)
        const txt = ch.map((w) => w.text).join(" ").toLowerCase().replace(/\bi\b/g, "I").replace(/\bi'/g, "I'");
        clip(`r${k}`, a, b, 1, `<div class="rail">${esc(txt)}</div>`);
      });
      if (hook) {
        const ws = words.slice(hook.from, hook.to + 1);
        clip("hook", hookWin[0], hookWin[1], 2, `<div class="hook">${ws.map((w, j) => `<span class="w" id="hw${j}">${esc(w.text.toUpperCase())}</span>`).join(" ")}</div>`);
        ws.forEach((w, j) => blurIn(`#hw${j}`, Math.max(hookWin[0], w.start - 0.04), 0.22, 12, 1.08));
        blurOut("#hook .w", hookWin[1] - 0.18);
      }
    }
    plan.spans.filter((s) => s.tier === "big").forEach((s, k) => {
      if ((layer === "back") !== !!s.behind) return;
      const w = words[s.from], a = w.start - 0.05, b = Math.min(dur, Math.max(w.end + 0.8, w.start + 1.2));
      // cinematic entrance (v4): letters rise out of a blur one by one with a soft glow, the word drifts
      // forward while it holds, then dissolves upward. Behind the head in the upper band (only the crown crosses it).
      const L = [...strip(w.text).toUpperCase()];
      clip(`b${k}`, a - 0.1, b + 0.25, 3, `<div class="big${s.behind ? "" : " front"}"><span class="bigw" id="bw${k}">${L.map((c, j) => `<span class="ch" id="bw${k}c${j}">${esc(c)}</span>`).join("")}</span></div>`);
      L.forEach((c, j) => (js += `tl.fromTo("#bw${k}c${j}",{opacity:0,y:38,filter:"blur(18px)"},{opacity:1,y:0,filter:"blur(0px)",duration:0.42,ease:"expo.out"},${T(a - 0.1 + j * 0.035)});\n`));
      js += `tl.fromTo("#bw${k}",{scale:1.0,textShadow:"0 0 40px rgba(255,255,255,0.55), 6px 8px 8px rgba(0,0,0,.45)"},{scale:1.05,textShadow:"0 0 14px rgba(255,255,255,0.22), 6px 8px 8px rgba(0,0,0,.45)",duration:${(b - a + 0.1).toFixed(3)},ease:"none"},${T(a - 0.1)});\n`;
      js += `tl.to("#bw${k}",{opacity:0,y:-24,filter:"blur(14px)",duration:0.3,ease:"power2.in"},${T(b - 0.05)});\n`;
    });
  } else if (layer === "front") {
    const ph = plan.spans.filter((s) => s.tier === "phrase");
    ph.forEach((s, k) => {
      const ws = words.slice(s.from, s.to + 1);
      const a = ws[0].start - 0.04, nx = ph[k + 1];
      const b = Math.min(dur, nx ? words[nx.from].start - 0.04 : ws[ws.length - 1].end + 0.6, ws[ws.length - 1].end + 1.2);
      const h = hash(ws.map((w) => w.text).join(" "));
      // lines: BodoniH lockup = small lead line over the big serif word; else 1-3 words per line with varied sizes
      let lines = [];
      if (s.bodoni != null) {
        const bi = ws.findIndex((w) => w.i === s.bodoni);
        const lead = ws.slice(0, bi), tail = ws.slice(bi + 1);
        if (lead.length) lines.push({ ws: lead, cls: "lead", size: 58 });
        lines.push({ ws: [ws[bi]], cls: "bod", size: 128 + (h % 4) * 9 });
        if (tail.length) lines.push({ ws: tail, cls: "lead", size: 58 });
      } else {
        const per = ws.length <= 3 ? ws.length : ws.length === 4 ? 2 : 3;
        for (let i = 0; i < ws.length; i += per) lines.push({ ws: ws.slice(i, i + per), cls: "" });
        const sizes = [80, 88, 96, 104, 112]; // UPZy2sPH9Vo main lines ~99 px
        lines.forEach((ln, j) => {
          const chars = ln.ws.map((w) => w.text).join(" ").length;
          let sz = sizes[(h >> (j * 3)) % sizes.length];
          if (ln.ws.length === 1 && chars <= 9) sz = Math.max(sz, 120 + ((h >> 5) % 3) * 15); // single short word: punch 112-140
          if (j === lines.length - 1 && lines.length > 1) sz = Math.max(sz, 96);
          ln.size = Math.min(sz, Math.floor(1000 / Math.max(1, chars * 0.5))); // keep inside 1080 px
          ln.size = Math.max(72, ln.size);
        });
      }
      let inner = "", ids = [];
      lines.forEach((ln, j) => {
        inner += `<span class="ln ${ln.cls}" style="font-size:${ln.size}px">` + ln.ws.map((w) => {
          const id = `p${k}w${w.i}`; ids.push([id, w]);
          let t = ln.cls === "bod" ? strip(w.text).replace(/^./, (x) => x.toUpperCase()) : w.text;
          const y = (s.yellow || []).includes(w.i) && ln.cls !== "bod" ? " y" : "";
          if (s.motion === "letters") t = [...t].map((c) => `<span class="ch">${esc(c)}</span>`).join("");
          else t = esc(t);
          return s.motion === "mask" ? `<span class="w mask${y}"><span class="in" id="${id}">${t}</span></span>` : `<span class="w${y}" id="${id}">${t}</span>`;
        }).join(" ") + `</span>`;
      });
      clip(`ph${k}`, a, b, 1, `<div class="ph">${inner}</div>`);
      ids.forEach(([id, w]) => {
        const t = Math.max(a, w.start - 0.04), isK = (s.yellow || []).includes(w.i) || s.bodoni === w.i;
        if (s.bodoni === w.i) js += `tl.fromTo("#${id}",{opacity:0,scale:1.35,filter:"blur(12px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:0.32,ease:"back.out(1.6)"},${T(t)});\n`;
        else if (s.motion === "blur") blurIn(`#${id}`, t, 0.2, 14, 1.1);
        else if (s.motion === "mask") js += `tl.fromTo("#${id}",{yPercent:105},{yPercent:0,duration:0.24,ease:"power3.out"},${T(t)});\n`;
        else if (s.motion === "scale") js += `tl.fromTo("#${id}",{opacity:0,scale:${isK ? 1.45 : 1.25}},{opacity:1,scale:1,duration:${isK ? 0.3 : 0.18},ease:"${isK ? "back.out(2)" : "power2.out"}"},${T(t)});\n`;
        else js += `tl.fromTo("#${id} .ch",{opacity:0,y:28,filter:"blur(6px)"},{opacity:1,y:0,filter:"blur(0px)",duration:0.16,ease:"power2.out",stagger:0.022},${T(t)});\n`;
        if (isK && s.motion !== "scale" && s.bodoni !== w.i) js += `tl.fromTo("#${id}",{scale:1},{scale:1.08,duration:0.09,yoyo:true,repeat:1,ease:"sine.inOut"},${T(t + 0.2)});\n`;
      });
      if (!nx || words[nx.from].start - ws[ws.length - 1].end > 0.25) js += `tl.to("#ph${k} .ln",{opacity:0,filter:"blur(8px)",duration:0.14,ease:"power2.in"},${T(b - 0.15)});\n`;
    });
  }
  const tpl = fs.readFileSync(path.join(__dirname, "template.html"), "utf8");
  const out = tpl.replace("{{DUR}}", dur.toFixed(3)).replace("{{CLIPS}}", html).replace("{{TWEENS}}", js);
  const dir = path.join(proj, layer);
  fs.mkdirSync(path.join(dir, "fonts"), { recursive: true });
  fs.writeFileSync(path.join(dir, "index.html"), out);
  for (const f of ["YUHelveticaBold.ttf", "BodoniHBoldItalic.ttf", "PublicSansItalic.otf"]) fs.copyFileSync(path.join(__dirname, "fonts", f), path.join(dir, "fonts", f));
}
build("front"); build("back");
const behind = plan.spans.filter((s) => s.behind).map((s) => { const w = words[s.from]; return [w.start - 0.05, Math.min(dur, Math.max(w.end + 0.8, w.start + 1.2))].map((x) => x.toFixed(3)).join(" "); });
fs.writeFileSync(path.join(proj, "behind.txt"), behind.join("\n"));
console.log(`[dan-text] mode=${plan.mode}${score != null ? ` (saffron ${score})` : ""} spans=${plan.spans.length} behind=${behind.length} dur=${dur.toFixed(2)}s`);
