"""(copied from tools/cinematic/mg_build.py for the masterpiece template; renders with `npx --yes hyperframes`, needs node)
Motion-graphic beats as HyperFrames compositions, one folder per beat under mg/<id>/ (index.html + shared fonts/tex). Palette yellow / white / black on print textures.
Types: poster (giant word behind the cut-out monks), silhouette, arc (words round a head), chips, map (cinematic list), wave, stack, bar, calendar, spiral, q, title, tags.
usage: mg_build.py spec.json [--render id,id,...|--render all]"""
import json, math, os, shutil, subprocess, sys
from html import escape
from PIL import ImageFont
Y = "#FFE300"; W_ = "#FFFFFF"; K = "#0B0B0A"
FONTS = "mg/fonts"; BM = f"{FONTS}/BodoniModaVF.ttf"; BH = f"{FONTS}/BodoniHBoldItalic.ttf"; YU = f"{FONTS}/YUHelveticaBold.ttf"; ME = f"{FONTS}/Metropolis-ExtraBold.otf"
def bm(size):
    f = ImageFont.truetype(BM, size); f.set_variation_by_axes([96, 900]); return f
def fit(word, width, height, maxF=900):
    f = bm(200); w = f.getlength(word); b = f.getbbox("H"); cap = (b[3] - b[1]) / 200
    F = min(maxF, 200 * width / w); sy = height / (F * cap); a, d = bm(int(F)).getmetrics(); return F, sy, a
BASE = f"""@font-face{{font-family:BMod;src:url(fonts/BodoniModaVF.ttf);font-weight:400 900}}
@font-face{{font-family:BH;src:url(fonts/BodoniHBoldItalic.ttf)}}@font-face{{font-family:BI;src:url(fonts/Bodoni72BookItalic.ttf)}}
@font-face{{font-family:YU;src:url(fonts/YUHelveticaBold.ttf)}}@font-face{{font-family:Me;src:url(fonts/Metropolis-ExtraBold.otf)}}@font-face{{font-family:MeM;src:url(fonts/Metropolis-Medium.otf)}}
html,body{{margin:0;background:transparent}}#root{{position:relative;width:1920px;height:1080px;overflow:hidden}}.a{{position:absolute}}.fs{{position:absolute;left:0;top:0;width:1920px;height:1080px}}
.ink{{-webkit-mask-image:url(tex/ink.png);-webkit-mask-size:1920px 1080px;mask-image:url(tex/ink.png);mask-size:1920px 1080px}}
.g{{font-family:BMod;font-variation-settings:"opsz" 96,"wght" 900;font-weight:900;white-space:nowrap;text-align:center;left:0;width:1920px;line-height:normal}}
.yu{{font-family:YU;letter-spacing:-.045em}}.bh{{font-family:BH;letter-spacing:-.04em}}.bi{{font-family:BI;letter-spacing:-.02em}}.me{{font-family:Me;letter-spacing:-.035em}}.mm{{font-family:MeM}}
.sh{{text-shadow:0 6px 26px rgba(0,0,0,.62),0 2px 4px rgba(0,0,0,.5)}}.chip{{position:absolute;padding:.12em .34em .16em;font-family:Me;letter-spacing:-.03em;color:{K};background:url(tex/paper_y.jpg) center/1920px 1080px;box-shadow:0 12px 30px rgba(0,0,0,.55);white-space:nowrap}}
"""
JS = """const tl=gsap.timeline({paused:true});
const blurIn=(s,t,d=.34,y=26)=>tl.fromTo(s,{opacity:0,y:y,filter:"blur(16px)"},{opacity:1,y:0,filter:"blur(0px)",duration:d,ease:"expo.out"},t);
const out=(s,t,d=.3)=>tl.to(s,{opacity:0,filter:"blur(18px)",scale:1.05,duration:d,ease:"power2.in"},t);
const letters=(s,t,st=.022,d=.3)=>tl.fromTo(s,{opacity:0,y:18,scale:.8,filter:"blur(8px)"},{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:d,ease:"back.out(2)",stagger:st},t);
"""
def page(body, js, dur, css=""):
    return f"""<!doctype html><html><head><meta charset="UTF-8"/><meta name="viewport" content="width=1920, height=1080"/><title>mg</title><script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script><style>{BASE}{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-width="1920" data-height="1080" data-duration="{dur:.3f}"><div class="clip fs" data-start="0" data-duration="{dur:.3f}" data-track-index="1">{body}</div></div>
<script>window.__timelines=window.__timelines||{{}};{JS}{js}
tl.set("#root",{{opacity:1}},{dur:.3f});window.__timelines["main"]=tl;</script></body></html>"""
WAVE_CLIP = ",".join(f"{i*5}% calc(100% - var(--p) + {round(10*math.sin(i*1.3)+8*math.sin(i*.55))}px)" for i in range(21))
def giant(word, cx, base, width, height, fill, idp, maxF=900):
    F, sy, a = fit(word, width, height, maxF); top = base - a
    return (f'<div class="a" id="{idp}w" style="left:{cx-960}px;top:0;width:1920px;height:1080px;transform-origin:960px {base}px">'
            f'<div class="a g" id="{idp}g1" style="top:{top+16}px;font-size:{F:.1f}px;color:{fill};transform:scaleY({sy:.3f});transform-origin:50% {a}px;filter:blur(13px);opacity:.28">{escape(word)}</div>'
            f'<div class="a g ink" id="{idp}g" style="top:{top}px;font-size:{F:.1f}px;color:{W_ if fill==Y else fill};transform:scaleY({sy:.3f});transform-origin:50% {a}px">{escape(word)}</div>'
            f'<div class="a g ink" id="{idp}gy" style="--p:0%;clip-path:polygon(0 100%,{WAVE_CLIP},100% 100%);top:{top}px;font-size:{F:.1f}px;color:{fill};transform:scaleY({sy:.3f});transform-origin:50% {a}px">{escape(word)}</div></div>'), F
