"""Shanghai v2 motion graphics (Dan 2026-11-16): animated black / yellow explainers with moving icons, one HyperFrames
composition per beat under full/mg2/<name>/, rendered 4K ProRes 4444 with alpha (composed at 1920x1080, DPR 2).
Times come from the edit (full_plan.at / tl), so a re-cut only needs a rebuild + re-render.
Layout contract (1080 space): Dan is a centred full-body figure (x ~650-1270), captions at y 850-1005.
Graphics live in the left third (x 40-625), the right third (x 1295-1880) or the top band.
usage: mg2_build.py [--render name,name|all] [--sheet]"""
import json, os, shutil, subprocess, sys, math, random
from html import escape
import full_plan as F, proj

Y = "#FFE300"; K = "#0B0B0B"; WH = "#FFFFFF"
ROOT = "full/mg2"; LIB_FONTS = proj.fonts_dir
LIB_TEX = proj.mg2_tex_dir

def at(c, p, after=-1, end=False): return F.at(c, p, after, end)
def tl(c, t): return F.tl(c, t)

CSS = f"""@font-face{{font-family:YU;src:url(fonts/YUHelveticaBold.ttf)}}@font-face{{font-family:BH;src:url(fonts/BodoniHBoldItalic.ttf)}}
@font-face{{font-family:Me;src:url(fonts/Metropolis-ExtraBold.otf)}}@font-face{{font-family:MeM;src:url(fonts/Metropolis-Medium.otf)}}
@font-face{{font-family:Ar;src:url(fonts/Archivo.ttf);font-weight:100 900;font-stretch:62% 125%}}
html,body{{margin:0;background:transparent}}#root{{position:relative;width:1920px;height:1080px;overflow:hidden}}
.a{{position:absolute}}.fs{{position:absolute;left:0;top:0;width:1920px;height:1080px}}
.yu{{font-family:YU;letter-spacing:-.025em;line-height:.92}}.bh{{font-family:BH;letter-spacing:-.02em}}
.me{{font-family:Me;letter-spacing:-.01em}}.mm{{font-family:MeM;letter-spacing:.22em;text-transform:uppercase}}
.ar{{font-family:Ar;font-weight:900;font-stretch:125%;letter-spacing:-.02em;line-height:.9}}
.w{{color:{WH}}}.y{{color:{Y}}}.k{{color:{K}}}
.sh{{text-shadow:0 4px 18px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.6)}}
.pn{{position:absolute;border-radius:18px;background:rgba(11,11,11,.86) url(tex/paper_k.jpg) center/1920px 1080px;
     box-shadow:0 22px 60px rgba(0,0,0,.55),inset 0 0 0 1px rgba(255,255,255,.06);overflow:hidden}}
.pn:before{{content:"";position:absolute;left:0;top:0;right:0;height:4px;background:{Y}}}
.tick{{position:absolute;width:16px;height:16px;border-color:{Y};border-style:solid;opacity:.9}}
.yb{{background:{Y} url(tex/paper_y.jpg) center/1920px 1080px;color:{K};overflow:hidden}}
.sw{{position:absolute;top:-20%;left:0;width:34%;height:140%;background:linear-gradient(100deg,rgba(255,255,255,0),rgba(255,255,255,.75) 50%,rgba(255,255,255,0));pointer-events:none;mix-blend-mode:screen}}
.tx{{background:{Y} url(tex/paper_y.jpg) center/900px 520px;-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 6px 18px rgba(0,0,0,.45))}}
.ink{{-webkit-mask-image:url(tex/ink.png);-webkit-mask-size:1920px 1080px}}
.grain{{position:absolute;inset:0;background:url(tex/paper_k.jpg) center/1920px 1080px;mix-blend-mode:overlay;opacity:.18;pointer-events:none}}
svg{{overflow:visible}}.ln{{fill:none;stroke-linecap:round;stroke-linejoin:round}}
.streak{{position:absolute;height:6px;border-radius:3px;background:linear-gradient(90deg,rgba(255,227,0,0),{Y} 60%,#fff);filter:blur(1px);
         box-shadow:0 0 24px 6px rgba(255,227,0,.55);opacity:0}}
"""
JS = r"""const tl=gsap.timeline({paused:true});
const blurIn=(s,t,d=.38,y=22)=>tl.fromTo(s,{opacity:0,y:y,filter:"blur(14px)"},{opacity:1,y:0,filter:"blur(0px)",duration:d,ease:"expo.out"},t);
const popIn=(s,t,d=.5)=>tl.fromTo(s,{opacity:0,scale:.6,filter:"blur(10px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:d,ease:"back.out(2.2)"},t);
const out=(s,t,d=.32)=>tl.to(s,{opacity:0,filter:"blur(14px)",y:-10,duration:d,ease:"power2.in"},t);
const wipe=(s,t,d=.5)=>tl.fromTo(s,{clipPath:"inset(0 100% 0 0)"},{clipPath:"inset(0 0% 0 0)",duration:d,ease:"expo.out"},t);
const wipeUp=(s,t,d=.5)=>tl.fromTo(s,{clipPath:"inset(100% 0 0 0)"},{clipPath:"inset(0% 0 0 0)",duration:d,ease:"expo.out"},t);
const letters=(s,t,st=.028,d=.42)=>tl.fromTo(s,{opacity:0,y:30,filter:"blur(10px)"},{opacity:1,y:0,filter:"blur(0px)",duration:d,ease:"expo.out",stagger:st},t);
const draw=(s,t,d=.6,e="power2.inOut")=>tl.fromTo(s,{strokeDashoffset:1},{strokeDashoffset:0,duration:d,ease:e},t);
const count=(s,a,b,t,d,pre="",post="",dec=0)=>{const o={v:a};tl.to(o,{v:b,duration:d,ease:"power2.out",
   onUpdate:()=>{document.querySelector(s).textContent=pre+o.v.toFixed(dec)+post}},t);tl.call(()=>{},null,t)};
const streak=(s,t,x0,x1,d=.55)=>{tl.fromTo(s,{x:x0,opacity:0,scaleX:.3},{x:x1,opacity:1,scaleX:1,duration:d*.6,ease:"power2.in"},t);
   tl.to(s,{opacity:0,duration:d*.4,ease:"power2.out"},t+d*.6)};
const along=(p,s,t,d,e="power1.inOut",rot=false)=>{const path=document.querySelector(p),el=document.querySelector(s),L=path.getTotalLength(),o={u:0};
   const set=()=>{const q=path.getPointAtLength(o.u*L),q2=path.getPointAtLength(Math.min(L,o.u*L+1));
     el.setAttribute("transform","translate("+q.x+","+q.y+")"+(rot?" rotate("+(Math.atan2(q2.y-q.y,q2.x-q.x)*57.3)+")":""))};
   set();tl.to(o,{u:1,duration:d,ease:e,onUpdate:set},t)};
const press=(s,t)=>{tl.to(s,{scale:.9,duration:.09,ease:"power2.in"},t);tl.to(s,{scale:1,duration:.32,ease:"back.out(3)"},t+.09)};
"""

def page(body, js, dur):
    return f"""<!doctype html><html><head><meta charset="UTF-8"/><meta name="viewport" content="width=1920, height=1080"/><title>mg2</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-width="1920" data-height="1080" data-duration="{dur:.3f}">
<div class="clip fs" data-start="0" data-duration="{dur:.3f}" data-track-index="1">{body}</div></div>
<script>window.__timelines=window.__timelines||{{}};{JS}{js}
tl.set("#root",{{opacity:1}},{dur:.3f});window.__timelines["main"]=tl;</script></body></html>"""

def ticks(w, h, c=Y, o=10):
    return (f'<div class="tick" style="left:{o}px;top:{o}px;border-width:2px 0 0 2px"></div><div class="tick" style="right:{o}px;top:{o}px;border-width:2px 2px 0 0"></div>'
            f'<div class="tick" style="left:{o}px;bottom:{o}px;border-width:0 0 2px 2px"></div><div class="tick" style="right:{o}px;bottom:{o}px;border-width:0 2px 2px 0"></div>')
def label(txt, x, y, idn, size=17, col=Y):
    return f'<div class="a mm" id="{idn}" style="left:{x}px;top:{y}px;font-size:{size}px;color:{col}">{escape(txt)}</div>'
def panel(x, y, w, h, idn, inner, extra=""):
    return f'<div class="pn" id="{idn}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{extra}">{ticks(w, h)}{inner}<div class="grain"></div></div>'
def panel_in(idn, t, d=.55):      # scale from the top rule + blur, then the content
    return (f'tl.fromTo("#{idn}",{{opacity:0,clipPath:"inset(0 0 100% 0 round 18px)",filter:"blur(8px)"}},'
            f'{{opacity:1,clipPath:"inset(0 0 0% 0 round 18px)",filter:"blur(0px)",duration:{d},ease:"expo.out"}},{t:.3f});')
def panel_out(idn, t, d=.34):
    return f'tl.to("#{idn}",{{opacity:0,clipPath:"inset(0 0 100% 0 round 18px)",filter:"blur(10px)",duration:{d},ease:"power2.in"}},{t:.3f});'
def spans(txt, cls=""):
    return "".join(f'<span class="{cls}" style="display:inline-block;white-space:pre">{escape(ch)}</span>' for ch in txt)

def scrim(side="left", w=820):
    g = "90deg" if side == "left" else "270deg"; pos = "left:0" if side == "left" else "right:0"
    return f'<div class="a" id="scr" style="{pos};top:0;width:{w}px;height:1080px;background:linear-gradient({g},rgba(0,0,0,.6),rgba(0,0,0,.38) 45%,rgba(0,0,0,0));opacity:0"></div>'
