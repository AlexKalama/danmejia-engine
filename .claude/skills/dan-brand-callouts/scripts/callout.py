"""callout.py: render subtle, living brand callouts (logo tile + name chip) as alpha overlays, one per cue.

  callout.py build <cues.json> <outdir> [--format 9x16|16x9] [--anchor low|high] [--faces faces.json] [--render] [--stills]

For each cue of find_mentions.py: outdir/c<k>/index.html (a HyperFrames composition, transparent), and with --render
outdir/c<k>.mov (ProRes 4444 alpha) + outdir/manifest.json [{t, dur, file, box}] for the assembler to overlay at t.
--stills writes outdir/stills.jpg (every chip at its settled frame on grey) to look at before using them.

Look (references/design.md): black/yellow system. A smoked black pill (#0B0B0B 86 %), 1.5 px yellow hairline, soft shadow;
the brand's real logo as an app-icon tile (glyph white on the brand colour, or the official mark on dark), the name in
YU-Helvetica white, a thin yellow underline drawing under it. Small: 100 px tall on 1080x1920 (about 5 % of the height).
Life: the chip rises in with a soft overshoot and de-blur, the tile springs from 0 and settles perfectly straight, one
light sheen crosses the tile, the letters cascade in, the chip breathes (3 px float) while held, then softens out.
Placement: inside the social safe box (references/safe-zones.md) and centred on ITS centre line, never in the top band
or the right-hand button column. 9x16: low = bottom edge at y 1150 (just above Dan's caption block), high = top at y 300.
With --faces (sb.py faces.json: {frame: [x, y, w, h]}) the anchor that touches his face in fewer frames wins."""
import argparse, json, os, re, shutil, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FONTS = ROOT / "library" / "fonts"
BR = ROOT / "library" / "brands"
HF = [str(Path.home() / ".npm/_npx/702923228c2ce1e6/node_modules/.bin/hyperframes"), "hyperframes"]
# social safe boxes (references/safe-zones.md): x0, x1, y0 (top kept empty), y_low (bottom of graphics)
SAFE = {"9x16": dict(W=1080, H=1920, x0=64, x1=888, y0=288, ylow=1150, yhigh=300, scale=1.0),
        "16x9": dict(W=1920, H=1080, x0=192, x1=1728, y0=108, ylow=860, yhigh=140, scale=.9)}
YEL = "#FFE300"


def slug(n): return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")


def logo_html(name, idx, k, px):
    """the logo tile for one brand; returns (html, tile_width)"""
    e = idx.get(slug(name)) or {}
    f = ROOT / e["file"] if e.get("file") else None
    if not f or not f.exists():
        return "", 0
    r = 18 * px / 80
    if e.get("mono") and f.suffix == ".svg":
        svg = re.sub(r"<title>.*?</title>", "", f.read_text()); svg = svg.replace("<svg ", f'<svg width="{px * .56:.0f}" height="{px * .56:.0f}" ', 1)
        light = (e.get("hex") or "#111111").upper() in ("#FFFFFF", "#FFE300", "#FFD100", "#F7DF1E")
        fill = "#111" if light else "#fff"
        return (f'<div class="tile" id="t{k}" style="width:{px}px;height:{px}px;border-radius:{r:.0f}px;background:{e.get("hex", "#111")};'
                f'box-shadow:0 6px 22px {e.get("hex", "#000")}66">{svg.replace("<path ", f"<path fill={chr(34)}{fill}{chr(34)} ")}<i class="sheen" id="s{k}"></i></div>'), px
    w = int(px * min(max(e.get("ratio", 1.0), 1.0), 2.6))
    ext = f.suffix
    # a white mark (theSVG dark-mode wordmark) sits on a dark tile; any other full-colour mark on a white app-icon tile
    white_mark = ext == ".svg" and re.search(r'fill="(#fff|#ffff|#ffffff|white)"', f.read_text(errors="ignore"), re.I)
    bg = "#141414" if white_mark else "#FFFFFF"
    return (f'<div class="tile" id="t{k}" style="width:{w}px;height:{px}px;border-radius:{r:.0f}px;background:{bg};box-shadow:inset 0 0 0 1px rgba(255,255,255,.12)">'
            f'<img src="logo{k}{ext}" style="max-width:{w * .78:.0f}px;max-height:{px * .62:.0f}px"/><i class="sheen" id="s{k}"></i></div>'), w


