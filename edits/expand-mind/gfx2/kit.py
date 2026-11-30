"""Book-doc graphics kit (Dan's black / yellow print style, full-frame 1920x1080 explainers + alpha overlays).
Every graphic is one HyperFrames project gfx/<name>/index.html driven by a GSAP timeline.
Use:  from kit import *;  write(name, body_html, js, dur, alpha=False);  render(name)
Times inside a graphic are seconds from its start; cue times come from cues.json (voice-over word times)."""
import os, shutil, subprocess, json
from html import escape
Y = "#FFE300"; K = "#0B0B0B"; WH = "#FFFFFF"; GR = "#8A8A84"
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = "/Users/aktorking/Downloads/danmejia-engine/library/fonts"
TEX = "/Users/aktorking/Downloads/danmejia-engine/edits/lumpi-river/mg/chaos/tex"

CSS = f"""@font-face{{font-family:YU;src:url(fonts/YUHelveticaBold.ttf)}}@font-face{{font-family:BH;src:url(fonts/BodoniHBoldItalic.ttf)}}
@font-face{{font-family:B72;src:url(fonts/Bodoni72BookItalic.ttf)}}
@font-face{{font-family:Me;src:url(fonts/Metropolis-ExtraBold.otf)}}@font-face{{font-family:MeM;src:url(fonts/Metropolis-Medium.otf)}}
@font-face{{font-family:Ar;src:url(fonts/Archivo.ttf);font-weight:100 900;font-stretch:62% 125%}}
html,body{{margin:0;background:transparent}}#root{{position:relative;width:1920px;height:1080px;overflow:hidden}}
.a{{position:absolute}}.fs{{position:absolute;left:0;top:0;width:1920px;height:1080px}}
.bg{{position:absolute;inset:0;background:{K} url(tex/paper_k.jpg) center/1920px 1080px}}
.vig{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 46%,rgba(0,0,0,0) 38%,rgba(0,0,0,.72) 100%);pointer-events:none}}
.grain{{position:absolute;inset:-20px;background:url(tex/paper_k.jpg) center/1920px 1080px;mix-blend-mode:overlay;opacity:.22;pointer-events:none}}
.glow{{position:absolute;border-radius:50%;background:radial-gradient(circle,rgba(255,227,0,.20),rgba(255,227,0,0) 65%);pointer-events:none}}
.yu{{font-family:YU;letter-spacing:-.03em;line-height:.92}}.bh{{font-family:BH;letter-spacing:-.02em;line-height:.95}}
.b72{{font-family:B72;letter-spacing:-.01em}}
.me{{font-family:Me;letter-spacing:-.01em}}.mm{{font-family:MeM;letter-spacing:.24em;text-transform:uppercase}}
.ar{{font-family:Ar;font-weight:900;font-stretch:125%;letter-spacing:-.02em;line-height:.88}}
.w{{color:{WH}}}.y{{color:{Y}}}.k{{color:{K}}}.g{{color:{GR}}}
.c{{text-align:center}}.cx{{left:0;width:1920px;text-align:center}}
.sh{{text-shadow:0 4px 18px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.6)}}
.pn{{position:absolute;border-radius:18px;background:rgba(14,14,14,.92) url(tex/paper_k.jpg) center/1920px 1080px;
     box-shadow:0 22px 60px rgba(0,0,0,.6),inset 0 0 0 1px rgba(255,255,255,.07);overflow:hidden}}
.pn.top:before{{content:"";position:absolute;left:0;top:0;right:0;height:4px;background:{Y}}}
.tick{{position:absolute;width:16px;height:16px;border-color:{Y};border-style:solid;opacity:.9}}
.yb{{background:{Y} url(tex/paper_y.jpg) center/1920px 1080px;color:{K};overflow:hidden}}
.wb{{background:#F4F1EA url(tex/paper_w.jpg) center/1920px 1080px;color:{K};overflow:hidden}}
.tx{{background:{Y} url(tex/paper_y.jpg) center/900px 520px;-webkit-background-clip:text;background-clip:text;color:transparent}}
.rule{{position:absolute;height:2px;background:{Y}}}
svg{{overflow:visible}}.ln{{fill:none;stroke-linecap:round;stroke-linejoin:round}}
.streak{{position:absolute;height:6px;border-radius:3px;background:linear-gradient(90deg,rgba(255,227,0,0),{Y} 60%,#fff);filter:blur(1px);
         box-shadow:0 0 24px 6px rgba(255,227,0,.55);opacity:0}}
.strike{{position:absolute;height:6px;background:{Y};transform-origin:left center;box-shadow:0 0 18px rgba(255,227,0,.5)}}
"""
JS = r"""const tl=gsap.timeline({paused:true});
const blurIn=(s,t,d=.45,y=22)=>tl.fromTo(s,{opacity:0,y:y,filter:"blur(14px)"},{opacity:1,y:0,filter:"blur(0px)",duration:d,ease:"expo.out"},t);
const fadeIn=(s,t,d=.6)=>tl.fromTo(s,{opacity:0},{opacity:1,duration:d,ease:"power2.out"},t);
const popIn=(s,t,d=.55)=>tl.fromTo(s,{opacity:0,scale:.6,filter:"blur(10px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:d,ease:"back.out(2.0)"},t);
const zoomIn=(s,t,d=.7)=>tl.fromTo(s,{opacity:0,scale:1.25,filter:"blur(18px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:d,ease:"expo.out"},t);
const out=(s,t,d=.35)=>tl.to(s,{opacity:0,filter:"blur(14px)",y:-10,duration:d,ease:"power2.in"},t);
const dim=(s,t,o=.28,d=.5)=>tl.to(s,{opacity:o,filter:"blur(1.5px)",duration:d,ease:"power2.out"},t);
const wipe=(s,t,d=.55)=>tl.fromTo(s,{clipPath:"inset(0 100% 0 0)"},{clipPath:"inset(0 0% 0 0)",duration:d,ease:"expo.out"},t);
const wipeUp=(s,t,d=.55)=>tl.fromTo(s,{clipPath:"inset(100% 0 0 0)"},{clipPath:"inset(0% 0 0 0)",duration:d,ease:"expo.out"},t);
const grow=(s,t,d=.6)=>tl.fromTo(s,{scaleX:0},{scaleX:1,duration:d,ease:"expo.inOut"},t);
const letters=(s,t,st=.03,d=.5)=>tl.fromTo(s,{opacity:0,y:34,filter:"blur(10px)"},{opacity:1,y:0,filter:"blur(0px)",duration:d,ease:"expo.out",stagger:st},t);
const draw=(s,t,d=.7,e="power2.inOut")=>tl.fromTo(s,{strokeDashoffset:1},{strokeDashoffset:0,duration:d,ease:e},t);
const count=(s,a,b,t,d,pre="",post="",dec=0,sep=true)=>{const o={v:a};const f=v=>{let x=v.toFixed(dec);if(sep)x=Number(x).toLocaleString("en-US",{minimumFractionDigits:dec,maximumFractionDigits:dec});return pre+x+post};
   document.querySelector(s).textContent=f(a);tl.to(o,{v:b,duration:d,ease:"power2.out",onUpdate:()=>{document.querySelector(s).textContent=f(o.v)}},t)};
const streak=(s,t,x0,x1,d=.6)=>{tl.fromTo(s,{x:x0,opacity:0,scaleX:.3},{x:x1,opacity:1,scaleX:1,duration:d*.6,ease:"power2.in"},t);
   tl.to(s,{opacity:0,duration:d*.4,ease:"power2.out"},t+d*.6)};
const push=(s,dur,a=1,b=1.05)=>tl.fromTo(s,{scale:a},{scale:b,duration:dur,ease:"none"},0);
const drift=(s,dur,x=0,y=-14)=>tl.fromTo(s,{x:0,y:0},{x:x,y:y,duration:dur,ease:"sine.inOut"},0);
const press=(s,t)=>{tl.to(s,{scale:.9,duration:.09,ease:"power2.in"},t);tl.to(s,{scale:1,duration:.32,ease:"back.out(3)"},t+.09)};
const flash=(s,t)=>{tl.fromTo(s,{opacity:0},{opacity:.55,duration:.06},t);tl.to(s,{opacity:0,duration:.5,ease:"power2.out"},t+.06)};
"""

