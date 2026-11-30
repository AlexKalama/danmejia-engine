"""report_page.py <run_dir>: REPORT.md -> report.html (the Artifact page). A small Markdown subset (headings, paragraphs,
lists, tables, bold, italics, code, links) in DepthMe's midnight/gold palette, plus a topic chart from carousels/summary.json."""
import html, json, re, sys
from pathlib import Path

rd = Path(sys.argv[1]); md = (rd / "REPORT.md").read_text()

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)
    return t

def slug(t): return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:48]

out, toc, i, L = [], [], 0, md.splitlines()
while i < len(L):
    l = L[i]
    if l.startswith("# "):
        out.append(f'<header class="hero"><p class="eyebrow">DepthMe · niche research · 20 Nov 2026</p><h1>{inline(l[2:])}</h1></header>'); i += 1; continue
    m = re.match(r"(#{2,4}) (.*)", l)
    if m:
        lvl = len(m.group(1)); s = slug(m.group(2))
        if lvl == 2: toc.append((s, m.group(2)))
        out.append(f'<h{lvl} id="{s}">{inline(m.group(2))}</h{lvl}>'); i += 1; continue
    if l.startswith("|"):
        rows = []
        while i < len(L) and L[i].startswith("|"): rows.append(L[i]); i += 1
        cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows if not re.match(r"^\|[\s\-:|]+\|$", r)]
        h, body = cells[0], cells[1:]
        t = "<div class=\"tw\"><table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in h) + "</tr></thead><tbody>"
        t += "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table></div>"
        out.append(t); continue
    if re.match(r"^(\d+\.|-) ", l):
        ordered = l[0].isdigit(); items = []
        while i < len(L) and (re.match(r"^(\d+\.|-) ", L[i]) or (L[i].startswith("   ") and items)):
            if re.match(r"^(\d+\.|-) ", L[i]): items.append(re.sub(r"^(\d+\.|-) ", "", L[i]))
            else: items[-1] += " " + L[i].strip()
            i += 1
        tag = "ol" if ordered else "ul"
        out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>"); continue
    if l.startswith("```"):
        i += 1; code = []
        while i < len(L) and not L[i].startswith("```"): code.append(L[i]); i += 1
        i += 1; out.append("<pre><code>" + html.escape("\n".join(code)) + "</code></pre>"); continue
    if l.strip():
        para = [l]; i += 1
        while i < len(L) and L[i].strip() and not re.match(r"^(#|\||\d+\. |- |```)", L[i]): para.append(L[i]); i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>"); continue
    i += 1

# topic chart (carousels): median views bars + saves/view label
chart = ""
try:
    S = json.load(open(rd / "carousels" / "summary.json"))["by_topic"]
    T = sorted(S.items(), key=lambda kv: -kv[1]["median_views"]); mx = max(v["median_views"] for _, v in T)
    rows = "".join(
        f'<div class="bar"><span class="bl">{k}</span><span class="bt"><span class="bf" style="width:{v["median_views"] / mx * 100:.1f}%"></span></span>'
        f'<span class="bv">{v["median_views"] / 1e6:.2f}M</span><span class="bs{" hi" if v["save_rate"] >= .08 else ""}">{v["save_rate"] * 100:.1f}%</span></div>'
        for k, v in T)
    chart = ('<figure class="chart"><figcaption>Carousels by topic: median views (bar) and saves per view (right). n = 5-21 per topic, 163 in all.</figcaption>'
             '<div class="bar head"><span class="bl">topic</span><span class="bt"></span><span class="bv">views</span><span class="bs">saves</span></div>' + rows + "</figure>")
except Exception:
    pass
body = "\n".join(out)
body = body.replace('<h3 id="carousels-what-wins">', chart + '<h3 id="carousels-what-wins">', 1) if chart else body