def build_one(cue, k, out, fmt, anchor, idx):
    S = SAFE[fmt]; sc = S["scale"]; d = out / f"c{k}"; d.mkdir(parents=True, exist_ok=True)
    (d / "fonts").mkdir(exist_ok=True); shutil.copy(FONTS / "YUHelveticaBold.ttf", d / "fonts/YUHelveticaBold.ttf")
    dur = round(cue["end"] - cue["t"], 3); TH = int(100 * sc); px = int(72 * sc); FS = int(40 * sc)
    tiles, wsum = [], 0
    for j, b in enumerate(cue["brands"]):
        e = idx.get(slug(b)) or {}
        if e.get("file") and (ROOT / e["file"]).exists(): shutil.copy(ROOT / e["file"], d / f"logo{j}{Path(e['file']).suffix}")
        h, w = logo_html(b, idx, j, px); tiles.append(h); wsum += w
    wordmark_only = len(cue["brands"]) == 1 and wsum > px * 1.4          # a wide official wordmark already says the name
    label = "" if wordmark_only else " · ".join(cue["brands"])
    letters = "".join(f'<span class="ch">{c if c != " " else "&nbsp;"}</span>' for c in label)
    cx = (S["x0"] + S["x1"]) / 2
    top = (S["ylow"] - TH) if anchor == "low" else S["yhigh"]
    html = f"""<!doctype html><html><head><meta charset="UTF-8"/><meta name="viewport" content="width={S['W']}, height={S['H']}"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script><style>
@font-face{{font-family:YU;src:url(fonts/YUHelveticaBold.ttf)}}
html,body{{margin:0;background:transparent}}#root{{position:relative;width:{S['W']}px;height:{S['H']}px;overflow:hidden}}
#wrap{{position:absolute;left:{cx}px;top:{top}px;transform:translateX(-50%)}}
#chip{{display:flex;align-items:center;gap:{int(16 * sc)}px;height:{TH}px;padding:0 {int(28 * sc)}px 0 {int(14 * sc)}px;border-radius:{TH // 2}px;
  background:rgba(11,11,11,.86);box-shadow:0 10px 34px rgba(0,0,0,.45),inset 0 0 0 1.5px rgba(255,227,0,.55);white-space:nowrap}}
.tile{{position:relative;display:flex;align-items:center;justify-content:center;overflow:hidden;flex:none}}
.tile img{{display:block}}
.sheen{{position:absolute;top:-20%;left:-60%;width:40%;height:140%;transform:skewX(-18deg);
  background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.55),rgba(255,255,255,0))}}
#lab{{position:relative;font-family:YU;font-size:{FS}px;letter-spacing:-.02em;color:#fff;line-height:1;padding-bottom:{int(6 * sc)}px}}
.ch{{display:inline-block}}
#rule{{position:absolute;left:0;bottom:-{int(4 * sc)}px;height:{max(2, int(3 * sc))}px;width:100%;background:{YEL};transform-origin:left center;transform:scaleX(0)}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-width="{S['W']}" data-height="{S['H']}" data-duration="{dur + .05:.3f}">
<div class="clip" data-start="0" data-duration="{dur + .05:.3f}" data-track-index="1"><div id="wrap"><div id="chip">{''.join(tiles)}{f'<div id="lab">{letters}<i id="rule"></i></div>' if label else ''}</div></div></div>
</div><script>window.__timelines=window.__timelines||{{}};
const tl=gsap.timeline({{paused:true}});
tl.fromTo("#chip",{{opacity:0,y:22,scale:.9,filter:"blur(10px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:.45,ease:"back.out(1.5)"}},0);
{''.join(f'tl.fromTo("#t{j}",{{scale:0,rotation:-10}},{{scale:1,rotation:0,duration:.5,ease:"back.out(2.2)"}},{.06 + .08 * j:.2f});tl.fromTo("#s{j}",{{x:0}},{{x:{int(px * 2.6)},duration:.55,ease:"power2.inOut"}},{.42 + .08 * j:.2f});' for j in range(len(cue['brands'])))}
{'tl.from(".ch",{opacity:0,y:12,filter:"blur(4px)",duration:.32,ease:"power3.out",stagger:.022},.12);tl.to("#rule",{scaleX:1,duration:.4,ease:"expo.out"},.32);' if label else ''}
const hold={max(dur - .3 - .55, 0):.3f};const n=Math.max(1,Math.floor(hold/1.2));
if(hold>.6)tl.to("#wrap",{{y:-4,duration:hold/n,ease:"sine.inOut",yoyo:true,repeat:n-1}},.55);
tl.to("#chip",{{opacity:0,y:-10,scale:.97,filter:"blur(8px)",duration:.28,ease:"power2.in"}},{max(dur - .3, .5):.3f});
window.__timelines["main"]=tl;</script></body></html>"""
    (d / "index.html").write_text(html)
    est_w = (wsum + len(cue["brands"]) * 16 + (len(label) * FS * .56 if label else 0) + 42) * 1.0
    return dict(t=cue["t"], dur=dur, dir=str(d), file=str(out / f"c{k}.mov"), brands=cue["brands"], anchor=anchor,
                box=[int(cx - est_w / 2), int(top), int(cx + est_w / 2), int(top + TH)])