def scrim_js(d): return f'tl.to("#scr",{{opacity:1,duration:.35}},0);tl.to("#scr",{{opacity:0,duration:.4}},{d - .4:.3f});'
# ---------------------------------------------------------------- icons (24-unit line icons scaled; stroke draws on)
def ico(kind, idn, x, y, s, col=WH, sw=1.8, extra=""):
    P = {
     "pin": '<path class="ln d" pathLength="1" d="M12 22s7-6.4 7-12a7 7 0 1 0-14 0c0 5.6 7 12 7 12z"/><circle class="ln d" pathLength="1" cx="12" cy="10" r="2.6"/>',
     "phone": '<rect class="ln d" pathLength="1" x="6" y="2" width="12" height="20" rx="2.6"/><path class="ln d" pathLength="1" d="M10.5 18.5h3"/>',
     "card": '<rect class="ln d" pathLength="1" x="2" y="5" width="20" height="14" rx="2.4"/><path class="ln d" pathLength="1" d="M2 9.5h20M6 15h4"/>',
     "check": '<path class="ln d" pathLength="1" d="M4 12.5l5 5L20 6.5"/>',
     "x": '<path class="ln d" pathLength="1" d="M6 6l12 12M18 6L6 18"/>',
     "shield": '<path class="ln d" pathLength="1" d="M12 2.5l8 3v6c0 5-3.4 8.6-8 10-4.6-1.4-8-5-8-10v-6z"/><path class="ln d" pathLength="1" d="M8.5 12l2.5 2.5 4.5-5"/>',
     "id": '<rect class="ln d" pathLength="1" x="2" y="4.5" width="20" height="15" rx="2.2"/><circle class="ln d" pathLength="1" cx="8" cy="11" r="2.4"/><path class="ln d" pathLength="1" d="M4.6 16.6c.9-1.7 2-2.4 3.4-2.4s2.5.7 3.4 2.4M14 9.5h5M14 13h4"/>',
     "msg": '<path class="ln d" pathLength="1" d="M4 5h16a1.5 1.5 0 0 1 1.5 1.5v9A1.5 1.5 0 0 1 20 17H9l-4.5 3.5V17H4a1.5 1.5 0 0 1-1.5-1.5v-9A1.5 1.5 0 0 1 4 5z"/>',
     "ticket": '<path class="ln d" pathLength="1" d="M3 7.5V5h18v2.5a2.5 2.5 0 0 0 0 5V15H3v-2.5a2.5 2.5 0 0 0 0-5z"/><path class="ln d" pathLength="1" d="M14.5 5.5v9" stroke-dasharray=".06 .05"/>',
     "plane": '<path class="ln d" pathLength="1" d="M21 15.5l-8-4.5V5a1.5 1.5 0 0 0-3 0v6L2 15.5V17l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-4.5l8 2.5z"/>',
     "car": '<path class="ln d" pathLength="1" d="M4 16v-4l2-5h12l2 5v4M3 16h18v3H3zM6.5 19v1.5M17.5 19v1.5"/><circle class="ln d" pathLength="1" cx="7" cy="13.2" r="1"/><circle class="ln d" pathLength="1" cx="17" cy="13.2" r="1"/>',
     "spark": '<path class="ln d" pathLength="1" d="M12 2v5M12 17v5M2 12h5M17 12h5M5 5l3.3 3.3M15.7 15.7L19 19M19 5l-3.3 3.3M8.3 15.7L5 19"/>',
     "heart": '<path class="ln d" pathLength="1" d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.2 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z"/>',
     "list": '<rect class="ln d" pathLength="1" x="4" y="3" width="16" height="18" rx="2"/><path class="ln d" pathLength="1" d="M8 8h8M8 12h8M8 16h5"/>',
     "moon": '<path class="ln d" pathLength="1" d="M20 14.5A8.5 8.5 0 1 1 9.5 4a7 7 0 0 0 10.5 10.5z"/>',
     "comment": '<path class="ln d" pathLength="1" d="M4 4.5h16a1.5 1.5 0 0 1 1.5 1.5v10a1.5 1.5 0 0 1-1.5 1.5h-9l-5 4v-4H4A1.5 1.5 0 0 1 2.5 16V6A1.5 1.5 0 0 1 4 4.5z"/><path class="ln d" pathLength="1" d="M7 9.5h10M7 13h6"/>',
     "key": '<circle class="ln d" pathLength="1" cx="8" cy="12" r="4"/><path class="ln d" pathLength="1" d="M12 12h9M18 12v3M21 12v2"/>',
     "clock": '<circle class="ln d" pathLength="1" cx="12" cy="12" r="9"/><path class="ln d" pathLength="1" d="M12 7v5l3.5 2"/>',
     "tunnel": '<path class="ln d" pathLength="1" d="M3 20V12a9 9 0 0 1 18 0v8"/><path class="ln d" pathLength="1" d="M7 20v-7a5 5 0 0 1 10 0v7M3 20h18"/>',
     "tower": '<path class="ln d" pathLength="1" d="M12 2v3M10 21l2-16 2 16M7.5 21h9"/><circle class="ln d" pathLength="1" cx="12" cy="8" r="2.2"/><circle class="ln d" pathLength="1" cx="12" cy="15" r="1.6"/>',
     "skyline": '<path class="ln d" pathLength="1" d="M2 21h20M4 21v-7h3v7M8 21V9h3v12M12 21V4l2 2v15M15 21v-9h3v9M19 21v-5h2"/>',
     "garden": '<path class="ln d" pathLength="1" d="M3 9l9-5 9 5M5 9v1.5h14V9M6 10.5V20M18 10.5V20M3 20h18M10 20v-4h4v4"/>',
    }[kind]
    return (f'<svg class="a" id="{idn}" viewBox="0 0 24 24" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;stroke:{col};stroke-width:{sw};{extra}">'
            f'<g style="stroke-dasharray:1 1">{P}</g></svg>')
def ico_in(idn, t, d=.7): return f'draw("#{idn} .d",{t:.3f},{d});tl.fromTo("#{idn}",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.4,ease:"back.out(2)"}},{t:.3f});'

# ---------------------------------------------------------------- beats
# PROJECT: every @beat function below (name, days, checkout, route, amap, dallas, ... cta) is Shanghai content: its text, icons and timing
# anchors (at/tl on this video's words). Keep the helpers above, rewrite the beats; the function name is the beat id in full/mg2/manifest.json.
BEATS = {}
def beat(fn): BEATS[fn.__name__] = fn; return fn

def stamp(lines, sub, icon, x=64, y=78):
    """location / chapter stamp: icon disc + yellow print block + black sub chip, on a soft dark corner, wipes in on the word"""
    return (f'<div class="a" id="bk" style="left:0;top:0;width:1000px;height:330px;background:radial-gradient(ellipse at 0% 0%,rgba(0,0,0,.6),rgba(0,0,0,.25) 45%,rgba(0,0,0,0) 70%);opacity:0"></div>'
            f'<div class="a" id="st" style="left:{x}px;top:{y}px">'
            f'<div class="a" id="disc" style="left:0;top:0;width:72px;height:72px;border-radius:50%;background:#0b0b0b;box-shadow:0 8px 24px rgba(0,0,0,.5);border:2px solid {Y}"></div>'
            + ico(icon, "ic", 16, 16, 40, Y, 2.0) +
            f'<div class="a yb" id="blk" style="left:86px;top:4px;padding:12px 22px 7px;border-radius:6px;white-space:nowrap;box-shadow:0 10px 26px rgba(0,0,0,.45)"><span class="yu" style="font-size:54px">{escape(lines)}</span></div>'
            f'<div class="a" id="sub" style="left:88px;top:90px;padding:7px 14px 6px;border-radius:6px;background:#0b0b0b;white-space:nowrap"><span class="yu w" style="font-size:28px">{escape(sub.upper())}</span></div>'
            f'<div class="streak" id="sk" style="left:86px;top:28px;width:280px"></div></div>')

@beat
def name():
    t0 = at("05", "another beautiful morning", 0) + .45; d = 4.6
    body = (f'<div class="a" id="bk" style="left:0;top:600px;width:760px;height:190px;background:linear-gradient(90deg,rgba(0,0,0,.62),rgba(0,0,0,.35) 55%,rgba(0,0,0,0))"></div>'
            f'<div class="a" id="g" style="left:64px;top:628px">'
            f'<div class="a yb ink" id="blk" style="left:0;top:0;padding:14px 26px 8px;border-radius:6px;white-space:nowrap"><span class="yu" style="font-size:76px">DAN MEJIA</span></div>'
            + ico("pin", "pin", 4, 108, 38, Y, 2.2) +
            f'<div class="a yu w" id="loc" style="left:50px;top:110px;font-size:34px;white-space:nowrap">SHANGHAI, CHINA</div>'
            f'<div class="a mm" id="dt" style="left:340px;top:122px;font-size:15px;color:rgba(255,255,255,.7);white-space:nowrap">last day</div>'
            f'<div class="streak" id="sk" style="left:0;top:40px;width:340px"></div></div>')
    js = (f'tl.fromTo("#bk",{{opacity:0}},{{opacity:1,duration:.4}},0);tl.fromTo("#blk",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:.6,ease:"expo.out"}},.05);'
          f'streak("#sk",.1,-40,300);{ico_in("pin", .45, .5)}wipe("#loc",.5,.6);blurIn("#dt",.8);'
          f'tl.to("#g",{{x:"+=10",duration:{d - .7},ease:"none"}},.4);out("#g",{d - .36});tl.to("#bk",{{opacity:0,duration:.35}},{d - .35})')
    return t0, d, body, js