def edge(): return '<img class="fs" id="edge" src="tex/filmedge.png" style="opacity:.75"/>'
def giant_js(idp, t, dur, wipe=True):
    j = f'tl.fromTo("#{idp}w",{{scale:.5,opacity:0,y:50}},{{scale:1,opacity:1,y:0,duration:.62,ease:"back.out(1.5)"}},{t:.3f});tl.to("#{idp}w",{{scale:1.04,duration:{max(dur-t-.6,.5):.2f},ease:"none"}},{t+.6:.3f});'
    if wipe: j += f'tl.fromTo("#{idp}gy",{{"--p":"-6%"}},{{"--p":"112%",duration:.75,ease:"power2.inOut"}},{t+.22:.3f});'
    return j
# ---------------------------------------------------------------- beat templates
def poster(s):
    d = s["dur"]; at = s.get("at", .1); bg = f'<div class="fs" id="dim" style="background:url(tex/paper_k.jpg) center/cover;opacity:0"></div>'
    g, F = giant(s["word"], 960, s.get("base", 700), s.get("w", 1540), s.get("h", 545), Y, "p")
    tx = ""; t_d = max(at - .3, 0); js = f'tl.to("#dim",{{opacity:{s.get("dim",.9)},duration:.26,ease:"power2.out"}},{t_d:.3f});tl.fromTo("#edge",{{opacity:0}},{{opacity:.75,duration:.3}},{t_d:.3f});' + giant_js("p", at, d)
    if s.get("kicker"):
        tx += f'<div class="a bh sh" id="kk" style="left:{s.get("kx",96)}px;top:{s.get("ky",70)}px;font-size:{s.get("ks",86)}px;color:{W_}">{escape(s["kicker"])}</div>'; js += f'blurIn("#kk",{max(at - .2, 0):.3f});'
    if s.get("sub"):
        tx += f'<div class="a me sh" id="sb" style="right:{s.get("sx",96)}px;top:{s.get("sy",84)}px;font-size:{s.get("ss",46)}px;color:{Y};text-align:right">{escape(s["sub"])}</div>'; js += f'blurIn("#sb",{at + .16:.3f});'
    if s.get("dissolve"):
        js += f'tl.to("#pw",{{filter:"blur(30px)",opacity:0,scale:1.16,duration:.8,ease:"power2.in"}},{s["dissolve"]:.3f});tl.to("#kk",{{opacity:0,filter:"blur(14px)",duration:.3}},{max(s["dissolve"]-.25,0):.3f});'
        tx += f'<div class="a bh sh" id="k2" style="left:0;width:1920px;text-align:center;top:{s.get("k2y",150)}px;font-size:{s.get("k2s",190)}px;color:{Y}">{escape(s["second"])}</div>'; js += f'blurIn("#k2",{s["dissolve"]+.2:.3f},.5);out("#k2",{d-.34:.3f});'
    js += ("" if s.get("dissolve") else f'out("#pw",{d-.34:.3f});') + "".join(f'out("#{x}",{d-.34:.3f});' for x in (["kk"] if s.get("kicker") else []) + (["sb"] if s.get("sub") else [])) + f'tl.to("#dim",{{opacity:0,duration:.3}},{d-.3:.3f});tl.to("#edge",{{opacity:0,duration:.3}},{d-.3:.3f});'
    return page(bg + edge() + g + tx, js, d)