def face_hits(faces, t0, t1, box):
    """sampled frames in [t0, t1] where his face box comes within 20 px of the chip"""
    n = 0
    for f, (x, y, w, h) in (faces or {}).items():
        tt = int(f) / 30
        if t0 <= tt <= t1 and x < box[2] and box[0] < x + w and y < box[3] + 20 and box[1] - 20 < y + h: n += 1
    return n


def render(m):
    hf = next((h for h in HF if shutil.which(h) or os.path.exists(h)), None)
    if not hf: raise SystemExit("no hyperframes CLI")
    r = subprocess.run([hf, "render", m["dir"], "--format", "mov", "--fps", "30", "--quality", "delivery", "--quiet", "-o", m["file"]], capture_output=True, text=True)
    print(f"  render {Path(m['file']).name}: {'ok' if r.returncode == 0 and os.path.exists(m['file']) else 'FAILED ' + (r.stderr or r.stdout)[-300:]}", flush=True)


def stills(out, man, fmt):
    S = SAFE[fmt]; tiles = []
    for m in man:
        if not os.path.exists(m["file"]): continue
        p = out / f"_s{len(tiles)}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x5a5a5a:s={S['W']}x{S['H']}", "-ss", f"{min(1.0, m['dur'] - .4):.2f}", "-i", m["file"],
                        "-filter_complex", f"[0][1]overlay=0:0,drawbox=x={S['x0']}:y={S['y0']}:w={S['x1'] - S['x0']}:h={S['ylow'] + 98 - S['y0']}:color=yellow@0.5:t=2,scale=-2:640",
                        "-frames:v", "1", str(p)])
        tiles.append(p)
    if tiles:
        subprocess.run(["ffmpeg", "-v", "error", "-y", *sum([["-i", str(p)] for p in tiles], []), "-filter_complex",
                        "".join(f"[{i}]" for i in range(len(tiles))) + f"hstack=inputs={len(tiles)}" if len(tiles) > 1 else "null", str(out / "stills.jpg")])
        [p.unlink() for p in tiles]; print("  stills ->", out / "stills.jpg")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("build"); b.add_argument("cues"); b.add_argument("outdir"); b.add_argument("--format", default="9x16", choices=list(SAFE))
    b.add_argument("--anchor", default="low", choices=["low", "high"]); b.add_argument("--faces"); b.add_argument("--render", action="store_true"); b.add_argument("--stills", action="store_true")
    a = ap.parse_args(); out = Path(a.outdir).resolve(); out.mkdir(parents=True, exist_ok=True)
    idx = json.load(open(BR / "index.json")) if (BR / "index.json").exists() else {}
    faces = json.load(open(a.faces)) if a.faces else None; man = []
    for k, c in enumerate(json.load(open(a.cues))):
        missing = [x for x in c["brands"] if slug(x) not in idx]
        if missing: print(f"  note: no logo cached for {missing} (run brand_logo.py get first); chip shows the name only")
        m = build_one(c, k, out, a.format, a.anchor, idx)
        if faces:      # his face decides: the anchor that touches it in fewer sampled frames wins (ties keep --anchor)
            other = "high" if a.anchor == "low" else "low"
            m2 = build_one(c, k, out, a.format, other, idx)
            h1, h2 = face_hits(faces, c["t"], c["end"], m["box"]), face_hits(faces, c["t"], c["end"], m2["box"])
            m = m2 if h2 < h1 else build_one(c, k, out, a.format, a.anchor, idx)
            m["face_frames"] = min(h1, h2)
        man.append(m)
        if a.render: render(m)
    json.dump(man, open(out / "manifest.json", "w"), indent=1)
    print(f"{len(man)} callouts -> {out}/manifest.json")
    if a.stills: stills(out, man, a.format)


if __name__ == "__main__":
    main()