@beat
def days():
    t30 = at("05", "I have 30 days here", 29) + .25; t15 = tl("05", F.words("05")[F.find("05", "15 days here", 30)[0]]["s"]); t7 = at("05", "one week here", 31)
    tlife = at("05", "life is just the same way", 33); t0 = t30 - .35; d = tlife + 1.4 - t0
    segs = "".join(f'<div class="a sg" style="left:{24 + i * 13.6:.1f}px;top:0;width:9px;height:28px;border-radius:3px;background:{Y}"></div>' for i in range(30))
    inner = (label("TIME LEFT HERE", 30, 26, "lb", 20) +
             f'<div class="a" style="left:26px;top:58px;display:flex;align-items:flex-end;gap:16px"><div class="ar tx" id="num" style="font-size:150px">30</div>'
             f'<div style="padding-bottom:22px"><div class="yu w" id="unit" style="font-size:58px">DAYS</div><div class="mm" id="unit2" style="font-size:15px;color:rgba(255,255,255,.6);margin-top:8px">in this city</div></div></div>'
             f'<div class="a" id="segs" style="left:4px;top:236px;width:440px;height:28px">{segs}</div>' + ico("clock", "clk", 392, 24, 40, WH, 1.6))
    body = panel(1430, 150, 460, 300, "pn", inner)
    js = (panel_in("pn", 0) + 'blurIn("#lb",.15);' + ico_in("clk", .2) + 'popIn("#num",.12,.6);blurIn("#unit",.25);blurIn("#unit2",.35);tl.fromTo(".sg",{scaleY:0},{scaleY:1,duration:.4,stagger:.012,ease:"expo.out"},.2);'
          '')
    for tt, n in ((t15 - t0, 15), (t7 - t0, 7)):
        js += (f'tl.to("#num",{{y:-40,opacity:0,filter:"blur(10px)",duration:.16,ease:"power2.in"}},{tt - .12:.3f});'
               f'tl.call(()=>{{document.querySelector("#num").textContent="{n}"}},null,{tt + .04:.3f});'
               f'tl.fromTo("#num",{{y:50,opacity:0,filter:"blur(10px)"}},{{y:0,opacity:1,filter:"blur(0px)",duration:.4,ease:"expo.out"}},{tt + .04:.3f});'
               f'tl.to(".sg:nth-child(n+{n + 1})",{{opacity:.14,duration:.35,stagger:{{each:.012,from:"end"}}}},{tt:.3f});')
    js += f'tl.call(()=>{{document.querySelector("#num").textContent="30"}},null,0.001);' + panel_out("pn", d - .36)
    return t0, d, body, js

def phone(x, y, w, h, idn, screen, extra=""):
    return (f'<div class="a" id="{idn}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:44px;background:#050505;'
            f'box-shadow:0 30px 70px rgba(0,0,0,.6),inset 0 0 0 2px rgba(255,255,255,.22),inset 0 0 0 9px #050505;{extra}">'
            f'<div class="a" id="{idn}s" style="left:10px;top:10px;width:{w - 20}px;height:{h - 20}px;border-radius:35px;overflow:hidden;background:#101010">{screen}</div>'
            f'<div class="a" style="left:{w / 2 - 38}px;top:20px;width:76px;height:20px;border-radius:12px;background:#000"></div></div>')
def phone_in(idn, t): return f'tl.fromTo("#{idn}",{{opacity:0,y:90,rotationX:18,filter:"blur(10px)"}},{{opacity:1,y:0,rotationX:0,filter:"blur(0px)",duration:.7,ease:"expo.out"}},{t:.3f});'
def chip(txt, idn, x, y, size=20, cls="yb", extra=""):
    return f'<div class="a {cls} me" id="{idn}" style="left:{x}px;top:{y}px;padding:8px 14px 7px;border-radius:8px;font-size:{size}px;white-space:nowrap;{extra}">{escape(txt)}</div>'
def side_text(lines, x, y, idp, align="left"):
    """stacked kinetic lines: (text, size, cls)"""
    h = ""; yy = y
    for k, (tx, sz, cl) in enumerate(lines):
        h += f'<div class="a {cl} sh" id="{idp}{k}" style="left:{x}px;top:{yy}px;font-size:{sz}px;white-space:nowrap;text-align:{align}">{escape(tx)}</div>'; yy += int(sz * 1.02)
    return h

def mapscreen(kind):
    """a stylised city map (roads + river) for the phone screens; kind 'g' (grey, the app that fails) or 'a' (Amap, yellow route)"""
    rd = "".join(f'<path d="{d}" stroke="#3a3a3a" stroke-width="{w}" fill="none"/>' for d, w in (
        ("M-10 120 L330 90", 10), ("M-10 300 L330 330", 12), ("M90 -10 L120 620", 9), ("M220 -10 L200 620", 11), ("M-10 470 L330 440", 8), ("M30 -10 L300 620", 5)))
    river = '<path d="M-20 380 C80 350 160 420 340 360 L340 410 C170 470 80 400 -20 430 Z" fill="#1f2a33"/>'
    return f'<svg class="a" viewBox="0 0 300 600" style="left:0;top:0;width:100%;height:100%">{river}{rd}</svg>'

@beat
def checkout():
    tb = at("05", "but we do have a checkout date", 40); tdont = at("05", "you don't have a checkout date", 37); tc1 = at("05", "you don't have a checkout date", 37) + .45
    tlife = at("05", "in life", 42); t0 = tdont - .25; d = tlife + 1.2 - t0
    card = (f'<div class="a yb" id="kc" style="left:0;top:0;width:300px;height:186px;border-radius:16px;box-shadow:0 20px 50px rgba(0,0,0,.55)">'
            f'<div class="a mm k" style="left:20px;top:20px;font-size:14px">room key</div><div class="a ar k" style="left:18px;top:122px;font-size:31px;white-space:nowrap">CHECK-OUT</div>'
            f'<div class="a" style="left:228px;top:20px;width:52px;height:40px;border-radius:7px;background:#0b0b0b;opacity:.85"></div>'
            f'<div class="a" style="left:20px;top:64px;width:120px;height:4px;background:#0b0b0b;opacity:.75"></div></div>')
    body = (scrim("left") + f'<div class="a" id="kw" style="left:70px;top:150px">{card}</div>'
            + side_text([("YOU DON'T HAVE A", 48, "yu w"), ("CHECKOUT", 84, "yu y"), ("DATE", 84, "yu y")], 52, 360, "t")
            + side_text([("but we do.", 72, "bh w")], 280, 470, "b") + side_text([("IN LIFE.", 56, "yu y")], 286, 556, "c")
            + '<div class="streak" id="sk" style="left:70px;top:430px;width:300px"></div>')
    js = (f'tl.fromTo("#kw",{{opacity:0,x:-120,rotationY:-60,filter:"blur(12px)"}},{{opacity:1,x:0,rotationY:0,filter:"blur(0px)",duration:.8,ease:"expo.out"}},0);'
          f'tl.to("#kw",{{y:-8,duration:{d - 1:.2f},ease:"sine.inOut"}},.8);'
          f'blurIn("#t0",{tdont - t0:.3f});wipe("#t1",{tc1 - t0:.3f},.6);wipe("#t2",{tc1 - t0 + .12:.3f},.6);streak("#sk",{tc1 - t0 + .1:.3f},-60,240);'
          f'blurIn("#b0",{tb - t0:.3f},.5);tl.fromTo("#kc",{{boxShadow:"0 20px 50px rgba(0,0,0,.55)"}},{{boxShadow:"0 0 60px 10px rgba(255,227,0,.55)",duration:.4,yoyo:true,repeat:1}},{tb - t0:.3f});'
          f'letters("#c0",{tlife - t0:.3f});' + "".join(f'out("#{x}",{d - .36:.3f});' for x in ("kw", "t0", "t1", "t2", "b0", "c0")) + scrim_js(d))
    return t0, d, body, js

@beat
def route():
    tw = at("06", "I'm walking to a tunnel", 19); tt = at("06", "tunnel that is going", 20); ts = at("06", "other side", 21)
    tn = at("06", "sightseeing tunnel", 26); tk = at("06", "take this tunnel", 28); t0 = tw - .3
    tend = at("06", "and it looks amazing", 30) - .15; d = tend - t0
    inner = (label("THE ROUTE", 26, 24, "lb", 20) +
             '<svg class="a" viewBox="0 0 460 330" style="left:0;top:50px;width:460px;height:330px">'
             '<defs><pattern id="gr" width="23" height="23" patternUnits="userSpaceOnUse"><path d="M23 0H0V23" fill="none" stroke="rgba(255,255,255,.06)"/></pattern></defs>'
             '<rect width="460" height="330" fill="url(#gr)"/>'
             '<path id="rv" d="M-10 150 C120 120 250 200 470 140 L470 210 C260 270 120 190 -10 222 Z" fill="#1d3b50"/>'
             '<g id="wv" stroke="rgba(120,170,200,.35)" stroke-width="2" fill="none"><path d="M10 175 q20 -8 40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0"/>'
             '<path d="M0 195 q20 -8 40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0"/></g>'
             f'<path id="rp" class="ln" pathLength="1" d="M95 92 C120 170 150 260 230 262 C310 264 340 210 360 120" stroke="{Y}" stroke-width="6" stroke-dasharray="0.02 0.018" style="filter:drop-shadow(0 0 6px rgba(255,227,0,.9))"/>'
             f'<path id="rpm" d="M95 92 C120 170 150 260 230 262 C310 264 340 210 360 120" fill="none" stroke="#000" stroke-width="9" pathLength="1" style="stroke-dasharray:1 1;stroke-dashoffset:0;opacity:0"/>'
             f'<g id="pod"><rect x="-13" y="-9" width="26" height="18" rx="7" fill="{Y}"/><circle cx="0" cy="0" r="3" fill="#0b0b0b"/></g>'
             '</svg>'
             f'<div class="a mm" id="rvl" style="left:140px;top:222px;font-size:16px;color:rgba(190,220,240,.95)">huangpu river</div>'
             + ico("pin", "p1", 74, 92, 44, Y, 2.2) + f'<div class="a yu w" id="l1" style="left:40px;top:58px;font-size:28px">THE BUND</div>'
             + ico("pin", "p2", 338, 120, 44, WH, 2.2) + f'<div class="a yu w" id="l2" style="left:322px;top:88px;font-size:28px">PUDONG</div>'
             + chip("BUND SIGHTSEEING TUNNEL", "ch", 26, 334, 22) + f'<div class="a mm w" id="ch2" style="left:30px;top:378px;font-size:15px;opacity:.8">under the river</div>')
    body = panel(1430, 130, 460, 410, "pn", inner)
    js = (panel_in("pn", 0) + 'blurIn("#lb",.12);tl.fromTo("#wv",{x:0},{x:-40,duration:%.2f,ease:"none"},0);' % d +
          f'tl.fromTo("#p1",{{opacity:0,y:-40}},{{opacity:1,y:0,duration:.5,ease:"bounce.out"}},{tw - t0 + .2:.3f});blurIn("#l1",{tw - t0 + .3:.3f});'
          f'tl.set("#rp",{{strokeDasharray:"0.02 0.018"}},0);tl.fromTo("#rpm",{{opacity:1,strokeDashoffset:0}},{{strokeDashoffset:-1,duration:{max(ts - tt, .8):.2f},ease:"power1.inOut"}},{tt - t0:.3f});'
          f'tl.fromTo("#p2",{{opacity:0,y:-40}},{{opacity:1,y:0,duration:.5,ease:"bounce.out"}},{ts - t0:.3f});blurIn("#l2",{ts - t0 + .1:.3f});blurIn("#rvl",{tt - t0:.3f});'
          f'tl.to("#p2",{{scale:1.15,duration:.45,yoyo:true,repeat:{max(int((d - (ts - t0) - .8) / .45), 1)},ease:"sine.inOut",transformOrigin:"50% 100%"}},{ts - t0 + .6:.3f});wipe("#ch",{tn - t0:.3f});blurIn("#ch2",{tn - t0 + .2:.3f});tl.set("#pod",{{opacity:0}},0);tl.to("#pod",{{opacity:1,duration:.2}},{tn - t0 + .3:.3f});'
          f'along("#rpm","#pod",{tn - t0 + .3:.3f},{max(tend - tn - 1.0, .8):.2f},"power1.inOut",true);' + panel_out("pn", d - .36))
    # the dashed route is revealed by a black mask path running off it
    body = body.replace('stroke="#000" stroke-width="9"', 'stroke="#121212" stroke-width="9"')
    return t0, d, body, js