def silhouette(s):
    d = s["dur"]; bg = '<div class="fs" id="bg" style="background:url(tex/paper_y.jpg) center/cover;opacity:0"></div>'
    F, sy, a = fit(s["word"], s.get("w", 1580), s.get("h", 520)); base = s.get("base", 700)
    g = f'<div class="a" id="pw" style="left:0;top:0;width:1920px;height:1080px;transform-origin:960px {base}px"><div class="a g ink" style="top:{base-a}px;font-size:{F:.1f}px;color:{K};transform:scaleY({sy:.3f});transform-origin:50% {a}px">{escape(s["word"])}</div></div>'
    path = "M -60 880 C 300 300, 560 1040, 860 620 S 1300 120, 1990 520"
    ln = f'<svg class="fs" viewBox="0 0 1920 1080"><path id="ln" d="{path}" fill="none" stroke="{W_}" stroke-width="9" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>'
    tx = f'<div class="a bi" id="kk" style="left:96px;top:44px;font-size:{s.get("ks",84)}px;color:{K}">{escape(s.get("kicker",""))}</div><div class="a me" id="sb" style="right:96px;top:62px;font-size:{s.get("ss",50)}px;color:{K};text-align:right">{escape(s.get("sub",""))}</div>'
    js = 'tl.fromTo("#bg",{opacity:0,x:-1920,filter:"blur(30px)"},{opacity:1,x:0,filter:"blur(0px)",duration:.34,ease:"expo.out"},0);' + 'tl.fromTo("#pw",{scale:.55,opacity:0},{scale:1,opacity:1,duration:.6,ease:"back.out(1.5)"},.16);' + f'tl.to("#ln",{{attr:{{"stroke-dashoffset":0}},duration:{min(d-.8,1.8):.2f},ease:"power2.inOut"}},.3);blurIn("#kk",.5);blurIn("#sb",{s.get("st",1.2):.3f});tl.to("#pw",{{scale:1.035,duration:{d-.9:.2f},ease:"none"}},.76);' + f'tl.to("#bg,#pw,#kk,#sb,#ln",{{x:1920,filter:"blur(30px)",duration:.3,ease:"expo.in"}},{d-.3:.3f});'
    return page(bg + g + ln + tx, js, d)
def arc_letters(word, cx, cy, r, center_deg, size, font, flip=False):
    f = ImageFont.truetype({"yu": YU, "bh": BH, "me": ME}[font], 200); tr = -0.03
    adv = [f.getlength(c) / 200 * size + tr * size for c in word]; total = sum(adv); out = []; s = -total / 2; R = r + size * .32
    for c, a in zip(word, adv):
        th = math.radians(center_deg + (s + a / 2) / R * 180 / math.pi); x = cx + R * math.cos(th); y = cy + R * math.sin(th); out.append((c, x, y, math.degrees(th) + 90)); s += a
    return out
def arc(s):
    d = s["dur"]; cx, cy = s["head"]; body = ""; js = ""; fam = {"yu": "YU", "bh": "BH", "me": "Me"}
    for k, w in enumerate(s["words"]):
        col = {"y": Y, "w": W_}[w.get("c", "w")]; size = w.get("s", 92); r = w.get("r", s.get("r", 205)); ls = arc_letters(w["t"], cx, cy, r, w["ang"], size, w.get("f", "yu"))
        spans = "".join(f'<span class="a w{k}" style="left:{x:.1f}px;top:{y:.1f}px;font-family:{fam[w.get("f","yu")]};font-size:{size}px;line-height:1;color:{col};transform:translate(-50%,-50%) rotate({rot:.1f}deg);text-shadow:0 8px 28px rgba(0,0,0,.65){",0 0 34px rgba(255,227,0,.75)" if w.get("glow") else ""}">{escape(c)}</span>' for c, x, y, rot in ls)
        body += f'<div class="fs" id="b{k}">{spans}</div>'
        js += f'tl.fromTo(".w{k}",{{opacity:0,filter:"blur(10px)"}},{{opacity:1,filter:"blur(0px)",duration:.18,stagger:{min(.03,.3/max(len(ls),1)):.3f},ease:"power1.out"}},{w["at"]:.3f});out("#b{k}",{d-.32:.3f});'
    return page(body, js, d)
def chips(s):
    d = s["dur"]; body = ""; js = ""
    for k, c in enumerate(s["items"]):
        body += f'<div class="chip" id="c{k}" style="left:{c["x"]}px;top:{c["y"]}px;font-size:{c.get("s",84)}px;transform:rotate({c.get("r",-3)}deg)">{escape(c["t"])}</div>'
        js += f'tl.fromTo("#c{k}",{{opacity:0,scale:.3,rotation:{c.get("r",-3)-16}}},{{opacity:1,scale:1,rotation:{c.get("r",-3)},duration:.42,ease:"back.out(2.4)"}},{c["at"]:.3f});out("#c{k}",{d-.3:.3f});'
    if s.get("head"):
        body += f'<div class="a bh sh" id="hh" style="left:{s.get("hx",90)}px;top:{s.get("hy",60)}px;font-size:90px;color:{W_}">{escape(s["head"])}</div>'; js += f'blurIn("#hh",.02);out("#hh",{d-.3:.3f});'
    return page(body, js, d)