nav = "".join(f'<a href="#{s}">{inline(t)}</a>' for s, t in toc)
page = f"""<title>DepthMe Niche Study</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=JetBrains+Mono:wght@400;600&family=Instrument+Serif:ital@1&display=swap">
<style>
/* Layout: one reading column with a sticky section index on wide screens; DepthMe midnight + moon gold, light theme mirrored. */
:root {{
  --bg:#F6F4EF; --surface:#FFFFFF; --fg:#161A2B; --muted:#5C6178; --rule:#DCD8CE; --accent:#7A5BE8; --gold:#9A6A00; --goldbar:#E2B94B; --code:#EFEBE2;
  --display:"Outfit", system-ui, sans-serif; --body:"Outfit", system-ui, sans-serif; --mono:"JetBrains Mono", ui-monospace, monospace; --serif:"Instrument Serif", Georgia, serif;
}}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#070B16; --surface:#0F1A2F; --fg:#F5F5F7; --muted:#A3A6BD; --rule:#232B45; --accent:#A891FF; --gold:#F2CC66; --goldbar:#F2CC66; --code:#141d36; color-scheme:dark; }} }}
:root[data-theme="dark"] {{ --bg:#070B16; --surface:#0F1A2F; --fg:#F5F5F7; --muted:#A3A6BD; --rule:#232B45; --accent:#A891FF; --gold:#F2CC66; --goldbar:#F2CC66; --code:#141d36; color-scheme:dark; }}
body {{ background:var(--bg); color:var(--fg); font:400 17px/1.6 var(--body); }}
.wrap {{ display:grid; grid-template-columns:minmax(0,1fr); gap:40px; max-width:1120px; margin:0 auto; padding-block:40px 80px; padding-left:max(16px, env(safe-area-inset-left,0px)); padding-right:max(16px, env(safe-area-inset-right,0px)); }}
@media (min-width:980px) {{ .wrap {{ grid-template-columns:220px minmax(0,1fr); }} nav.toc {{ position:sticky; top:calc(env(safe-area-inset-top,0px) + 24px); align-self:start; }} }}
nav.toc {{ display:flex; flex-direction:column; gap:8px; font:400 13px/1.35 var(--mono); }}
nav.toc a {{ color:var(--muted); text-decoration:none; }} nav.toc a:hover, nav.toc a:focus-visible {{ color:var(--accent); }}
main {{ min-width:0; max-width:760px; }}
.hero {{ padding-bottom:24px; border-bottom:1px solid var(--rule); margin-bottom:8px; }}
.eyebrow {{ font:600 12px/1 var(--mono); letter-spacing:.16em; text-transform:uppercase; color:var(--gold); margin:0 0 14px; }}
h1 {{ font:800 clamp(30px,4.4vw,46px)/1.08 var(--display); letter-spacing:-.02em; margin:0; text-wrap:balance; }}
h2 {{ font:600 26px/1.2 var(--display); margin:48px 0 12px; text-wrap:balance; }}
h3 {{ font:600 19px/1.3 var(--display); margin:30px 0 8px; }}
h4 {{ font:600 16px/1.3 var(--display); margin:22px 0 6px; color:var(--muted); }}
p, li {{ max-width:68ch; }} strong {{ font-weight:600; }} em {{ font-family:var(--serif); font-size:1.08em; }}
a {{ color:var(--accent); }}
code {{ font:400 .86em var(--mono); background:var(--code); padding:1px 5px; border-radius:4px; }}
pre {{ background:var(--code); padding:14px; border-radius:8px; overflow-x:auto; }} pre code {{ background:none; padding:0; }}
.tw {{ overflow-x:auto; margin:14px 0 18px; border:1px solid var(--rule); border-radius:8px; background:var(--surface); }}
table {{ border-collapse:collapse; width:100%; font-size:14px; line-height:1.45; font-variant-numeric:tabular-nums; }}
th {{ text-align:left; font:600 11px/1.3 var(--mono); letter-spacing:.06em; text-transform:uppercase; color:var(--muted); background:var(--bg); }}
th, td {{ padding:9px 12px; border-bottom:1px solid var(--rule); vertical-align:top; }} tr:last-child td {{ border-bottom:0; }}
.chart {{ margin:18px 0 26px; padding:16px; background:var(--surface); border:1px solid var(--rule); border-radius:10px; }}
.chart figcaption {{ font:400 13px/1.4 var(--mono); color:var(--muted); margin-bottom:12px; }}
.bar {{ display:grid; grid-template-columns:118px minmax(0,1fr) 54px 50px; gap:10px; align-items:center; font:400 13px/1.9 var(--mono); font-variant-numeric:tabular-nums; }}
.bar.head {{ color:var(--muted); font-size:11px; text-transform:uppercase; letter-spacing:.08em; }}
.bt {{ height:10px; background:var(--rule); border-radius:5px; overflow:hidden; }} .bf {{ display:block; height:100%; background:var(--goldbar); border-radius:5px; }}
.bv, .bs {{ text-align:right; }} .bs.hi {{ color:var(--accent); font-weight:600; }}
@media (max-width:480px) {{ .bar {{ grid-template-columns:92px minmax(0,1fr) 48px 44px; font-size:12px; }} }}
@media (prefers-reduced-motion: reduce) {{ * {{ scroll-behavior:auto; }} }}
</style>
<div class="wrap"><nav class="toc" aria-label="Sections">{nav}</nav><main>
{body}
</main></div>
"""
(rd / "report.html").write_text(page); print("->", rd / "report.html", len(page))