PORTRAIT = os.environ.get("GFX_PORTRAIT") == "1"
CW_, CH_ = (1080, 1920) if PORTRAIT else (1920, 1080)
def _swap(t): return t.replace("1920", "@@").replace("1080", "1920").replace("@@", "1080")
if PORTRAIT: CSS = _swap(CSS)
SAFE_CENTER = PORTRAIT and os.environ.get("GFX_SAFE_CENTER") == "1"
def page(body, js, dur, alpha=False):
    # Dan 2026-11-22: everything truly centred (x 540) with an even 192 px margin both sides (the right one is the social button column).
    # Portrait graphics were laid out in the safe box x 64-888 (centre 476); scaled 0.8447 about (888, 288) that box becomes x 192-888,
    # centred on 540, top still at y 288. The paper background, vignette and grain stay full-frame (outside the scaled layer).
    if SAFE_CENTER: body = f'<div class="fs" style="transform-origin:888px 288px;transform:scale(.8447)">{body}</div>'
    bg = "" if alpha else '<div class="bg"></div>'
    over = "" if alpha else '<div class="vig"></div><div class="grain" id="grain"></div>'
    return f"""<!doctype html><html><head><meta charset="UTF-8"/><meta name="viewport" content="width={CW_}, height={CH_}"/><title>gfx</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-width="{CW_}" data-height="{CH_}" data-duration="{dur:.3f}">
<div class="clip fs" data-start="0" data-duration="{dur:.3f}" data-track-index="1">{bg}<div class="fs" id="cam">{body}</div>{over}</div></div>
<script>window.__timelines=window.__timelines||{{}};{JS}
{"" if alpha else 'tl.fromTo("#grain",{x:0,y:0},{x:14,y:-9,duration:.12,ease:"steps(1)",repeat:' + str(int(dur / .12)) + ',yoyo:true},0);'}
{js}
tl.set("#root",{{opacity:1}},{dur:.3f});window.__timelines["main"]=tl;</script></body></html>"""