ROWS = [("0", "Waves of thought", "one topic, the whole sit"), ("1", "Khanika", "momentary concentration"), ("2", "Upacara", "access concentration"), ("3", "Appana", "absorption")]
def map_(s):
    d = s["dur"]; hi = s.get("highlight"); body = '<div class="fs" id="card" style="background:url(tex/paper_k.jpg) center/cover"></div>' + edge().replace('id="edge"', 'id="edge" style="opacity:.8"') if False else '<div class="fs" id="card" style="background:url(tex/paper_k.jpg) center/cover"></div>'
    body += f'<div class="fs" id="all"><img class="fs" src="tex/filmedge.png" style="opacity:.8"/><div class="a bi" id="ti" style="left:96px;top:44px;font-size:62px;color:{W_}">the levels of</div>'
    F, sy, a = fit("SAMADHI", 880, 118); body += f'<div class="a g ink" id="tg" style="left:-40px;top:{176-a}px;font-size:{F:.1f}px;color:{Y};transform:scaleY({sy:.3f});transform-origin:50% {a}px">SAMADHI</div>'
    js = 'tl.fromTo("#card",{x:1920,filter:"blur(40px)"},{x:0,filter:"blur(0px)",duration:.34,ease:"expo.out"},0);tl.fromTo("#all",{opacity:0},{opacity:1,duration:.2},.14);blurIn("#ti",.22);tl.fromTo("#tg",{scaleX:.7,opacity:0},{scaleX:1,opacity:1,duration:.5,ease:"expo.out"},.3);'
    y0 = 196; H = 170
    for k, (n, name, sub) in enumerate(ROWS):
        y = y0 + k * H; t = .55 + k * .34; lit = (hi is None or hi == k)
        Fn, syn, an = fit(n, 84, 124, 300); col = Y if lit else "#5a5a55"; col2 = W_ if lit else "#6d6d68"
        body += f'<div class="a" id="r{k}" style="left:96px;top:{y}px;width:1728px;height:{H}px"><div class="a" id="l{k}" style="left:0;top:0;width:1728px;height:2px;background:{Y};opacity:.55;transform-origin:0 0"></div>'
        body += f'<div class="a g ink" style="left:-864px;top:{150-an}px;font-size:{Fn:.1f}px;color:{col};transform:scaleY({syn:.3f});transform-origin:50% {an}px">{n}</div>'
        body += f'<div class="a yu" style="left:150px;top:22px;font-size:76px;line-height:1;color:{col2}">{escape(name)}</div><div class="a bi" style="left:154px;top:104px;font-size:44px;line-height:1;color:{col2};opacity:.88">{escape(sub)}</div>'
        body += f'<div class="a" id="th{k}" style="left:1040px;top:12px;width:688px;height:146px;background:url(tex/t{k}.jpg) center/cover;{"" if lit else "filter:grayscale(1) brightness(.45);"}box-shadow:0 14px 34px rgba(0,0,0,.6)"></div></div>'
        js += f'tl.fromTo("#l{k}",{{scaleX:0}},{{scaleX:1,duration:.5,ease:"expo.out"}},{t:.3f});tl.fromTo("#r{k}",{{opacity:0,y:34,filter:"blur(14px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.42,ease:"expo.out"}},{t:.3f});tl.fromTo("#th{k}",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:.55,ease:"expo.out"}},{t+.1:.3f});tl.to("#th{k}",{{backgroundPosition:"50% 40%",duration:{d:.2f},ease:"none"}},0);'
    body += "</div>"; js += f'tl.to("#card,#all",{{x:-1920,filter:"blur(40px)",duration:.32,ease:"expo.in"}},{d-.32:.3f});'
    return page(body, js, d)