@beat
def amap():
    tr = at("07", "regular maps don't really work here", 0); tg = at("07", "I usually use Google Maps", 3) + .7
    tno = at("07", "they don't work", 10); ta = at("07", "another application called Amaps", 13) + .9
    tgood = at("07", "Amaps really work good", 15); tgot = at("07", "you gotta use Amaps", 22)
    tub = at("07", "order Uber from A-Maps", 26) + .3; tend = at("07", "order Uber from A-Maps", 26, end=True) + 1.0
    t0 = tr - .25; d = tend - t0
    W, H = 320, 640
    screen = (f'<div class="a" id="sg" style="inset:0">{mapscreen("g")}'
              f'<div class="a" style="left:0;top:0;width:100%;height:84px;background:linear-gradient(#1a1a1a,#141414)"></div>'
              f'<div class="a me w" id="gt" style="left:22px;top:44px;font-size:20px">GOOGLE MAPS</div>'
              + ico("pin", "gp", 132, 250, 48, WH, 2) +
              f'<div class="a" id="gx" style="inset:0;background:rgba(0,0,0,.55);opacity:0"></div>'
              + ico("x", "gxi", 100, 230, 100, Y, 2.2) + f'<div class="a mm y" id="gxt" style="left:0;width:100%;text-align:center;top:350px;font-size:15px">blocked in china</div></div>'
              f'<div class="a" id="sa" style="inset:0;background:#101010;clip-path:circle(0% at 50% 60%)">{mapscreen("a")}'
              f'<div class="a yb" style="left:0;top:0;width:100%;height:84px"></div><div class="a me k" style="left:22px;top:44px;font-size:22px">AMAP</div>'
              f'<svg class="a" viewBox="0 0 300 620" style="left:0;top:0;width:300px;height:620px"><path id="ar" class="ln" pathLength="1" d="M70 520 L95 330 L210 300 L230 150" stroke="{Y}" stroke-width="8" style="stroke-dasharray:1 1"/>'
              f'<path id="arf" class="ln" pathLength="1" d="M70 520 L95 330 L210 300 L230 150" stroke="#fff" stroke-width="4" style="stroke-dasharray:.06 .94;stroke-dashoffset:1;opacity:0"/>'
              f'<g id="car"><rect x="-14" y="-10" width="28" height="20" rx="6" fill="#fff"/><rect x="-8" y="-6" width="16" height="7" rx="2" fill="#0b0b0b"/></g></svg>'
              + ico("pin", "ap1", 50, 480, 40, WH, 2.2) + ico("pin", "ap2", 210, 112, 44, Y, 2.4) +
              f'<div class="a" id="sheet" style="left:12px;right:12px;bottom:12px;height:120px;border-radius:22px;background:#0b0b0b;box-shadow:0 -6px 30px rgba(0,0,0,.6);border-top:3px solid {Y}">'
              + ico("car", "ci", 18, 24, 56, Y, 1.8) + f'<div class="a me w" style="left:88px;top:26px;font-size:21px">RIDE</div>'
              f'<div class="a mm" style="left:89px;top:58px;font-size:12px;color:rgba(255,255,255,.65)">uber · didi</div>'
              f'<div class="a yb me" id="go" style="right:16px;top:30px;padding:10px 16px;border-radius:12px;font-size:17px">ORDER</div></div></div>')
    body = (scrim("left", 900) + phone(70, 214, 304, 616, "ph", screen) +
            side_text([("REGULAR MAPS", 64, "yu w"), ("DON'T WORK HERE", 60, "yu y")], 44, 60, "h") +
            chip("AMAP", "c1", 400, 400, 46) + f'<div class="a yu w sh" id="c1b" style="left:402px;top:474px;font-size:26px">WORKS IN CHINA</div>'
            + chip("ORDER A RIDE", "c2", 400, 620, 32, "yb") + f'<div class="a yu w sh" id="c2b" style="left:402px;top:684px;font-size:26px">UBER · DIDI</div>')
    js = (phone_in("ph", 0) + 'blurIn("#h0",.1);blurIn("#h1",.25);' + ico_in("gp", .4) +
          f'blurIn("#gt",{tg - t0:.3f});tl.to("#sg",{{filter:"grayscale(1) brightness(.6)",duration:.4}},{tno - t0:.3f});tl.to("#gx",{{opacity:1,duration:.3}},{tno - t0:.3f});'
          + ico_in("gxi", tno - t0 + .05, .45) + f'blurIn("#gxt",{tno - t0 + .25:.3f});'
          f'tl.to("#arf",{{opacity:1,duration:.2}},{tgood - t0 + 1.6:.3f});tl.fromTo("#arf",{{strokeDashoffset:1}},{{strokeDashoffset:-1,duration:1.6,ease:"none",repeat:{max(int((tub - tgood - 2) / 1.6), 0)}}},{tgood - t0 + 1.6:.3f});tl.to("#arf",{{opacity:0,duration:.2}},{tub - t0:.3f});'
          f'tl.to("#ap2",{{y:-8,duration:.5,yoyo:true,repeat:{max(int((tub - tgood - 2) / .5), 1)},ease:"sine.inOut"}},{tgood - t0 + 1.9:.3f});'
          f'tl.to("#ph",{{x:-6,duration:.05,yoyo:true,repeat:5}},{tno - t0:.3f});'
          f'tl.to("#sa",{{clipPath:"circle(120% at 50% 60%)",duration:.75,ease:"expo.inOut"}},{ta - t0:.3f});out("#h0",{ta - t0:.3f});out("#h1",{ta - t0:.3f});'
          f'popIn("#c1",{ta - t0 + .25:.3f});blurIn("#c1b",{ta - t0 + .4:.3f});'
          f'tl.fromTo("#ap1",{{opacity:0,y:-50}},{{opacity:1,y:0,duration:.5,ease:"bounce.out"}},{tgood - t0:.3f});draw("#ar",{tgood - t0 + .2:.3f},1.4);'
          f'tl.fromTo("#ap2",{{opacity:0,y:-50}},{{opacity:1,y:0,duration:.5,ease:"bounce.out"}},{tgood - t0 + 1.4:.3f});'
          + "".join(ico_in(i, tgood - t0 + .1, .5) for i in ("ap1", "ap2")) +
          f'tl.fromTo("#sheet",{{y:160}},{{y:0,duration:.6,ease:"expo.out"}},{tub - t0:.3f});' + ico_in("ci", tub - t0 + .2, .5) +
          f'tl.set("#car",{{opacity:0}},0);tl.to("#car",{{opacity:1,duration:.2}},{tub - t0 + .3:.3f});along("#ar","#car",{tub - t0 + .3:.3f},{max(tend - tub - .9, .8):.2f},"power1.inOut",true);'
          f'press("#go",{tub - t0 + .5:.3f});wipe("#c2",{tub - t0 + .1:.3f});blurIn("#c2b",{tub - t0 + .3:.3f});out("#c1",{tub - t0:.3f});out("#c1b",{tub - t0:.3f});'
          + "".join(f'out("#{x}",{d - .36:.3f});' for x in ("ph", "c2", "c2b")) + scrim_js(d))
    js = js.replace('ico_in', 'ico_in')
    return t0, d, body, js