def ticks(o=12):
    return (f'<div class="tick" style="left:{o}px;top:{o}px;border-width:2px 0 0 2px"></div><div class="tick" style="right:{o}px;top:{o}px;border-width:2px 2px 0 0"></div>'
            f'<div class="tick" style="left:{o}px;bottom:{o}px;border-width:0 0 2px 2px"></div><div class="tick" style="right:{o}px;bottom:{o}px;border-width:0 2px 2px 0"></div>')
def panel(x, y, w, h, idn, inner, top=True, extra=""):
    return f'<div class="pn{" top" if top else ""}" id="{idn}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{extra}">{ticks()}{inner}</div>'
def panel_in(idn, t, d=.6):
    return (f'tl.fromTo("#{idn}",{{opacity:0,clipPath:"inset(0 0 100% 0 round 18px)",filter:"blur(8px)"}},'
            f'{{opacity:1,clipPath:"inset(0 0 0% 0 round 18px)",filter:"blur(0px)",duration:{d},ease:"expo.out"}},{t:.3f});')
def spans(txt, cls=""):
    return "".join(f'<span class="{cls}" style="display:inline-block;white-space:pre">{escape(ch)}</span>' for ch in txt)
def label(txt, x, y, idn, size=24, col=Y, extra=""):
    return f'<div class="a mm" id="{idn}" style="left:{x}px;top:{y}px;font-size:{size}px;color:{col};{extra}">{escape(txt)}</div>'
def chapter_tag(num, txt, idn="chap", x=96, y=86):
    """small top-left chapter stamp: yellow number block + spaced caps"""
    return (f'<div class="a" id="{idn}" style="left:{x}px;top:{y}px;display:flex;align-items:center;gap:16px">'
            f'<div class="yb me" style="font-size:22px;padding:6px 10px 4px;border-radius:4px">{escape(num)}</div>'
            f'<div class="mm w" style="font-size:18px">{escape(txt)}</div></div>')

