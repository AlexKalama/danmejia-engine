"""PORTRAIT (9:16) port of g_toolbox for the Temple Shorts. Same words, same cue ("toolbox"), same beats.
THE TOOLBOX as a vertical stack of three tools on a thin spine (lens icon left, title right, his words under the title):
01 THE BREATHING (live breath wave; flattens, dims and is struck on "not working"), 02 ANICCA / IMPERMANENCE (rotating open
enso; EVERYTHING IS / CONSTANTLY CHANGING; THE ANXIETY IS / GONNA MOVE AWAY drifts off on "away"), 03 BE THE observer.
(thin-line eye, glowing pupil, ripples) + TRY TO DETACH. Layout in the safe box x 64-888 / y 288-1600 (GFX_SAFE_CENTER scales it).
Run: cd gfx && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 <venv python> g_toolbox_p.py"""
import sys, random, math; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

L = 160                         # lens size (px)
RY = [420, 724, 1262]           # row tops (lens tops)
SX, LX, TX = 96, 124, 318       # spine x, lens left, text column left
TW = 888 - TX                   # text column width


def dust(idn, seed, n, blur, op, rmin, rmax, col="#FFFFFF"):
    r = random.Random(seed)
    c = "".join(f'<circle cx="{r.uniform(-260, 1340):.0f}" cy="{r.uniform(-420, 2320):.0f}" r="{r.uniform(rmin, rmax):.1f}" '
                f'fill="{col if r.random() > .3 else Y}" opacity="{r.uniform(.25, 1) * op:.2f}"/>' for _ in range(n))
    return (f'<div class="fs" id="{idn}" style="filter:blur({blur}px)"><svg class="a" style="left:-260px;top:-420px;width:1600px;height:2740px" '
            f'viewBox="-260 -420 1600 2740">{c}</svg></div>')


def lens(idn, inner, y):
    return (f'<div class="a lens" id="{idn}" style="left:{LX}px;top:{y}px;width:{L}px;height:{L}px;border-radius:50%;'
            f'background:radial-gradient(circle at 50% 42%,rgba(255,255,255,.06),rgba(0,0,0,0) 70%);'
            f'box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.16),0 18px 50px rgba(0,0,0,.55)">'
            f'<svg class="a" viewBox="0 0 150 150" style="left:0;top:0;width:{L}px;height:{L}px">{inner}</svg></div>')