@beat
def dallas():
    ts = at("07", "from Shanghai to Dallas", 123) + .3; tdl = at("07", "to Dallas", 124) + .2; t12 = at("07", "and it's 12 hours", 126) + .4
    t0 = ts - .45; d = t12 + 1.7 - t0
    globe = (f'<svg class="a" viewBox="-160 -160 320 320" style="left:70px;top:70px;width:320px;height:320px">'
             f'<circle r="150" fill="#0b0b0b" stroke="rgba(255,227,0,.55)" stroke-width="2" style="filter:drop-shadow(0 0 14px rgba(255,227,0,.35))"/>'
             + "".join(f'<ellipse class="mer" rx="{abs(150 * math.cos(math.radians(a))):.1f}" ry="150" fill="none" stroke="rgba(255,255,255,.26)" stroke-width="1.3"/>' for a in range(0, 180, 30)) +
             "".join(f'<ellipse rx="{150 * math.cos(math.asin(y / 150)):.1f}" ry="{18 * math.cos(math.asin(y / 150)):.1f}" cy="{y}" fill="none" stroke="rgba(255,255,255,.2)" stroke-width="1.2"/>' for y in (-100, -50, 0, 50, 100)) +
             f'<path id="arc" d="M80 -40 Q0 -230 -95 -20" fill="none" stroke="{Y}" stroke-width="4" pathLength="1" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
             f'<circle id="d1" cx="80" cy="-40" r="7" fill="{Y}"/><circle id="d2" cx="-95" cy="-20" r="7" fill="#fff"/>'
             f'<g id="pl"><path d="M20 0 L-12 -13 L-6 0 L-12 13 Z" fill="#fff" style="filter:drop-shadow(0 0 8px rgba(255,255,255,.8))"/></g></svg>')
    body = (panel(1430, 120, 460, 470, "pn", label("SHANGHAI  →  DALLAS", 26, 24, "lb", 20) + globe +
                  f'<div class="a yu w" id="n1" style="left:296px;top:200px;font-size:26px">SHANGHAI</div><div class="a yu w" id="n2" style="left:24px;top:222px;font-size:26px">DALLAS</div>'
                  f'<div class="a" id="hr" style="left:26px;top:392px;display:flex;align-items:flex-end;gap:10px"><div class="ar tx" id="hh" style="font-size:72px">0</div><div class="yu w" style="font-size:40px;padding-bottom:6px">HOURS</div><div class="mm w" style="font-size:15px;padding-bottom:12px;opacity:.7">in a plane</div></div>'))
    js = (panel_in("pn", 0) + 'blurIn("#lb",.12);tl.fromTo(".mer",{rotation:0},{rotation:0},0);' +
          f'tl.fromTo("#d1",{{scale:0,transformOrigin:"50% 50%"}},{{scale:1,duration:.4,ease:"back.out(3)"}},{ts - t0:.3f});blurIn("#n1",{ts - t0:.3f});'
          f'tl.to("#arc",{{strokeDashoffset:0,duration:{max(tdl - ts, .9):.2f},ease:"power2.inOut"}},{ts - t0 + .2:.3f});'
          f'along("#arc","#pl",{ts - t0 + .2:.3f},{max(tdl - ts, .9):.2f},"power2.inOut",true);'
          f'tl.fromTo("#d2",{{scale:0,transformOrigin:"50% 50%"}},{{scale:1,duration:.4,ease:"back.out(3)"}},{tdl - t0:.3f});blurIn("#n2",{tdl - t0:.3f});'
          f'count("#hh",0,12,{t12 - t0 - .3:.3f},.8);blurIn("#hr",{t12 - t0 - .35:.3f});'
          + panel_out("pn", d - .36))
    # spin the meridians for a 3D globe feel
    for k, a in enumerate(range(0, 180, 30)):
        r0 = abs(150 * math.cos(math.radians(a))); r1 = abs(150 * math.cos(math.radians(a + 60)))
        js += 'tl.fromTo(".mer:nth-of-type(%d)",{attr:{rx:%.1f}},{attr:{rx:%.1f},duration:%.2f,ease:"none"},0);' % (k + 1, r0, r1, d)
    return t0, d, body, js

@beat
def witchcraft():
    tw = at("07", "this is witchcraft", 155) ; tww = tw + .45; t0 = tw - .1; d = 2.9
    body = (scrim("right", 760) + side_text([("THIS IS", 46, "yu w")], 1450, 196, "a") +
            f'<div class="a" id="wc" style="left:1446px;top:250px">'
            + "".join(f'<div class="a ar tx" id="w{k}" style="left:0;top:0;font-size:80px;clip-path:inset({k * 33}% 0 {100 - (k + 1) * 33.4}% 0)">WITCH-</div>' for k in range(3)) +
            f'</div><div class="a ar tx" id="wb" style="left:1446px;top:326px;font-size:80px">CRAFT?</div>'
            '<div class="streak" id="sk" style="left:1440px;top:320px;width:420px"></div>')
    js = (f'blurIn("#a0",0);' + "".join(f'tl.fromTo("#w{k}",{{x:{(-1) ** k * 60},opacity:0}},{{x:0,opacity:1,duration:.32,ease:"expo.out"}},{tww - t0 + k * .04:.3f});' for k in range(3)) +
          f'tl.fromTo("#wb",{{opacity:0,scale:1.4,filter:"blur(20px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.45,ease:"expo.out"}},{tww - t0 + .18:.3f});'
          f'streak("#sk",{tww - t0 + .1:.3f},-80,300);tl.to("#wc,#wb",{{x:"+=10",duration:{d - 1:.2f},ease:"none"}},{tww - t0 + .5:.3f});'
          + "".join(f'out("#{x}",{d - .34:.3f});' for x in ("a0", "wc", "wb")) + scrim_js(d))
    return t0, d, body, js

@beat
def getto():
    tdont = at("07", "you don't have to do things", 202); thave = tdont + .6; tget = at("07", "you get to do things", 203)
    tamz = at("07", "that's the amazing part", 204); t0 = tdont - .2; d = tamz + 1.5 - t0
    body = (scrim("left") + side_text([("YOU DON'T", 64, "yu w"), ("HAVE TO", 96, "yu w")], 50, 180, "a") +
            f'<div class="a" id="strike" style="left:46px;top:290px;width:0;height:14px;background:{Y};box-shadow:0 0 22px rgba(255,227,0,.7)"></div>'
            + side_text([("YOU", 64, "yu y")], 50, 400, "b") +
            f'<div class="a ar tx" id="gt" style="left:46px;top:462px;font-size:118px;white-space:nowrap">GET TO</div>'
            + ico("list", "il", 470, 258, 66, WH, 1.6) + ico("spark", "is", 540, 360, 72, Y, 2.2) +
            '<div class="streak" id="sk" style="left:56px;top:520px;width:380px"></div>')
    js = (f'blurIn("#a0",0);' + ico_in("il", .1) + f'blurIn("#a1",{thave - t0:.3f});'
          f'tl.to("#strike",{{width:400,duration:.35,ease:"expo.inOut"}},{tget - t0 - .25:.3f});tl.to("#a1,#a0,#il",{{opacity:.3,duration:.3}},{tget - t0:.3f});'
          f'blurIn("#b0",{tget - t0:.3f});tl.fromTo("#gt",{{opacity:0,scale:.55,filter:"blur(18px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.55,ease:"back.out(1.8)",transformOrigin:"0% 50%"}},{tget - t0 + .3:.3f});'
          f'streak("#sk",{tget - t0 + .35:.3f},-60,330);' + ico_in("is", tget - t0 + .5, .5) +
          f'tl.to("#is",{{rotation:90,duration:{d - (tget - t0) - 1:.2f},ease:"none",transformOrigin:"50% 50%"}},{tget - t0 + .6:.3f});'
          + "".join(f'out("#{x}",{d - .36:.3f});' for x in ("a0", "a1", "strike", "b0", "gt", "il", "is")) + scrim_js(d))
    return t0, d, body, js

def qr(n=21, seed=7):
    random.seed(seed); c = []
    for y in range(n):
        for x in range(n):
            fin = any(x0 <= x < x0 + 7 and y0 <= y < y0 + 7 for x0, y0 in ((0, 0), (n - 7, 0), (0, n - 7)))
            if fin:
                lx, ly = min(x, n - 1 - x) if x >= n - 7 else x, y if y < 7 else y - (n - 7)
                lx = x if x < 7 else x - (n - 7); on = lx in (0, 6) or ly in (0, 6) or (2 <= lx <= 4 and 2 <= ly <= 4)
            else: on = random.random() < .48
            if on: c.append(f'<rect x="{x}" y="{y}" width="1.02" height="1.02"/>')
    return f'<svg viewBox="0 0 {n} {n}" style="width:100%;height:100%" fill="#0b0b0b">{"".join(c)}</svg>'

def appbar(title):
    return (f'<div class="a" style="left:0;top:0;width:100%;height:96px;background:#0b0b0b;border-bottom:3px solid {Y}"></div>'
            f'<div class="a me y" style="left:24px;top:50px;font-size:22px">{escape(title)}</div>')

@beat
def alipay1():
    ta = at("08", "you get to Alipay", 40) + .5; tq = at("08", "scan this QR code", 44); t5 = at("08", "he say five", 47) + .35
    tp = at("08", "five pay", 48) + .3; tc = at("08", "security code", 52); tty = at("08", "thank you", 59)
    t0 = ta - .3; d = tty + 1.0 - t0
    W, H = 300, 600
    screen = (appbar("ALIPAY") +
              f'<div class="a" id="s1" style="inset:0"><div class="a" id="qr" style="left:50px;top:150px;width:180px;height:180px;padding:10px;background:#fff;border-radius:12px">{qr()}</div>'
              + "".join(f'<div class="a" style="left:{x}px;top:{y}px;width:34px;height:34px;border-color:{Y};border-style:solid;border-width:{b}"></div>'
                        for x, y, b in ((34, 134, "4px 0 0 4px"), (212, 134, "4px 4px 0 0"), (34, 312, "0 0 4px 4px"), (212, 312, "0 4px 4px 0"))) +
              f'<div class="a" id="scan" style="left:44px;top:150px;width:192px;height:4px;background:{Y};box-shadow:0 0 18px 4px rgba(255,227,0,.7)"></div>'
              f'<div class="a mm w" style="left:0;width:100%;text-align:center;top:372px;font-size:13px;opacity:.7">scan to pay</div></div>'
              f'<div class="a" id="s2" style="inset:0;opacity:0"><div class="a mm w" style="left:0;width:100%;text-align:center;top:140px;font-size:14px;opacity:.7">amount</div>'
              f'<div class="a ar tx" id="amt" style="left:0;width:100%;text-align:center;top:170px;font-size:96px">¥5</div>'
              f'<div class="a yb me" id="pay" style="left:40px;width:200px;top:330px;height:58px;line-height:60px;text-align:center;border-radius:16px;font-size:24px">PAY</div></div>'
              f'<div class="a" id="s3" style="inset:0;opacity:0"><div class="a mm w" style="left:0;width:100%;text-align:center;top:160px;font-size:14px;opacity:.7">security code</div>'
              + "".join(f'<div class="a dot" style="left:{52 + i * 30}px;top:210px;width:18px;height:18px;border-radius:50%;border:2px solid #fff"></div>' for i in range(6)) + '</div>'
              f'<div class="a" id="s4" style="inset:0;opacity:0"><svg class="a" viewBox="0 0 24 24" style="left:70px;top:150px;width:140px;height:140px">'
              f'<circle cx="12" cy="12" r="10.5" fill="{Y}"/><path id="ck" class="ln" pathLength="1" d="M6.8 12.4l3.4 3.4 7-7.2" stroke="#0b0b0b" stroke-width="2.4" style="stroke-dasharray:1 1;stroke-dashoffset:1"/></svg>'
              f'<div class="a ar w" style="left:0;width:100%;text-align:center;top:318px;font-size:44px">PAID</div></div>')
    body = phone(1500, 130, W, H, "ph", screen) + chip("PAY WITH ALIPAY", "lbl", 1380, 50, 34)
    js = ('tl.set("#ph",{scale:1.14,transformOrigin:"100% 0%"},0);' + phone_in("ph", 0) + 'wipe("#lbl",.2);' +
          f'tl.fromTo("#scan",{{y:0}},{{y:176,duration:.9,ease:"sine.inOut",yoyo:true,repeat:{max(int((t5 - tq) / .9), 1)}}},{tq - t0:.3f});'
          f'tl.fromTo("#qr",{{scale:.85,opacity:.4}},{{scale:1,opacity:1,duration:.4,ease:"back.out(2)"}},{tq - t0:.3f});'
          f'tl.to("#s1",{{opacity:0,x:-40,duration:.25}},{t5 - t0 - .1:.3f});tl.fromTo("#s2",{{opacity:0,x:40}},{{opacity:1,x:0,duration:.35,ease:"expo.out"}},{t5 - t0:.3f});'
          f'popIn("#amt",{t5 - t0 + .05:.3f});press("#pay",{tp - t0:.3f});'
          f'tl.to("#s2",{{opacity:0,x:-40,duration:.25}},{tp - t0 + .45:.3f});tl.fromTo("#s3",{{opacity:0,x:40}},{{opacity:1,x:0,duration:.35,ease:"expo.out"}},{tp - t0 + .55:.3f});'
          f'tl.to(".dot",{{backgroundColor:"{Y}",borderColor:"{Y}",duration:.12,stagger:.14}},{tc - t0:.3f});'
          f'tl.to("#s3",{{opacity:0,duration:.25}},{tty - t0 - .4:.3f});tl.fromTo("#s4",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:.45,ease:"back.out(2)"}},{tty - t0 - .3:.3f});'
          f'tl.to("#ck",{{strokeDashoffset:0,duration:.4,ease:"power2.out"}},{tty - t0 - .15:.3f});' + "".join(f'out("#{x}",{d - .36:.3f});' for x in ("ph", "lbl")))
    return t0, d, body, js