# 24-unit line icons; strokes draw on with draw("#id .d", t)
ICONS = {
 "phone": '<rect class="ln d" pathLength="1" x="6" y="2" width="12" height="20" rx="2.6"/><path class="ln d" pathLength="1" d="M10.5 18.5h3"/>',
 "camera": '<path class="ln d" pathLength="1" d="M3 8.5A1.5 1.5 0 0 1 4.5 7h3l1.6-2.2h5.8L16.5 7h3A1.5 1.5 0 0 1 21 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5z"/><circle class="ln d" pathLength="1" cx="12" cy="12.8" r="3.6"/>',
 "map": '<path class="ln d" pathLength="1" d="M3 6.5l6-2.5 6 2.5 6-2.5v13.5l-6 2.5-6-2.5-6 2.5z"/><path class="ln d" pathLength="1" d="M9 4v13.5M15 6.5V20"/>',
 "pin": '<path class="ln d" pathLength="1" d="M12 22s7-6.4 7-12a7 7 0 1 0-14 0c0 5.6 7 12 7 12z"/><circle class="ln d" pathLength="1" cx="12" cy="10" r="2.6"/>',
 "music": '<path class="ln d" pathLength="1" d="M9 18V5.5l11-2v12.5"/><circle class="ln d" pathLength="1" cx="6.5" cy="18" r="2.5"/><circle class="ln d" pathLength="1" cx="17.5" cy="16" r="2.5"/>',
 "msg": '<path class="ln d" pathLength="1" d="M4 5h16a1.5 1.5 0 0 1 1.5 1.5v9A1.5 1.5 0 0 1 20 17H9l-4.5 3.5V17H4a1.5 1.5 0 0 1-1.5-1.5v-9A1.5 1.5 0 0 1 4 5z"/>',
 "video": '<rect class="ln d" pathLength="1" x="2.5" y="6" width="14" height="12" rx="2"/><path class="ln d" pathLength="1" d="M16.5 10.5l5-3v9l-5-3z"/>',
 "globe": '<circle class="ln d" pathLength="1" cx="12" cy="12" r="9"/><path class="ln d" pathLength="1" d="M3 12h18M12 3c2.6 2.6 3.8 5.6 3.8 9s-1.2 6.4-3.8 9c-2.6-2.6-3.8-5.6-3.8-9S9.4 5.6 12 3z"/>',
 "car": '<path class="ln d" pathLength="1" d="M4 16v-4l2-5h12l2 5v4M3 16h18v3H3zM6.5 19v1.5M17.5 19v1.5"/><circle class="ln d" pathLength="1" cx="7" cy="13.2" r="1"/><circle class="ln d" pathLength="1" cx="17" cy="13.2" r="1"/>',
 "heart": '<path class="ln d" pathLength="1" d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.2 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z"/>',
 "home": '<path class="ln d" pathLength="1" d="M3 11l9-7 9 7M5.5 9.5V20h13V9.5M10 20v-5.5h4V20"/>',
 "plane": '<path class="ln d" pathLength="1" d="M21 15.5l-8-4.5V5a1.5 1.5 0 0 0-3 0v6L2 15.5V17l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-4.5l8 2.5z"/>',
 "body": '<circle class="ln d" pathLength="1" cx="12" cy="4.5" r="2.2"/><path class="ln d" pathLength="1" d="M5 9l7 1.2L19 9M12 10.2V15M12 15l-3.5 6.5M12 15l3.5 6.5"/>',
 "dollar": '<circle class="ln d" pathLength="1" cx="12" cy="12" r="9"/><path class="ln d" pathLength="1" d="M15 8.6c-.6-1-1.7-1.6-3-1.6-1.8 0-3 1-3 2.4 0 3.2 6.2 1.8 6.2 5 0 1.4-1.3 2.6-3.2 2.6-1.4 0-2.6-.6-3.2-1.7M12 5.5V7M12 17v1.5"/>',
 "briefcase": '<rect class="ln d" pathLength="1" x="3" y="7" width="18" height="13" rx="2"/><path class="ln d" pathLength="1" d="M8.5 7V5.5A1.5 1.5 0 0 1 10 4h4a1.5 1.5 0 0 1 1.5 1.5V7M3 12.5h18"/>',
 "eye": '<path class="ln d" pathLength="1" d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z"/><circle class="ln d" pathLength="1" cx="12" cy="12" r="3"/>',
 "clock": '<circle class="ln d" pathLength="1" cx="12" cy="12" r="9"/><path class="ln d" pathLength="1" d="M12 7v5l3.5 2"/>',
 "user": '<circle class="ln d" pathLength="1" cx="12" cy="8" r="4"/><path class="ln d" pathLength="1" d="M4 21c1.4-4 4.3-6 8-6s6.6 2 8 6"/>',
 "check": '<path class="ln d" pathLength="1" d="M4 12.5l5 5L20 6.5"/>',
 "x": '<path class="ln d" pathLength="1" d="M6 6l12 12M18 6L6 18"/>',
 "pen": '<path class="ln d" pathLength="1" d="M4 20l1-4.5L16 4.5a2.1 2.1 0 0 1 3 3L8 18.5zM14 6.5l3 3"/>',
 "flag": '<path class="ln d" pathLength="1" d="M5 21V4M5 4.5h12l-2.5 4 2.5 4H5"/>',
 "spark": '<path class="ln d" pathLength="1" d="M12 3l1.8 5.6L19.5 10l-5.7 1.6L12 17l-1.8-5.4L4.5 10l5.7-1.4z"/>',
 "arrow": '<path class="ln d" pathLength="1" d="M4 12h15M14 6.5l5.5 5.5-5.5 5.5"/>',
 "book": '<path class="ln d" pathLength="1" d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5zM4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5"/>',
 "lotus": '<path class="ln d" pathLength="1" d="M12 19c-2-2.4-3-5-3-7.6S10 6.6 12 4.5c2 2.1 3 4.3 3 6.9S14 16.6 12 19zM12 19c-3.6-.2-6.6-2-8-5 2.4-.6 4.8-.2 6.6 1.2M12 19c3.6-.2 6.6-2 8-5-2.4-.6-4.8-.2-6.6 1.2M3 20.5h18"/>',
}
def ico(kind, idn, x, y, s, col=WH, sw=1.6, extra=""):
    return (f'<svg class="a" id="{idn}" viewBox="0 0 24 24" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;stroke:{col};stroke-width:{sw};{extra}">'
            f'<g style="stroke-dasharray:1 1">{ICONS[kind]}</g></svg>')