def build(name="toolbox_p", key="toolbox"):
    c = Cue(key); dur = c.dur
    t_br = times(c, "the breathing is not working")
    t_an = c.at("Anicca"); t_imp = c.at("impermanence")
    t_ch = times(c, "everything is constantly changing")
    t_mv = times(c, "everything is constantly moving")
    t_ax = times(c, "the anxiety is gonna move away")
    t_best = c.at("best")
    t_obs = times(c, "be the observer")
    t_det = times(c, "Try to detach")

    # --- icons (150 unit lens), identical to the long-form
    ens = (f'<g id="ens"><path id="en1" class="ln" pathLength="1" d="M{75 + 46 * math.cos(math.radians(-60)):.1f} {75 + 46 * math.sin(math.radians(-60)):.1f} '
           f'A46 46 0 1 1 {75 + 46 * math.cos(math.radians(-100)):.1f} {75 + 46 * math.sin(math.radians(-100)):.1f}" stroke="{Y}" stroke-width="5" '
           f'style="stroke-dasharray:1 1;stroke-dashoffset:1;filter:drop-shadow(0 0 6px rgba(255,227,0,.7))"/>'
           f'<circle id="entip" cx="{75 + 46 * math.cos(math.radians(-60)):.1f}" cy="{75 + 46 * math.sin(math.radians(-60)):.1f}" r="4.5" fill="#fff" opacity="0" '
           f'style="filter:drop-shadow(0 0 8px #FFE300)"/></g>'
           f'<g id="ens2"><path id="en2" class="ln" pathLength="1" d="M75 20 A55 55 0 1 1 30 43" stroke="rgba(255,255,255,.35)" stroke-width="1.4" '
           f'style="stroke-dasharray:1 1;stroke-dashoffset:1"/></g>')
    eye = (f'<path id="ey1" class="ln" pathLength="1" d="M18 75 C42 40 108 40 132 75 C108 110 42 110 18 75 Z" stroke="#fff" stroke-width="2.2" '
           f'style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
           f'<circle id="ey2" class="ln" pathLength="1" cx="75" cy="75" r="21" stroke="{Y}" stroke-width="2.2" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
           f'<circle id="eyr" cx="75" cy="75" r="21" fill="none" stroke="{Y}" stroke-width="1.2" opacity="0"/>'
           f'<circle id="eyr2" cx="75" cy="75" r="21" fill="none" stroke="{Y}" stroke-width="1.2" opacity="0"/>'
           f'<circle id="eyp" cx="75" cy="75" r="8.5" fill="{Y}" opacity="0" style="filter:drop-shadow(0 0 10px #FFE300) drop-shadow(0 0 22px rgba(255,227,0,.8))"/>'
           f'<circle cx="79" cy="70" r="2.4" fill="#fff" id="eyh" opacity="0"/>')
    wave = (f'<path id="wv0" d="M18 75 H132" stroke="rgba(255,255,255,.12)" stroke-width="1" fill="none"/>'
            f'<path id="wv" class="ln" d="M18 75 H132" stroke="{Y}" stroke-width="3.2" style="filter:drop-shadow(0 0 6px rgba(255,227,0,.6))"/>'
            f'<path id="wv2" class="ln" d="M18 75 H132" stroke="rgba(255,255,255,.45)" stroke-width="1.4"/>')

    def row(k, num, icon, title_html, subs, bottom):
        y = RY[k]
        s = [f'<div class="a row" id="row{k}" style="left:0;top:0;width:{CW_}px;height:{CH_}px">',
             f'<div class="a" id="nd{k}" style="left:{SX - 7}px;top:{y + L // 2 - 7}px;width:14px;height:14px;border-radius:50%;background:{Y};box-shadow:0 0 14px rgba(255,227,0,.8)"></div>',
             f'<div class="a me y" id="nm{k}" style="left:{SX - 22}px;top:{y + L + 14}px;width:44px;text-align:center;font-size:28px;letter-spacing:.06em;'
             f'background:#0B0B0B;padding:4px 0">{num}</div>',
             lens(f"ln{k}", icon, y),
             f'<div class="a" id="tt{k}" style="left:{TX}px;top:{y + 8}px;width:{TW}px">{title_html}</div>']
        for sid, top, html in subs:
            s.append(f'<div class="a yu" id="{sid}" style="left:{TX + 2}px;top:{top}px;font-size:44px;white-space:nowrap;line-height:1.08">{html}</div>')
        s.append(f'<div class="a" id="dv{k}" style="left:{SX + 28}px;top:{bottom}px;width:{888 - SX - 28}px;height:1px;'
                 f'background:linear-gradient(90deg,rgba(255,255,255,.24),rgba(255,255,255,0));transform-origin:left"></div>')
        s.append('</div>')
        return "".join(s)

    t1 = ('<span id="h1" style="position:relative;display:inline-block">' + W("THE BREATHING", "yu w", "t1w")
          + '<i class="strike" id="st1" style="left:-12px;right:-12px;top:42%;width:auto;height:6px;transform:scaleX(0)"></i></span>')
    t1 = f'<div class="yu w" style="font-size:70px;white-space:nowrap">{t1}</div>'
    t2 = (f'<div class="yu" style="font-size:70px;white-space:nowrap;line-height:1.08"><span class="t2w w" style="display:inline-block">ANICCA</span> '
          f'<span class="t2w y" style="display:inline-block;opacity:.9">&middot;</span><br>'
          f'<span class="t2w y" style="display:inline-block">IMPERMANENCE</span></div>')
    t3 = (f'<div class="yu w" style="font-size:70px;white-space:nowrap;line-height:1">{W("BE THE", "", "t3w")}<br>'
          f'<span class="t3w bh y" style="display:inline-block;font-size:112px;line-height:.95;text-shadow:0 0 40px rgba(255,227,0,.3)">observer.</span></div>')
    sub1 = W("IS NOT WORKING", "g", "s1w")
    sub2a = W("EVERYTHING IS", "w", "s2w") + "<br>" + W("CONSTANTLY", "w", "s2w") + ' <span class="s2w y" style="display:inline-block">CHANGING</span>'

    def axl(txt):
        return "".join(f'<span class="axl" style="display:inline-block;white-space:pre">{escape(ch)}</span>' for ch in txt)
    ax = axl("THE ANXIETY IS") + "<br>" + axl("GONNA MOVE AWAY")
    sub3 = W("TRY TO DETACH", "w", "s3w")

    body = [f'<style>#cam{{transform-origin:540px 842px}}</style>',
            amb_html(476, 900, 1500), gl("ga", LX + L / 2, RY[1] + L / 2, 600), gl("gb", LX + L / 2, RY[2] + L / 2, 640),
            dust("far", 11, 230, 2.6, .35, .8, 2.2), dust("mid", 5, 80, 1.0, .45, 1.0, 2.0),
            label("THE TOOLBOX", SX, 300, "lab", 28, Y),
            f'<div class="rule" id="lr" style="left:{SX}px;top:344px;width:220px;transform-origin:left"></div>',
            '<div class="a" id="sweep" style="left:0;top:-300px;width:420px;height:2600px;opacity:0;mix-blend-mode:screen;filter:blur(36px);transform:rotate(14deg);background:linear-gradient(90deg,rgba(255,236,150,0),rgba(255,236,150,.13) 50%,rgba(255,236,150,0))"></div>',
            f'<div class="fs" id="list">',
            f'<div class="a" id="spine" style="left:{SX - 1}px;top:{RY[0] + L // 2}px;width:2px;height:{RY[2] - RY[0]}px;'
            f'background:linear-gradient(180deg,{Y},rgba(255,227,0,.25));transform-origin:top;box-shadow:0 0 10px rgba(255,227,0,.4)"></div>',
            row(0, "01", wave, t1, [("sb1", RY[0] + 96, sub1)], RY[0] + 208),
            row(1, "02", ens, t2, [("sb2", RY[1] + 176, sub2a), ("sb2b", RY[1] + 302, ax)], RY[1] + 436),
            row(2, "03", eye, t3, [("sb3", RY[2] + 214, sub3)], RY[2] + 290),
            '</div>',
            dust("near", 23, 26, 3.5, .5, 2.5, 4.5)]
    body = "".join(body)

    depth = lambda sel, t, d=.9: (f'tl.fromTo("{sel}",{{opacity:0,z:-520,filter:"blur(18px)",transformPerspective:1400}},'
                                  f'{{opacity:1,z:0,filter:"blur(0px)",transformPerspective:1400,duration:{d},ease:"expo.out"}},{t:.3f});')
    sweep = lambda t: f'tl.fromTo("#sweep",{{x:-600,opacity:1}},{{x:1300,opacity:1,duration:1.6,ease:"power1.inOut"}},{t:.3f});tl.set("#sweep",{{opacity:0}},{t + 1.6:.3f});'
    T_FAIL = t_br[4] + .02
    js = [ambient(dur, (1, 1.03)), 'tl.set(["#ga","#gb"],{opacity:0},0);',
          # parallax: far drifts slow, mid medium, near fast; the list orbits gently (3D)
          f'tl.fromTo("#far",{{x:6,y:30}},{{x:-10,y:-40,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#mid",{{x:10,y:60}},{{x:-14,y:-90,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{x:20,y:160}},{{x:-30,y:-240,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#list",{{rotationY:-4,rotationX:2,transformPerspective:2200,transformOrigin:"44% 47%"}},{{rotationY:3,rotationX:-1,transformPerspective:2200,duration:{dur:.2f},ease:"sine.inOut"}},0);',
          words_on("#lab", [0.05], .05, .6), 'grow("#lr",.05,.8);',
          f'tl.fromTo("#spine",{{scaleY:0}},{{scaleY:.02,duration:.4}},0.1);',
          # row 1
          depth("#row0", 0.0), 'tl.set(["#row1","#row2"],{opacity:0},0);',
          f'tl.fromTo("#nd0,#nm0",{{opacity:0,y:-16}},{{opacity:1,y:0,duration:.5,ease:"expo.out"}},0.1);',
          words_on("#tt0 .t1w", [t_br[0], t_br[1]], .12, .55),
          'grow("#dv0",0.2,.9);',
          words_on("#sb1 .s1w", t_br[2:5], .05, .45, 16, 8),
          f'tl.fromTo("#h1 .strike",{{scaleX:0}},{{scaleX:1,duration:.4,ease:"expo.out"}},{T_FAIL:.3f});',
          f'tl.to("#tt0 .t1w,#ln0",{{opacity:.38,filter:"blur(.6px)",duration:.6,ease:"power2.out"}},{T_FAIL + .15:.3f});',
          f'tl.to("#nm0",{{color:"#8A8A84",duration:.4}},{T_FAIL:.3f});tl.to("#nd0",{{opacity:.35,duration:.4}},{T_FAIL:.3f});',
          # live breath wave: calm breathing, then it collapses on "not working"
          f'(()=>{{const o={{p:0}},F={T_FAIL:.3f},a=document.getElementById("wv"),b=document.getElementById("wv2");'
          f'const mk=(t,ph,amp)=>{{let d="";for(let x=18;x<=132;x+=3){{const e=Math.sin(Math.PI*(x-18)/114);'
          f'const y=75+amp*e*Math.sin((x-18)*0.075+ph);d+=(x==18?"M":"L")+x+" "+y.toFixed(2)+" ";}}return d}};'
          f'tl.to(o,{{p:{dur:.3f},duration:{dur:.3f},ease:"none",onUpdate:()=>{{const t=o.p;'
          f'let A=(t<.25?t/.25:1)*(16+10*Math.sin(t*2.6));if(t>F){{const k=Math.min((t-F)/.5,1);A=A*(1-k)+1.6*k}};'
          f'a.setAttribute("d",mk(t,-t*5.2,A));b.setAttribute("d",mk(t,-t*5.2+1.4,A*.55));'
          f'a.style.opacity=t>F?Math.max(.35,1-(t-F)):1}}}},0)}})();',
          # row 2: Anicca
          depth("#row1", t_an - .25), f'tl.to("#spine",{{scaleY:{(RY[1] - RY[0]) / (RY[2] - RY[0]):.3f},duration:.9,ease:"expo.out"}},{t_an - .3:.3f});',
          f'tl.fromTo("#nd1,#nm1",{{opacity:0,y:-16}},{{opacity:1,y:0,duration:.5,ease:"expo.out"}},{t_an - .15:.3f});',
          words_on("#tt1 .t2w", [t_an, t_imp - .1, t_imp], .08, .6),
          f'tl.to("#ga",{{opacity:.85,duration:1}},{t_an:.3f});grow("#dv1",{t_an:.3f},.9);',
          f'tl.to("#ln0",{{opacity:.55,duration:.6}},{t_an:.3f});',
          f'tl.to("#en1",{{strokeDashoffset:0,duration:1.4,ease:"power2.inOut"}},{t_an - .1:.3f});tl.to("#entip",{{opacity:1,duration:.3}},{t_an + 1.1:.3f});',
          f'tl.to("#en2",{{strokeDashoffset:0,duration:1.6,ease:"power2.inOut"}},{t_an + .1:.3f});',
          # the enso turns forever; it speeds up on "constantly moving"
          f'tl.fromTo("#ens",{{rotation:0,svgOrigin:"75 75"}},{{rotation:150,svgOrigin:"75 75",duration:{t_mv[2] - t_an:.2f},ease:"none"}},{t_an:.3f});',
          f'tl.to("#ens",{{rotation:150+300,svgOrigin:"75 75",duration:{dur - t_mv[2]:.2f},ease:"power1.out"}},{t_mv[2]:.3f});',
          f'tl.fromTo("#ens2",{{rotation:0,svgOrigin:"75 75"}},{{rotation:-200,svgOrigin:"75 75",duration:{dur - t_an:.2f},ease:"none"}},{t_an:.3f});',
          sweep(t_imp + .3),
          words_on("#sb2 .s2w", t_ch, .05, .45, 16, 8),
          f'press("#ln1",{t_mv[3]:.3f});',
          # the anxiety moves away (letters land word by word, then drift off to the right and dissolve on "away")
          f'(()=>{{const L=[...document.querySelectorAll("#sb2b .axl")],T={json.dumps(t_ax)};'
          f'const words="THE ANXIETY IS GONNA MOVE AWAY".split(" ");let idx=0;words.forEach((w,i)=>{{for(let k=0;k<w.length+(i<words.length-1&&i!=2?1:0);k++){{'
          f'tl.fromTo(L[idx],{{opacity:0,y:14,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.45,ease:"expo.out"}},T[i]-.05);idx++}}}});'
          f'L.forEach((e,i)=>{{tl.to(e,{{x:90+i*9,y:((i*37)%19)-9,opacity:0,filter:"blur(10px)",duration:1.1,ease:"power2.in"}},{t_ax[5] + .15:.3f}+i*.018)}})}})();',
          f'tl.to("#sb2b",{{color:"#FFFFFF",duration:.1}},0);',
          # row 3 skeleton on "best", the eye on "be the observer"
          f'tl.to("#row2",{{opacity:1,duration:.01}},{t_best - .2:.3f});',
          depth("#ln2,#nd2,#nm2", t_best - .2),
          'tl.set("#tt2",{opacity:1},0);',
          f'tl.to("#spine",{{scaleY:1,duration:.9,ease:"expo.out"}},{t_best - .25:.3f});grow("#dv2",{t_best - .1:.3f},.9);',
          f'tl.to("#row1 #tt1,#row1 #sb2,#ln1,#nm1",{{opacity:.5,duration:.6}},{t_obs[0] - .1:.3f});tl.to("#ga",{{opacity:.25,duration:.6}},{t_obs[0]:.3f});',
          f'tl.fromTo("#tt2",{{z:-300,transformPerspective:1400}},{{z:0,transformPerspective:1400,duration:.9,ease:"expo.out"}},{t_obs[0] - .1:.3f});',
          words_on("#tt2 .t3w", t_obs, .08, .6, 30, 16),
          f'draw("#ey1",{t_obs[0] - .1:.3f},.8);draw("#ey2",{t_obs[1]:.3f},.6);',
          f'tl.to("#eyp",{{opacity:1,duration:.3}},{t_obs[2]:.3f});tl.to("#eyh",{{opacity:.9,duration:.3}},{t_obs[2] + .1:.3f});',
          f'tl.fromTo("#eyp",{{attr:{{r:8.5}}}},{{attr:{{r:10.5}},duration:.9,ease:"sine.inOut",yoyo:true,repeat:3}},{t_obs[2] + .1:.3f});',
          f'tl.fromTo("#eyr",{{attr:{{r:21}},opacity:.9}},{{attr:{{r:68}},opacity:0,duration:1.4,ease:"power2.out",repeat:2,immediateRender:false}},{t_obs[2]:.3f});',
          f'tl.fromTo("#eyr2",{{attr:{{r:21}},opacity:.6}},{{attr:{{r:68}},opacity:0,duration:1.4,ease:"power2.out",repeat:1,immediateRender:false}},{t_obs[2] + .7:.3f});',
          f'tl.to("#gb",{{opacity:1,duration:1}},{t_obs[2]:.3f});',
          sweep(t_obs[2] + .2),
          words_on("#sb3 .s3w", t_det, .05, .45, 16, 8),
          ]
    write(name, body, "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("toolbox_p"); print(stills("toolbox_p"))