@beat
def alipay2():
    tcard = at("08", "credit card into Alipay", 66) - .6; tin = at("08", "into Alipay", 67); t2 = at("08", "two-step verification", 70)
    tcode = at("08", "send you a code", 71); tid = at("08", "put your ID", 75) + .2; tpic = tl("08", 83.0) or (tid + 2.3)
    t0 = at("08", "the only thing you have to do", 62) + .3; tend = tl("08", 84.0) or (tpic + 1.2); d = tend + .4 - t0
    W, H = 300, 600
    cardh = (f'<div class="a yb" id="cc" style="left:40px;top:150px;width:220px;height:138px;border-radius:14px;box-shadow:0 14px 30px rgba(0,0,0,.5)">'
             f'<div class="a" style="left:18px;top:42px;width:38px;height:28px;border-radius:6px;background:#0b0b0b;opacity:.8"></div>'
             f'<div class="a me k" style="left:18px;top:98px;font-size:15px;letter-spacing:.12em">•••• 4821</div><div class="a mm k" style="left:18px;top:16px;font-size:11px">credit card</div></div>')
    screen = (appbar("ALIPAY") +
              f'<div class="a" id="s1" style="inset:0"><div class="a mm w" style="left:0;width:100%;text-align:center;top:118px;font-size:13px;opacity:.7">add a foreign card</div>{cardh}'
              f'<div class="a yu y" id="ok1" style="left:0;width:100%;text-align:center;top:320px;font-size:28px;opacity:0">CARD LINKED</div></div>'
              f'<div class="a" id="s2" style="inset:0;opacity:0">' + ico("shield", "sd", 100, 130, 100, Y, 1.8) +
              f'<div class="a yu w" style="left:0;width:100%;text-align:center;top:250px;font-size:26px">2-STEP</div><div class="a mm w" style="left:0;width:100%;text-align:center;top:284px;font-size:12px;opacity:.7">verification</div>'
              f'<div class="a" id="sms" style="left:30px;top:330px;width:220px;height:84px;border-radius:16px;background:#1d1d1d;border:1px solid rgba(255,255,255,.12)">'
              f'<div class="a mm" style="left:16px;top:12px;font-size:11px;color:rgba(255,255,255,.6)">code</div>'
              + "".join(f'<div class="a ar w cd" style="left:{16 + i * 33}px;top:30px;font-size:38px;opacity:0">{c}</div>' for i, c in enumerate("482913")) + '</div></div>'
              f'<div class="a" id="s3" style="inset:0;opacity:0">' + ico("id", "idc", 60, 140, 160, WH, 1.4) +
              "".join(f'<div class="a" style="left:{x}px;top:{y}px;width:30px;height:30px;border-color:{Y};border-style:solid;border-width:{b}"></div>'
                      for x, y, b in ((40, 140, "4px 0 0 4px"), (210, 140, "4px 4px 0 0"), (40, 290, "0 0 4px 4px"), (210, 290, "0 4px 4px 0"))) +
              f'<div class="a yu w" style="left:0;width:100%;text-align:center;top:350px;font-size:26px">PHOTO OF YOUR ID</div>'
              f'<div class="a" id="fl" style="inset:0;background:#fff;opacity:0"></div></div>')
    body = phone(1500, 130, W, H, "ph", screen) + chip("SET UP ALIPAY", "lbl", 1420, 50, 34)
    js = ('tl.set("#ph",{scale:1.14,transformOrigin:"100% 0%"},0);' + phone_in("ph", 0) + 'wipe("#lbl",.2);' +
          f'tl.fromTo("#cc",{{x:-360,rotation:-8,opacity:0}},{{x:0,rotation:0,opacity:1,duration:.7,ease:"expo.out"}},{tcard - t0:.3f});'
          f'tl.to("#cc",{{scale:.86,y:-10,duration:.4,ease:"power2.inOut"}},{tin - t0:.3f});blurIn("#ok1",{tin - t0 + .2:.3f});'
          f'tl.to("#s1",{{opacity:0,x:-40,duration:.25}},{t2 - t0 - .15:.3f});tl.fromTo("#s2",{{opacity:0,x:40}},{{opacity:1,x:0,duration:.35,ease:"expo.out"}},{t2 - t0:.3f});'
          + ico_in("sd", t2 - t0 + .05, .6) +
          f'tl.fromTo("#sms",{{y:40,opacity:0}},{{y:0,opacity:1,duration:.4,ease:"expo.out"}},{tcode - t0:.3f});'
          f'tl.fromTo(".cd",{{opacity:0,y:12}},{{opacity:1,y:0,duration:.18,stagger:.12}},{tcode - t0 + .3:.3f});'
          f'tl.to("#s2",{{opacity:0,x:-40,duration:.25}},{tid - t0 - .15:.3f});tl.fromTo("#s3",{{opacity:0,x:40}},{{opacity:1,x:0,duration:.35,ease:"expo.out"}},{tid - t0:.3f});'
          + ico_in("idc", tid - t0 + .05, .7) +
          f'tl.fromTo("#fl",{{opacity:0}},{{opacity:.9,duration:.06,yoyo:true,repeat:1}},{tpic - t0:.3f});'
          + "".join(f'out("#{x}",{d - .36:.3f});' for x in ("ph", "lbl")))
    return t0, d, body, js

@beat
def fee3():
    t3 = at("08", "three percent", 93); tnb = at("08", "not that bad", 94); t0 = t3 - .55; d = tnb + 1.6 - t0
    inner = (label("FOREIGN CARD FEE", 26, 24, "lb", 20) + ico("card", "ic", 26, 72, 90, WH, 1.5) +
             f'<div class="a" id="pr" style="left:150px;top:56px;display:flex;align-items:flex-end;gap:6px"><div class="ar tx" id="pc" style="font-size:120px">0</div><div class="ar y" style="font-size:70px;padding-bottom:12px">%</div></div>'
             f'<div class="a bh w" id="nb" style="left:28px;top:200px;font-size:40px">not that bad.</div>')
    body = panel(1430, 160, 460, 270, "pn", inner)
    js = (panel_in("pn", 0) + 'blurIn("#lb",.12);' + ico_in("ic", .15) + f'count("#pc",0,3,{t3 - t0:.3f},.6);popIn("#pr",{t3 - t0 - .15:.3f});'
          f'blurIn("#nb",{tnb - t0:.3f},.5);' + panel_out("pn", d - .36))
    return t0, d, body, js