def ico_in(idn, t, d=.8):
    return f'draw("#{idn} .d",{t:.3f},{d});tl.fromTo("#{idn}",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.45,ease:"back.out(2)"}},{t:.3f});'

def write(name, body, js, dur, alpha=False):
    p = os.path.join(HERE, name); os.makedirs(p, exist_ok=True)
    for sub, src in (("fonts", FONTS), ("tex", TEX)):
        d = os.path.join(p, sub)
        if not os.path.exists(d): os.symlink(src, d)
    open(os.path.join(p, "index.html"), "w").write(page(body, js, dur, alpha))
    json.dump(dict(name=name, dur=dur, alpha=alpha), open(os.path.join(p, "meta.json"), "w"))
    return p

def render(name, quality="delivery"):
    p = os.path.join(HERE, name); m = json.load(open(os.path.join(p, "meta.json")))
    ext = "mov" if m["alpha"] else "mp4"
    cmd = f'cd "{p}" && /Users/aktorking/.npm/_npx/702923228c2ce1e6/node_modules/.bin/hyperframes render --format {ext} --resolution {"portrait" if PORTRAIT else "landscape"} --fps 30 --quality {quality} --workers 3 --quiet -o ../out/{name}.{ext}'
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    print("render", name, r.returncode, (r.stdout + r.stderr)[-600:] if r.returncode else "ok", flush=True)
    return r.returncode == 0

def stills(name, n=8):
    """contact sheet of n frames -> gfx/qa/<name>.jpg"""
    m = json.load(open(os.path.join(HERE, name, "meta.json"))); f = os.path.join(HERE, "out", f'{name}.{"mov" if m["alpha"] else "mp4"}')
    q = os.path.join(HERE, "qa"); os.makedirs(q, exist_ok=True); ts = [m["dur"] * (k + .5) / n for k in range(n)]
    sel = "+".join(f"eq(n\\,{int(t * 30)})" for t in ts)
    bgp = ""
    subprocess.run(["/Users/aktorking/.local/bin/ffmpeg", "-v", "error", "-y", "-i", f, "-filter_complex",
                    f"{f'color=c=0x505050:s={CW_}x{CH_}:d=' + str(m['dur']) + '[b];[b][0:v]overlay=shortest=1,' if m['alpha'] else '[0:v]'}select='{sel}',scale={'360:640' if PORTRAIT else '640:360'},tile=4x{(n + 3) // 4}",
                    "-frames:v", "1", "-vsync", "0", os.path.join(q, f"{name}.jpg")], check=True)
    return os.path.join(q, f"{name}.jpg")

# ---------------------------------------------------------------- cue lookup (voice-over word times, seconds from the graphic's start)
import re as _re
_n = lambda w: _re.sub(r"[^a-z0-9$]", "", w.lower())
class Cue:
    """c = Cue("money"); c.dur; c.at("Then twenty") -> start of 'Then'; c.at("twenty", end=True) -> end of 'twenty';
    search starts after the previous match unless after=0 is passed (phrases are found in order)."""
    def __init__(self, name):
        d = json.load(open(os.path.join(HERE, "cues.json")))[name]; self.d = d; self.dur = d["dur"]; self.W = d["words"]; self.i = 0
        self.text = d.get("text"); self.style = d.get("style")
    def at(self, phrase, end=False, after=None):
        p = [_n(x) for x in phrase.split() if _n(x)]; st = self.i if after is None else after
        for i in range(st, len(self.W) - len(p) + 1):
            if all(_n(self.W[i + k][0]) == p[k] for k in range(len(p))):
                self.i = i + 1; return self.W[i + len(p) - 1][2] if end else self.W[i][1]
        raise KeyError(f"cue not found: {phrase!r} in {[w[0] for w in self.W]}")