def wave(s):
    d = s["dur"]; amp0, amp1 = s["amp"]; P = []; N = 3200
    pts = " ".join(f"{-400+i*3.2:.0f},{math.sin(i*3.2/s.get('lam',210))*100+0.32*100*math.sin(i*3.2/(s.get('lam',210)*.37)+1):.1f}" for i in range(N // 2)); y = s.get("y", 330)
    lines = "".join(f'<polyline id="w{k}" points="{pts}" fill="none" stroke="{Y if k==0 else W_}" stroke-width="{7 if k==0 else 2.5}" opacity="{1 if k==0 else .34-.1*(k-1)}" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>' for k in range(3))
    body = f'<div class="fs" id="sh" style="background:linear-gradient(180deg,rgba(0,0,0,.62),rgba(0,0,0,.05) 62%);opacity:0"></div><svg class="fs" viewBox="0 0 1920 1080"><g id="wg" transform="translate(0 {y})">{lines}</g></svg>'
    js = f'tl.to("#sh",{{opacity:1,duration:.35}},0);tl.to("#sh",{{opacity:0,duration:.3}},{d-.3:.3f});tl.fromTo("#wg",{{opacity:0}},{{opacity:1,duration:.35}},.1);tl.to("#wg",{{opacity:0,duration:.3}},{d-.3:.3f});'
    for k in range(3): js += f'tl.fromTo("#w{k}",{{x:{-k*34},scaleY:{amp0*(1-.12*k):.3f}}},{{x:{-k*34-s.get("px",520)},scaleY:{amp1*(1-.12*k):.3f},duration:{d:.2f},ease:"sine.inOut"}},0);'
    tx = f'<div class="a bi sh" id="kk" style="left:96px;top:74px;font-size:70px;color:{W_}">{escape(s["kicker"])}</div>'; F, sy, a = fit(s["word"], s.get("w", 900), s.get("h", 130))
    tx += f'<div class="a g ink" id="tg" style="left:{-960+96+s.get("w",900)/2:.0f}px;top:{s.get("wy",300)-a}px;font-size:{F:.1f}px;color:{W_};transform:scaleY({sy:.3f});transform-origin:50% {a}px;text-shadow:0 10px 30px rgba(0,0,0,.6)">{escape(s["word"])}</div>'
    if s.get("sub"): tx += f'<div class="a me sh" id="sb" style="left:96px;top:{s.get("wy",300)+30}px;font-size:44px;color:{Y}">{escape(s["sub"])}</div>'; js += f'blurIn("#sb",.8);out("#sb",{d-.3:.3f});'
    js += f'blurIn("#kk",.1);tl.fromTo("#tg",{{opacity:0,scaleX:.72}},{{opacity:1,scaleX:1,duration:.5,ease:"expo.out"}},.25);out("#kk",{d-.3:.3f});out("#tg",{d-.3:.3f});'
    return page(body + tx, js, d)
def stack(s):
    d = s["dur"]; body = '<div class="fs" id="sh" style="background:rgba(0,0,0,.5);backdrop-filter:blur(10px);opacity:0"></div><div class="fs" id="stage" style="perspective:1500px">'; js = 'tl.to("#sh",{opacity:1,duration:.3},0);'
    n = len(s["cards"])
    for k, c in enumerate(s["cards"]):
        z = n - k; rot = [-5, 3, -2, 4][k % 4]; x, y = 960 - 340, 540 - 285
        Fc, syc, ac = fit(c["n"], 460, 250, 500)
        body += (f'<div class="a" id="c{k}" style="left:{x}px;top:{y}px;width:680px;height:570px;z-index:{z};background:url(tex/{"paper_y" if k%2==0 else "paper_w"}.jpg) {k*200}px {k*90}px;box-shadow:0 30px 70px rgba(0,0,0,.65);transform:rotate({rot}deg);transform-origin:50% 100%">'
                 f'<div class="a bi" style="left:44px;top:30px;font-size:58px;color:{K}">{escape(c.get("k",""))}</div><div class="a g ink" style="left:-620px;top:{392-ac}px;font-size:{Fc:.1f}px;color:{K};transform:scaleY({syc:.3f});transform-origin:50% {ac}px">{escape(c["n"])}</div>'
                 f'<div class="a me" style="left:44px;bottom:34px;font-size:50px;color:{K}">{escape(c.get("u",""))}</div></div>')
        js += f'tl.fromTo("#c{k}",{{y:900,opacity:0,rotation:{rot+14}}},{{y:0,opacity:1,rotation:{rot},duration:.5,ease:"back.out(1.3)"}},{.1+k*.09:.3f});'
        if c.get("off") is not None: js += f'tl.to("#c{k}",{{x:{-1500 if k%2==0 else 1500},y:-200,rotation:{-40 if k%2==0 else 40},opacity:0,duration:.42,ease:"power3.in"}},{c["off"]:.3f});'
    body += "</div>"; js += f'tl.to("#stage,#sh",{{opacity:0,filter:"blur(16px)",duration:.3}},{d-.3:.3f});'
    return page(body, js, d)
def bar(s):
    d = s["dur"]; X, Y0, WW, HH = 260, s.get("y", 170), 1400, 56; body = f'<div class="fs" id="sh" style="background:linear-gradient(180deg,rgba(0,0,0,.6),transparent 42%);opacity:0"></div><div class="a me sh" id="kk" style="left:{X}px;top:{Y0-74}px;font-size:48px;color:{W_}">{escape(s["title"])}</div><div class="a" id="base" style="left:{X}px;top:{Y0}px;width:{WW}px;height:{HH}px;background:url(tex/paper_k.jpg) center;box-shadow:0 12px 30px rgba(0,0,0,.55);outline:1px solid rgba(255,255,255,.35)"></div>'
    js = 'tl.to("#sh",{opacity:1,duration:.3},0);blurIn("#kk",.05);tl.fromTo("#base",{scaleX:0,transformOrigin:"0 50%"},{scaleX:1,duration:.55,ease:"expo.out"},.1);'
    for k, (a, b, t) in enumerate(s["segs"]):
        body += f'<div class="a" id="s{k}" style="left:{X+a*WW:.1f}px;top:{Y0}px;width:{(b-a)*WW:.1f}px;height:{HH}px;background:url(tex/paper_y.jpg) center;box-shadow:0 0 22px rgba(255,227,0,.55)"></div>'
        js += f'tl.fromTo("#s{k}",{{scaleX:0,transformOrigin:"0 50%"}},{{scaleX:1,duration:{max(.25,min(1.2,(b-a)*3)):.2f},ease:"power2.out"}},{t:.3f});'
    body += f'<div class="a bi sh" id="lb" style="left:{X}px;top:{Y0+66}px;font-size:58px;color:{Y}">{escape(s.get("label",""))}</div>'; js += f'blurIn("#lb",{s.get("lt",.8):.3f});out("#lb",{d-.3:.3f});out("#kk",{d-.3:.3f});tl.to("#base,[id^=s]",{{opacity:0,duration:.3}},{d-.3:.3f});'
    return page(body, js, d)
def calendar(s):
    d = s["dur"]; body = '<div class="fs" id="sh" style="background:rgba(0,0,0,.42);opacity:0"></div><div class="fs" style="perspective:1700px" id="st">'; js = 'tl.to("#sh",{opacity:1,duration:.3},0);'; nums = s["nums"]; n = len(nums)
    for k, v in enumerate(nums):
        Fc, syc, ac = fit(v, 430, 330, 700); ro = n - k
        body += f'<div class="a" id="p{k}" style="left:640px;top:250px;width:640px;height:620px;z-index:{ro};background:url(tex/paper_y.jpg) {k*300}px 40px;box-shadow:0 34px 80px rgba(0,0,0,.7);transform-origin:50% 0"><div class="a" style="left:0;top:0;width:640px;height:60px;background:url(tex/paper_k.jpg)"></div><div class="a g ink" style="left:-640px;top:{478-ac}px;font-size:{Fc:.1f}px;color:{K};transform:scaleY({syc:.3f});transform-origin:50% {ac}px">{escape(v)}</div><div class="a me" style="left:0;width:640px;text-align:center;bottom:30px;font-size:62px;color:{K}">DAYS</div></div>'
        js += f'tl.fromTo("#p{k}",{{y:800,opacity:0}},{{y:0,opacity:1,duration:.5,ease:"back.out(1.3)"}},{.1+.07*k:.3f});'
        if k < n - 1: js += f'tl.to("#p{k}",{{rotationX:-115,opacity:0,duration:.5,ease:"power2.in"}},{s["flip"]+k*.4:.3f});'
    body += f'</div><div class="a bi sh" id="kk" style="left:0;width:1920px;text-align:center;top:60px;font-size:96px;color:{W_}">{escape(s["kicker"])}</div>'; js += f'blurIn("#kk",.05);out("#kk",{d-.3:.3f});tl.to("#st,#sh",{{opacity:0,filter:"blur(16px)",duration:.3}},{d-.3:.3f});'
    return page(body, js, d)
def spiral(s):
    d = s["dur"]; pts = []; cx, cy = 960, 470
    for i in range(0, 1300):
        th = i * .03; r = 6 + th * 15; pts.append((cx + r * math.cos(th), cy + r * math.sin(th) * .72))
    p = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    body = f'<div class="fs" id="sh" style="background:rgba(0,0,0,.46);opacity:0"></div><svg class="fs" viewBox="0 0 1920 1080"><path id="sp" d="{p}" fill="none" stroke="{Y}" stroke-width="5" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" style="filter:drop-shadow(0 0 16px rgba(255,227,0,.6))"/><line id="ln" x1="-20" y1="470" x2="1940" y2="470" stroke="{Y}" stroke-width="5" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>'
    Fw, syw, aw = fit("UNWIND", 1200, 220); body += f'<div class="a g ink" id="wd" style="top:{860-aw}px;font-size:{Fw:.1f}px;color:{W_};transform:scaleY({syw:.3f});transform-origin:50% {aw}px;text-shadow:0 12px 40px rgba(0,0,0,.7)">UNWIND</div>'
    js = f'tl.to("#sh",{{opacity:1,duration:.3}},0);tl.to("#sp",{{attr:{{"stroke-dashoffset":0}},duration:{s["coil"]:.2f},ease:"power1.inOut"}},.05);tl.to("#sp",{{attr:{{"stroke-dashoffset":-1}},duration:{s["un"]:.2f},ease:"power2.inOut"}},{s["coil"]+.1:.3f});tl.to("#ln",{{attr:{{"stroke-dashoffset":0}},duration:{s["un"]:.2f},ease:"power2.inOut"}},{s["coil"]+.2:.3f});tl.fromTo("#wd",{{opacity:0,letterSpacing:"-.08em"}},{{opacity:1,letterSpacing:".14em",duration:{s["un"]+.5:.2f},ease:"expo.out"}},{s["coil"]+.1:.3f});tl.to("#sh,#wd,svg",{{opacity:0,filter:"blur(18px)",duration:.3}},{d-.3:.3f});'
    return page(body, js, d)
def q(s):
    d = s["dur"]; F, sy, a = fit(s["big"], s.get("w", 1500), s.get("h", 230)); base = s.get("base", 400)
    body = f'<div class="fs" id="sh" style="background:linear-gradient(180deg,rgba(0,0,0,.72),rgba(0,0,0,.25) 38%,transparent 52%);opacity:0"></div><div class="a bh sh" id="kk" style="left:0;width:1920px;text-align:center;top:44px;font-size:{s.get("ks",92)}px;color:{W_}">{escape(s["small"])}</div>'
    g, _ = giant(s["big"], 960, base, s.get("w", 1500), s.get("h", 230), Y, "p")
    at_ = s.get("at", .35); js = f'tl.to("#sh",{{opacity:1,duration:.26}},{max(at_ - .3, 0):.3f});blurIn("#kk",{max(at_ - .2, 0):.3f});' + giant_js("p", at_, d) + f'out("#pw",{d-.34:.3f});out("#kk",{d-.34:.3f});tl.to("#sh",{{opacity:0,duration:.3}},{d-.3:.3f});'
    return page(body + g, js, d)
def title(s):
    d = s["dur"]; F, sy, a = fit("SAMADHI", 1500, 460); base = 700
    body = f'<div class="fs" id="sh" style="background:radial-gradient(ellipse at 50% 55%,rgba(0,0,0,.25),rgba(0,0,0,.72));opacity:0"></div><img class="fs" src="tex/filmedge.png" id="edge" style="opacity:0"/>'
    g, _ = giant("SAMADHI", 960, base, 1500, 460, Y, "p")
    body += g + f'<div class="a bi sh" id="kk" style="left:0;width:1920px;text-align:center;top:128px;font-size:112px;color:{W_}">the levels of</div><div class="a me sh" id="sb" style="left:0;width:1920px;text-align:center;top:760px;font-size:44px;letter-spacing:.32em;color:{W_}">DAN MEJIA  ×  LUANG PI RIVER</div><div class="a bi sh" id="pt" style="left:0;width:1920px;text-align:center;top:838px;font-size:50px;color:{Y}">a conversation, part three</div>'
    js = 'tl.to("#sh",{opacity:1,duration:.45},0);tl.to("#edge",{opacity:.75,duration:.5},.1);blurIn("#kk",.14,.5);' + giant_js("p", .34, d) + f'blurIn("#sb",1.1,.5);blurIn("#pt",1.35,.5);out("#pw",{d-.36:.3f});out("#kk",{d-.36:.3f});out("#sb",{d-.36:.3f});out("#pt",{d-.36:.3f});tl.to("#sh,#edge",{{opacity:0,duration:.3}},{d-.3:.3f});'
    return page(body, js, d)
def tags(s):
    d = s["dur"]; body = ""; js = ""
    for k, t in enumerate(s["items"]):
        body += f'<div class="a" id="t{k}" style="left:{t["x"]}px;top:{t["y"]}px"><div class="chip" style="position:relative;display:inline-block;font-size:58px">{escape(t["name"])}</div><div class="bi sh" style="font-size:44px;color:{W_};margin-top:12px">{escape(t["role"])}</div></div>'
        js += f'tl.fromTo("#t{k}",{{opacity:0,scale:.5,rotation:-7,transformOrigin:"0 50%"}},{{opacity:1,scale:1,rotation:-2,duration:.45,ease:"back.out(2.2)"}},{t["at"]:.3f});out("#t{k}",{d-.3:.3f});'
    return page(body, js, d)

def _fit_line(words, font, maxS, maxW, tr):
    f = ImageFont.truetype(font, 200); txt = " ".join(words); w = f.getlength(txt) / 200 + tr * len(txt); return min(maxS, int(maxW / w))
def hookfront(s):
    d = s["dur"]; body = ""; js = ""; U = s["units"]
    for k, u in enumerate(U):
        L = u["line"]; E = u.get("emph", []); fs = _fit_line([w["t"] for w in L], YU, 104, 1500, -.075) if L else 104; es = _fit_line([w["t"] for w in E], BH, 176, 1500, -.09) if E else 0
        ty = 646 if E else 742; ey = ty + fs - 16
        inner = ""
        if L:
            sp = "".join(f'<span class="wd w{k}" id="u{k}w{i}" style="display:inline-block;margin-right:.24em">{escape(w["t"])}</span>' for i, w in enumerate(L))
            inner += f'<div class="a yu" style="left:0;width:1920px;text-align:center;top:{ty}px;font-size:{fs}px;line-height:1;letter-spacing:-.075em;color:{W_};white-space:nowrap;text-shadow:0 4px 12px rgba(0,0,0,.65),0 0 3px rgba(0,0,0,.4)">{sp}</div>'
        if E:
            sp = "".join(f'<span class="wd w{k}" id="u{k}e{i}" style="display:inline-block;margin-right:.2em">{escape(w["t"])}</span>' for i, w in enumerate(E))
            inner += f'<div class="a bh" style="left:0;width:1920px;text-align:center;top:{ey}px;font-size:{es}px;line-height:1.05;letter-spacing:-.05em;color:{Y};white-space:nowrap;text-shadow:3px 4px 0 rgba(30,28,0,.9),0 0 14px rgba(0,0,0,.6)">{sp}</div>'
        body += f'<div class="fs" id="b{k}">{inner}</div>'
        for i, w in enumerate(L): js += f'tl.fromTo("#u{k}w{i}",{{opacity:0,y:30,filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.24,ease:"expo.out"}},{w["at"]:.3f});'
        for i, w in enumerate(E): js += f'tl.fromTo("#u{k}e{i}",{{opacity:0,scale:1.25,filter:"blur(16px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.3,ease:"expo.out"}},{w["at"]:.3f});'
        if k < len(U) - 1 or u.get("out"):
            nxt = u["out"] if u.get("out") else (U[k + 1]["line"] or U[k + 1]["emph"])[0]["at"]; js += f'tl.to("#b{k}",{{opacity:0,filter:"blur(14px)",duration:.13,ease:"power2.in"}},{max(nxt-.13,0):.3f});'
    return page(body, js, d)
def hookback(s):
    d = s["dur"]; at = s["at"]; g, _ = giant(s["word"], 960, s.get("base", 560), s.get("w", 1540), s.get("h", 470), Y, "p")
    body = f'<div class="fs" id="dim" style="background:url(tex/paper_k.jpg) center/cover;opacity:0"></div>' + g
    js = f'tl.to("#dim",{{opacity:{s.get("dim",.66)},duration:.26,ease:"power2.out"}},{max(at-.14,0):.3f});' + giant_js("p", at, d)
    return page(body, js, d)
TPL = dict(hookfront=hookfront, hookback=hookback, poster=poster, silhouette=silhouette, arc=arc, chips=chips, map=map_, wave=wave, stack=stack, bar=bar, calendar=calendar, spiral=spiral, q=q, title=title, tags=tags)
def build(spec, ids=None):
    for s in spec:
        if ids and s["id"] not in ids: continue
        p = f"mg/{s['id']}"; os.makedirs(p, exist_ok=True)
        for sub in ("fonts", "tex"):
            if not os.path.exists(f"{p}/{sub}"): shutil.copytree(f"mg/{sub}", f"{p}/{sub}")
        open(f"{p}/index.html", "w").write(TPL[s["type"]](s))
def render(sid):
    p = os.path.abspath(f"mg/{sid}"); r = subprocess.run(f'until mkdir /tmp/hf_render.lock 2>/dev/null; do sleep 2; done; cd "{p}" && npx --yes hyperframes render --format mov -o ../{sid}.mov; rmdir /tmp/hf_render.lock', shell=True, capture_output=True, text=True)
    ok = os.path.exists(f"mg/{sid}.mov"); print(sid, "ok" if ok else "FAIL " + r.stdout[-400:] + r.stderr[-300:], flush=True); return ok
if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); arg = sys.argv[sys.argv.index("--render") + 1] if "--render" in sys.argv else None
    ids = None if arg in (None, "all") else set(arg.split(","))
    build(spec, ids)
    if arg:
        for s in spec:
            if ids is None or s["id"] in ids: render(s["id"])