@beat
def tip():
    ttip = at("08", "the only tip that i can give you", 119) + .6; tbel = at("08", "anything below 200 yuan", 129); tab = at("08", "anything above 200 yuan", 131)
    tfee = at("08", "they charge you a fee so", 132); tsp = at("08", "split the payments", 134); tno = at("08", "you don't have to pay the fee", 136)
    tday = at("08", "this is the tip of the day", 138); t0 = ttip - .3; d = tday + 1.5 - t0
    base = 330; line = 200   # bar baseline y and the 200-yuan line y, inside the panel
    inner = (f'<div class="a yb" id="hd" style="left:24px;top:28px;padding:9px 16px 6px;border-radius:6px"><span class="yu" style="font-size:44px">TIP OF THE DAY</span></div>'
             f'<div class="a" id="ln" style="left:24px;top:{line}px;width:410px;height:0;border-top:3px dashed {Y}"></div>'
             f'<div class="a ar y" id="lt" style="left:330px;top:{line - 44}px;font-size:34px">¥200</div>'
             f'<div class="a" style="left:24px;top:{base}px;width:410px;height:2px;background:rgba(255,255,255,.35)"></div>'
             f'<div class="a bar" id="b1" style="left:50px;top:{base - 100}px;width:70px;height:100px;background:#fff;border-radius:8px 8px 0 0;transform-origin:50% 100%"></div>'
             f'<div class="a bar" id="b2" style="left:170px;top:{base - 200}px;width:70px;height:200px;background:{Y};border-radius:8px 8px 0 0;transform-origin:50% 100%"></div>'
             f'<div class="a bar" id="b3" style="left:260px;top:{base - 100}px;width:70px;height:100px;background:{Y};border-radius:8px 8px 0 0;transform-origin:50% 100%;opacity:0"></div>'
             + chip("NO FEE", "n1", 30, base + 14, 20, "yb") + chip("FEE", "f1", 172, 86, 22, "", f"background:#fff;color:{K}") + chip("NO FEE", "n2", 196, base + 14, 20, "yb")
             + f'<div class="a yu w" id="sp" style="left:352px;top:{base - 78}px;font-size:26px;opacity:0">SPLIT<br>IT</div>')
    body = panel(1430, 120, 460, 400, "pn", inner)
    js = (panel_in("pn", 0) + f'wipe("#hd",.15);tl.fromTo("#ln",{{width:0}},{{width:410,duration:.5,ease:"expo.out"}},{tbel - t0 - .3:.3f});popIn("#lt",{tbel - t0:.3f});'
          f'tl.fromTo("#b1",{{scaleY:0}},{{scaleY:1,duration:.5,ease:"back.out(1.6)"}},{tbel - t0 + .2:.3f});popIn("#n1",{tbel - t0 + .7:.3f});'
          f'tl.fromTo("#b2",{{scaleY:0}},{{scaleY:1,duration:.6,ease:"back.out(1.4)"}},{tab - t0 + .2:.3f});popIn("#f1",{tfee - t0:.3f});'
          f'tl.to("#b2",{{scaleY:.5,duration:.5,ease:"expo.inOut"}},{tsp - t0:.3f});tl.to("#f1",{{opacity:0,duration:.2}},{tsp - t0:.3f});'
          f'tl.fromTo("#b3",{{opacity:0,x:-90}},{{opacity:1,x:0,duration:.5,ease:"expo.out"}},{tsp - t0 + .1:.3f});blurIn("#sp",{tsp - t0 + .2:.3f});'
          f'popIn("#n2",{tno - t0:.3f});tl.fromTo("#hd",{{boxShadow:"0 0 0 rgba(255,227,0,0)"}},{{boxShadow:"0 0 40px 8px rgba(255,227,0,.6)",duration:.35,yoyo:true,repeat:1}},{tday - t0:.3f});'
          + panel_out("pn", d - .36))
    return t0, d, body, js

def stamp_beat(c, phrase, after, big, sub, icon, pad=0.0, dur=3.6, x=60, y=58):
    t = at(c, phrase, after) + pad; t0 = t - .1
    body = stamp(big, sub, icon, x, y)
    js = ('tl.to("#bk",{opacity:1,duration:.35},0);popIn("#disc",0,.45);' + ico_in("ic", .1, .5) + 'tl.fromTo("#blk",{clipPath:"inset(0 100% 0 0)"},{clipPath:"inset(0 0% 0 0)",duration:.55,ease:"expo.out"},.12);'
          'streak("#sk",.16,-40,240);wipe("#sub",.4,.5);' + f'tl.to("#st",{{x:6,duration:{dur - .6:.2f},ease:"none"}},.3);out("#st",{dur - .36:.3f});tl.to("#bk",{{opacity:0,duration:.35}},{dur - .35:.3f});')
    return t0, dur, body, js

@beat
def entrance(): return stamp_beat("09", "the entrance", 5, "BUND SIGHTSEEING TUNNEL", "the entrance", "tunnel", .1, 3.8)
@beat
def pudong(): return stamp_beat("13", "we just crossed the tunnel", 0, "PUDONG", "the other side", "pin", .2, 3.8)
@beat
def night(): return stamp_beat("01", "and a beautiful night", 3, "LAST NIGHT", "shanghai · china", "moon", .3, 4.2)
@beat
def honest(): return stamp_beat("04", "what's been the negatives", 10, "THE HONEST PART", "the negatives", "list", -.1, 3.4)

@beat
def price():
    t50 = at("10", "only 50 yuan to go", 2) + .15; t7 = at("10", "Seven dollars to go in one way", 6); tone = at("10", "one way", 9)
    t0 = t50 - .45; d = tone + 1.4 - t0
    tick = (f'<div class="a" id="tk" style="left:1430px;top:170px;width:450px;height:250px">'
            f'<div class="a yb" id="ta" style="left:0;top:0;width:300px;height:250px;border-radius:18px 0 0 18px;box-shadow:0 22px 50px rgba(0,0,0,.55)">'
            f'<div class="a mm k" style="left:24px;top:24px;font-size:14px">sightseeing tunnel</div>'
            f'<div class="a ar" id="pr" style="left:20px;top:64px;font-size:118px;color:#0b0b0b">¥0</div>'
            f'<div class="a me k" id="ow" style="left:24px;top:192px;font-size:22px;opacity:0">ONE WAY →</div></div>'
            f'<div class="a" style="left:298px;top:12px;height:226px;border-left:4px dashed rgba(11,11,11,.55)"></div>'
            f'<div class="a" id="tb" style="left:302px;top:0;width:148px;height:250px;border-radius:0 18px 18px 0;background:#0b0b0b url(tex/paper_k.jpg) center/1920px 1080px;box-shadow:0 22px 50px rgba(0,0,0,.55)">'
            + ico("ticket", "tci", 34, 36, 80, Y, 1.6) + f'<div class="a ar w" id="usd" style="left:18px;top:150px;font-size:44px;opacity:0">≈$7</div></div></div>'
            '<div class="streak" id="sk" style="left:1440px;top:260px;width:300px"></div>')
    js = (f'tl.fromTo("#ta",{{x:-120,opacity:0,rotationY:-40}},{{x:0,opacity:1,rotationY:0,duration:.6,ease:"expo.out"}},0);'
          f'tl.fromTo("#tb",{{x:120,opacity:0}},{{x:0,opacity:1,duration:.6,ease:"expo.out"}},.08);' + ico_in("tci", .3) +
          f'count("#pr",0,51,{t50 - t0 - .2:.3f},.7,"¥");streak("#sk",{t50 - t0:.3f},-40,260);'
          f'tl.fromTo("#usd",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.45,ease:"back.out(2)"}},{t7 - t0:.3f});'
          f'tl.fromTo("#ow",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:.4,ease:"expo.out"}},{tone - t0:.3f});'
          f'tl.to("#tk",{{y:-8,duration:{d - .8:.2f},ease:"sine.inOut"}},.6);out("#tk",{d - .36:.3f});')
    return t0, d, body if False else tick, js

@beat
def bestfriend():
    tb = at("12", "your own best friend", 81); tn = at("12", "you don't need anybody else", 83); t0 = tb - .3; d = at("12", "rely on anybody else", 84, end=True) + .5 - t0
    body = (scrim("left") + side_text([("BE YOUR OWN", 58, "yu w")], 50, 196, "a") +
            f'<div class="a ar tx" id="b1" style="left:46px;top:262px;font-size:118px">BEST</div><div class="a ar tx" id="b2" style="left:46px;top:374px;font-size:118px">FRIEND</div>'
            + ico("heart", "ht", 420, 186, 76, Y, 2) + side_text([("you don't need anybody else.", 42, "bh w")], 52, 506, "c")
            + '<div class="streak" id="sk" style="left:56px;top:360px;width:380px"></div>')
    js = (f'blurIn("#a0",0);tl.fromTo("#b1",{{opacity:0,y:40,filter:"blur(16px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.5,ease:"expo.out"}},{.28 + .2:.3f});'
          f'tl.fromTo("#b2",{{opacity:0,y:40,filter:"blur(16px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.5,ease:"expo.out"}},{.28 + .45:.3f});streak("#sk",.7,-60,330);'
          + ico_in("ht", .6, .7) + f'tl.to("#ht",{{scale:1.12,duration:.35,yoyo:true,repeat:3,ease:"sine.inOut",transformOrigin:"50% 50%"}},1.3);'
          f'blurIn("#c0",{tn - t0:.3f});' + "".join(f'out("#{x}",{d - .36:.3f});' for x in ("a0", "b1", "b2", "ht", "c0")) + scrim_js(d))
    return t0, d, body, js

@beat
def list24():
    tt = at("13", "just coming here to the tower", 37) + .7; tsk = at("13", "going to the skyline", 39) + .5; tg = at("13", "going to the garden", 42) + .4
    t1 = at("13", "in one day", 45); t24 = at("13", "if you have 24 hours", 47) + .3; tend = at("13", "highly recommend doing this", 49, end=True) + .5
    t0 = tt - .5; d = tend - t0
    items = [("tower", "ORIENTAL PEARL TOWER"), ("skyline", "THE SKYLINE"), ("garden", "YUYUAN GARDEN")]
    rows = "".join(f'<div class="a" id="r{k}" style="left:26px;top:{96 + k * 82}px;width:410px;height:66px">' + ico(ic, f"i{k}", 0, 6, 52, WH, 1.5) +
                   f'<div class="a yu w" style="left:70px;top:19px;font-size:24px;white-space:nowrap">{tx}</div>'
                   f'<svg class="a" viewBox="0 0 24 24" style="left:376px;top:16px;width:34px;height:34px"><circle cx="12" cy="12" r="11" fill="{Y}" id="cc{k}" style="transform-origin:12px 12px"/>'
                   f'<path class="ln" id="ck{k}" pathLength="1" d="M7 12.4l3.2 3.2 6.6-6.8" stroke="#0b0b0b" stroke-width="2.6" style="stroke-dasharray:1 1;stroke-dashoffset:1"/></svg></div>'
                   for k, (ic, tx) in enumerate(items))
    inner = (f'<div class="a" style="left:26px;top:26px;display:flex;align-items:flex-end;gap:10px"><div class="ar tx" id="h24" style="font-size:52px">24H</div><div class="yu w" style="font-size:24px;padding-bottom:8px">IN SHANGHAI</div></div>'
             + rows + chip("ALL IN ONE DAY", "od", 26, 352, 18))
    body = panel(1430, 130, 460, 410, "pn", inner)
    js = panel_in("pn", 0) + 'popIn("#h24",.15);'
    for k, tk in enumerate((tt, tsk, tg)):
        js += (f'tl.fromTo("#r{k}",{{opacity:0,x:40}},{{opacity:1,x:0,duration:.45,ease:"expo.out"}},{max(tk - t0 - .35, .3 + k * .15):.3f});' + ico_in(f"i{k}", max(tk - t0 - .3, .35 + k * .15), .6) +
               f'tl.fromTo("#cc{k}",{{scale:0}},{{scale:1,duration:.35,ease:"back.out(3)"}},{tk - t0:.3f});tl.to("#ck{k}",{{strokeDashoffset:0,duration:.3}},{tk - t0 + .1:.3f});')
    js += (f'wipe("#od",{t1 - t0:.3f});tl.fromTo("#h24",{{scale:1}},{{scale:1.25,duration:.25,yoyo:true,repeat:1,transformOrigin:"0% 100%"}},{t24 - t0:.3f});' + panel_out("pn", d - .36))
    return t0, d, body, js

@beat
def cta():
    tq = at("04", "if you guys have any questions about China", 221) + .9; tt = at("04", "tell you my experience", 223); tend = at("04", "experience in China", 224, end=True) + 1.2
    t0 = tq - .5; d = tend - t0
    body = (f'<div class="a" id="cm" style="left:380px;top:40px;width:600px;height:86px;border-radius:43px;background:#0b0b0b url(tex/paper_k.jpg) center/1920px 1080px;box-shadow:0 18px 40px rgba(0,0,0,.5);border:2px solid {Y}">'
            + ico("comment", "ic", 26, 18, 50, Y, 1.8) + f'<div class="a yu w" style="left:92px;top:26px;font-size:36px;white-space:nowrap">ASK ME IN THE COMMENTS</div></div>'
            f'<div class="a yb" id="sb" style="left:1010px;top:43px;width:400px;height:80px;border-radius:40px;box-shadow:0 18px 40px rgba(0,0,0,.5)">'
            f'<div class="a ar k" style="left:0;width:100%;text-align:center;top:20px;font-size:40px">SUBSCRIBE</div></div>'
            f'<svg class="a" id="cur" viewBox="0 0 24 24" style="left:1340px;top:92px;width:54px;height:54px"><path d="M5 3l14 8-6 1.6L10 19z" fill="#fff" stroke="#0b0b0b" stroke-width="1.4"/></svg>')
    js = (f'tl.fromTo("#cm",{{opacity:0,y:-30,scale:.9,filter:"blur(10px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:.6,ease:"expo.out"}},0);' + ico_in("ic", .2) +
          f'tl.fromTo("#sb",{{opacity:0,y:-20,scale:.85}},{{opacity:1,y:0,scale:1,duration:.55,ease:"back.out(2)"}},{tt - t0 - .5:.3f});'
          f'tl.fromTo("#cur",{{opacity:0,x:180,y:-10}},{{opacity:1,x:0,y:0,duration:.6,ease:"power3.out"}},{tt - t0:.3f});'
          f'press("#sb",{tt - t0 + .62:.3f});tl.to("#cur",{{scale:.85,duration:.08,yoyo:true,repeat:1}},{tt - t0 + .62:.3f});'
          f'tl.to("#sb",{{backgroundColor:"#0b0b0b",duration:.01}},{tt - t0 + .7:.3f});'
          + "".join(f'out("#{x}",{d - .36:.3f});' for x in ("cm", "sb", "cur")))
    return t0, d, body, js


# revision (coordinator 2026-11-16): bigger explainers in the outer thirds. (scale, origin x, origin y) in 1080 space;
# right-side panels grow from their right/top corner into x 1300-1880, left-side ones from x 40
# PROJECT: per-beat scale + growth origin (keys = beat names)
SCALE = {"days": (1.26, 1880, 150), "route": (1.26, 1880, 118), "dallas": (1.22, 1880, 100), "fee3": (1.3, 1880, 160), "tip": (1.24, 1880, 100),
         "list24": (1.24, 1880, 112), "price": (1.29, 1880, 140), "name": (1.12, 40, 640), "entrance": (1.14, 40, 70), "pudong": (1.14, 40, 70),
         "night": (1.14, 40, 70), "honest": (1.14, 40, 70), "cta": (1.1, 960, 40), "witchcraft": (1.18, 1880, 200)}

def build(names):
    os.makedirs(ROOT, exist_ok=True); man = {}
    if os.path.exists(f"{ROOT}/manifest.json"): man = {m["name"]: m for m in json.load(open(f"{ROOT}/manifest.json"))}
    for nm in names:
        t0, d, body, js = BEATS[nm]()
        p = f"{ROOT}/{nm}"; os.makedirs(p, exist_ok=True)
        for sub, src in (("fonts", LIB_FONTS), ("tex", LIB_TEX)):
            if not os.path.exists(f"{p}/{sub}"): shutil.copytree(src, f"{p}/{sub}")
        sc, ox, oy = SCALE.get(nm, (1.0, 960, 540))
        body = f'<div class="fs" id="wrap">{body}</div>'
        idle = (f'tl.set("#wrap",{{scale:{sc},transformOrigin:"{ox}px {oy}px"}},0);'
                f'tl.fromTo("#wrap",{{y:7}},{{y:-7,duration:{d:.2f},ease:"sine.inOut"}},0);'
                f'document.querySelectorAll(".yb").forEach((el,i)=>{{const w=document.createElement("div");w.className="sw";el.appendChild(w);'
                f'tl.fromTo(w,{{xPercent:-120}},{{xPercent:420,duration:.85,ease:"power2.inOut",repeat:{max(int((d - 1.2) / 2.6), 0)},repeatDelay:1.75}},.55+i*.12)}});')
        open(f"{p}/index.html", "w").write(page(body, idle + js, d))
        man[nm] = dict(name=nm, file=f"{ROOT}/{nm}.mov", t0=round(t0, 3), dur=round(d, 3), frames=int(round(d * 30)))
        print(f"built {nm:12s} t0 {t0:8.2f} dur {d:5.2f}")
    json.dump(sorted(man.values(), key=lambda m: m["t0"]), open(f"{ROOT}/manifest.json", "w"), indent=1)

def render(nm):
    p = os.path.abspath(f"{ROOT}/{nm}")
    r = subprocess.run(f'cd "{p}" && npx --yes hyperframes render --format mov --resolution 4k --fps 30 --quiet -o ../{nm}.mov', shell=True, capture_output=True, text=True)
    print("render", nm, r.returncode, (r.stdout + r.stderr)[-400:] if r.returncode else "", flush=True)

if __name__ == "__main__":
    names = list(BEATS)
    if "--only" in sys.argv: names = sys.argv[sys.argv.index("--only") + 1].split(",")
    build(names)
    if "--render" in sys.argv:
        for nm in names: render(nm)

def sheet(nm, bg="full/mg2/qa/bg_07.png", n=8):
    """n frames of the beat over a full-body frame of Dan, with the caption band marked"""
    m = next(x for x in json.load(open(f"{ROOT}/manifest.json")) if x["name"] == nm); d = m["dur"]
    ts = [round(d * (k + .5) / n, 2) for k in range(n)]; os.makedirs(f"{ROOT}/qa", exist_ok=True); fr = []
    for k, t in enumerate(ts):
        o = f"{ROOT}/qa/_{nm}_{k}.jpg"; fr.append(o)
        subprocess.run([proj.ffmpeg, "-v", "error", "-y", "-loop", "1", "-i", bg, "-ss", f"{t}", "-i", m["file"], "-filter_complex",
                        f"[0:v]scale=960:540,setsar=1[b];[1:v]setpts=PTS-STARTPTS,scale=960:540,format=rgba[o];[b][o]overlay=0:0:shortest=1,drawbox=x=0:y=425:w=960:h=78:color=red@0.25:t=fill,"
                        f"drawtext=fontfile=/System/Library/Fonts/Helvetica.ttc:text='{nm} {t}s':x=8:y=8:fontsize=20:fontcolor=white:box=1:boxcolor=black",
                        "-frames:v", "1", o], check=True)
    cols = 4; rows = (n + cols - 1) // cols
    subprocess.run([proj.ffmpeg, "-v", "error", "-y"] + sum([["-i", f] for f in fr], []) +
                   ["-filter_complex", "".join(f"[{i}:v]" for i in range(n)) + f"xstack=inputs={n}:layout=" +
                    "|".join(f"{(i % cols) * 960}_{(i // cols) * 540}" for i in range(n)), f"{ROOT}/qa/{nm}_sheet.jpg"], check=True)
    for f in fr: os.remove(f)
    return f"{ROOT}/qa/{nm}_sheet.jpg"

def contact(out=f"{ROOT}/qa/ALL_contact.jpg"):
    """one frame of every beat (at 65 % of its length) over a representative frame, 5 x 4"""
    M = json.load(open(f"{ROOT}/manifest.json")); fr = []
    BG = {"alipay1": "bg_08", "alipay2": "bg_08", "fee3": "bg_08", "tip": "bg_08", "cta": "bg_04w", "honest": "bg_04w", "night": "bg_04w"}
    for m in M:
        o = f"{ROOT}/qa/_c_{m['name']}.jpg"; fr.append(o)
        subprocess.run([proj.ffmpeg, "-v", "error", "-y", "-loop", "1", "-i", f"{ROOT}/qa/{BG.get(m['name'], 'bg_07')}.png", "-ss", f"{m['dur'] * .65:.2f}", "-i", m["file"],
                        "-filter_complex", f"[0:v]scale=768:432,setsar=1[b];[1:v]setpts=PTS-STARTPTS,scale=768:432,format=rgba[o];[b][o]overlay=0:0:shortest=1,"
                        f"drawtext=fontfile=/System/Library/Fonts/Helvetica.ttc:text='{m['name']} @{m['t0']:.1f}s':x=6:y=6:fontsize=18:fontcolor=white:box=1:boxcolor=black", "-frames:v", "1", o], check=True)
    n = len(fr); cols = 5
    subprocess.run([proj.ffmpeg, "-v", "error", "-y"] + sum([["-i", f] for f in fr], []) + ["-filter_complex", "".join(f"[{i}:v]" for i in range(n)) +
                   f"xstack=inputs={n}:layout=" + "|".join(f"{(i % cols) * 768}_{(i // cols) * 432}" for i in range(n)) + ":fill=black", out], check=True)
    for f in fr: os.remove(f)
    return out
