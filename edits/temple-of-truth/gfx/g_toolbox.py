"""Dan: "the breathing is not working. Then you think about Anicca, which is impermanence. You know everything is constantly
changing, everything is constantly moving. So at some point, the anxiety is gonna move away. So the best thing is just be the
observer. Try to detach".
THE TOOLBOX: three numbered rows on a thin spine, each entering from depth (z, blur to sharp) on its words.
01 THE BREATHING (live breath wave; on "not working" it flattens, dims and is struck), 02 ANICCA · IMPERMANENCE (rotating
open ensō; sub-lines on his words; "THE ANXIETY IS GONNA MOVE AWAY" drifts off and dissolves on "away"),
03 BE THE observer. (thin-line eye, glowing pupil, ripples) + TRY TO DETACH. Far/near dust layers, slow orbit + push, sweeps."""
import sys, random, math; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

RY = [205, 445, 690]          # row tops
LX, NX, TX = 372, 300, 566    # lens left, number left, title left


def dust(idn, seed, n, blur, op, rmin, rmax, col="#FFFFFF"):
    r = random.Random(seed)
    c = "".join(f'<circle cx="{r.uniform(-80, 2000):.0f}" cy="{r.uniform(-60, 1140):.0f}" r="{r.uniform(rmin, rmax):.1f}" '
                f'fill="{col if r.random() > .3 else Y}" opacity="{r.uniform(.25, 1) * op:.2f}"/>' for _ in range(n))
    return (f'<div class="fs" id="{idn}" style="filter:blur({blur}px)"><svg class="a" style="left:0;top:0;width:1920px;height:1080px" '
            f'viewBox="0 0 1920 1080">{c}</svg></div>')


def lens(idn, inner, y):
    return (f'<div class="a lens" id="{idn}" style="left:{LX}px;top:{y}px;width:150px;height:150px;border-radius:50%;'
            f'background:radial-gradient(circle at 50% 42%,rgba(255,255,255,.06),rgba(0,0,0,0) 70%);'
            f'box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.16),0 18px 50px rgba(0,0,0,.55)">'
            f'<svg class="a" viewBox="0 0 150 150" style="left:0;top:0;width:150px;height:150px">{inner}</svg></div>')


def build(name="toolbox"):
    c = Cue(name); dur = c.dur
    t_br = times(c, "the breathing is not working")
    t_an = c.at("Anicca"); t_imp = c.at("impermanence")
    t_ch = times(c, "everything is constantly changing")
    t_mv = times(c, "everything is constantly moving")
    t_ax = times(c, "the anxiety is gonna move away")
    t_best = c.at("best")
    t_obs = times(c, "be the observer")
    t_det = times(c, "Try to detach")

    # --- icons (150 unit lens)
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

    def row(k, num, icon, title, subs):
        y = RY[k]
        s = [f'<div class="a row" id="row{k}" style="left:0;top:0;width:1920px;height:1080px">',
             f'<div class="a" id="nd{k}" style="left:{NX - 33}px;top:{y + 69}px;width:12px;height:12px;border-radius:50%;background:{Y};box-shadow:0 0 14px rgba(255,227,0,.8)"></div>',
             f'<div class="a me y" id="nm{k}" style="left:{NX}px;top:{y + 62}px;font-size:26px;letter-spacing:.08em">{num}</div>',
             lens(f"ln{k}", icon, y),
             f'<div class="a" id="tt{k}" style="left:{TX}px;top:{y + 34}px;white-space:nowrap">{title}</div>']
        for j, (sid, html) in enumerate(subs):
            s.append(f'<div class="a mm" id="{sid}" style="left:{TX + 4}px;top:{y + 126 + j * 40}px;font-size:24px;white-space:nowrap">{html}</div>')
        s.append(f'<div class="a" id="dv{k}" style="left:{NX - 30}px;top:{y + 208}px;width:1330px;height:1px;background:linear-gradient(90deg,rgba(255,255,255,.22),rgba(255,255,255,0));transform-origin:left"></div>')
        s.append('</div>')
        return "".join(s)

    t1 = ('<span id="h1" style="position:relative;display:inline-block">' + W("THE BREATHING", "yu w", "t1w")
          + '<i class="strike" id="st1" style="left:-12px;right:-12px;top:44%;width:auto;height:5px;transform:scaleX(0)"></i></span>')
    t1 = f'<div class="yu w" style="font-size:80px">{t1}</div>'
    t2 = (f'<div class="yu" style="font-size:80px"><span class="t2w w" style="display:inline-block">ANICCA</span> '
          f'<span class="t2w y" style="display:inline-block;opacity:.9">&middot;</span> <span class="t2w y" style="display:inline-block">IMPERMANENCE</span></div>')
    t3 = (f'<div class="yu w" style="font-size:80px">{W("BE THE", "", "t3w")} '
          f'<span class="t3w bh y" style="display:inline-block;font-size:104px;line-height:.8;text-shadow:0 0 40px rgba(255,227,0,.3)">observer.</span></div>')
    sub1 = W("IS NOT WORKING", "g", "s1w")
    sub2a = W("EVERYTHING IS CONSTANTLY", "w", "s2w") + ' <span class="s2w y" style="display:inline-block">CHANGING</span>'
    ax = '<span style="display:inline-block;white-space:pre">' + "".join(
        f'<span class="axl" style="display:inline-block;white-space:pre">{escape(ch)}</span>' for ch in "THE ANXIETY IS GONNA MOVE AWAY") + '</span>'
    sub3 = W("TRY TO DETACH", "w", "s3w")

    body = [amb_html(900, 560, 1500), gl("ga", LX + 75, RY[1] + 75, 520), gl("gb", LX + 75, RY[2] + 75, 560),
            dust("far", 11, 150, 2.6, .35, .8, 2.2), dust("mid", 5, 50, 1.0, .45, 1.0, 2.0),
            label("THE TOOLBOX", 128, 118, "lab", 24, Y),
            f'<div class="rule" id="lr" style="left:128px;top:156px;width:200px;transform-origin:left"></div>',
            '<div class="a" id="sweep" style="left:0;top:-200px;width:420px;height:1480px;opacity:0;mix-blend-mode:screen;filter:blur(36px);transform:rotate(14deg);background:linear-gradient(90deg,rgba(255,236,150,0),rgba(255,236,150,.13) 50%,rgba(255,236,150,0))"></div>',
            f'<div class="fs" id="list">',
            f'<div class="a" id="spine" style="left:{NX - 28}px;top:{RY[0] + 75}px;width:2px;height:{RY[2] - RY[0]}px;'
            f'background:linear-gradient(180deg,{Y},rgba(255,227,0,.25));transform-origin:top;box-shadow:0 0 10px rgba(255,227,0,.4)"></div>',
            row(0, "01", wave, t1, [("sb1", sub1)]),
            row(1, "02", ens, t2, [("sb2", sub2a), ("sb2b", ax)]),
            row(2, "03", eye, t3, []),
            '</div>',
            dust("near", 23, 18, 3.5, .5, 2.5, 4.5)]
    body = "".join(body)

    depth = lambda sel, t, d=.9: (f'tl.fromTo("{sel}",{{opacity:0,z:-520,filter:"blur(18px)",transformPerspective:1400}},'
                                  f'{{opacity:1,z:0,filter:"blur(0px)",transformPerspective:1400,duration:{d},ease:"expo.out"}},{t:.3f});')
    sweep = lambda k, t: f'tl.fromTo("#sweep",{{x:-500,opacity:1}},{{x:2100,opacity:1,duration:1.6,ease:"power1.inOut"}},{t:.3f});tl.set("#sweep",{{opacity:0}},{t + 1.6:.3f});'
    T_FAIL = t_br[4] + .02
    js = [ambient(dur, (1, 1.045)), 'tl.set(["#ga","#gb"],{opacity:0},0);',
          # parallax: far drifts slow, mid medium, near fast; the list orbits gently (3D)
          f'tl.fromTo("#far",{{x:30,y:6}},{{x:-40,y:-10,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#mid",{{x:60,y:10}},{{x:-90,y:-14,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{x:160,y:20}},{{x:-240,y:-30,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#list",{{rotationY:-5,rotationX:2,transformPerspective:2200,transformOrigin:"40% 50%"}},{{rotationY:3,rotationX:-1,transformPerspective:2200,duration:{dur:.2f},ease:"sine.inOut"}},0);',
          words_on("#lab", [0.05], .05, .6), 'grow("#lr",.05,.8);',
          f'tl.fromTo("#spine",{{scaleY:0}},{{scaleY:.02,duration:.4}},0.1);',
          # row 1
          depth("#row0", 0.0), 'tl.set(["#row1","#row2"],{opacity:0},0);',
          f'tl.fromTo("#nd0,#nm0",{{opacity:0,x:-16}},{{opacity:1,x:0,duration:.5,ease:"expo.out"}},0.1);',
          words_on("#tt0 .t1w", [t_br[0], t_br[1]], .12, .55),
          f'grow("#dv0",0.2,.9);',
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
          depth("#row1", t_an - .25), f'tl.to("#spine",{{scaleY:.5,duration:.9,ease:"expo.out"}},{t_an - .3:.3f});',
          f'tl.fromTo("#nd1,#nm1",{{opacity:0,x:-16}},{{opacity:1,x:0,duration:.5,ease:"expo.out"}},{t_an - .15:.3f});',
          words_on("#tt1 .t2w", [t_an, t_imp - .1, t_imp], .08, .6),
          f'tl.to("#ga",{{opacity:.85,duration:1}},{t_an:.3f});grow("#dv1",{t_an:.3f},.9);',
          f'tl.to("#ln0",{{opacity:.55,duration:.6}},{t_an:.3f});',
          f'tl.to("#en1",{{strokeDashoffset:0,duration:1.4,ease:"power2.inOut"}},{t_an - .1:.3f});tl.to("#entip",{{opacity:1,duration:.3}},{t_an + 1.1:.3f});',
          f'tl.to("#en2",{{strokeDashoffset:0,duration:1.6,ease:"power2.inOut"}},{t_an + .1:.3f});',
          # the enso turns forever; it speeds up on "constantly moving"
          f'tl.fromTo("#ens",{{rotation:0,svgOrigin:"75 75"}},{{rotation:150,svgOrigin:"75 75",duration:{t_mv[2] - t_an:.2f},ease:"none"}},{t_an:.3f});',
          f'tl.to("#ens",{{rotation:150+300,svgOrigin:"75 75",duration:{dur - t_mv[2]:.2f},ease:"power1.out"}},{t_mv[2]:.3f});',
          f'tl.fromTo("#ens2",{{rotation:0,svgOrigin:"75 75"}},{{rotation:-200,svgOrigin:"75 75",duration:{dur - t_an:.2f},ease:"none"}},{t_an:.3f});',
          sweep(1, t_imp + .3),
          words_on("#sb2 .s2w", t_ch, .05, .45, 16, 8),
          f'press("#ln1",{t_mv[3]:.3f});',
          # the anxiety moves away
          f'(()=>{{const L=[...document.querySelectorAll("#sb2b .axl")],T={json.dumps(t_ax)};let wi=0;'
          f'const words="THE ANXIETY IS GONNA MOVE AWAY".split(" ");let idx=0;words.forEach((w,i)=>{{for(let k=0;k<w.length+(i<words.length-1?1:0);k++){{'
          f'tl.fromTo(L[idx],{{opacity:0,y:14,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.45,ease:"expo.out"}},T[i]-.05);idx++}}}});'
          f'L.forEach((e,i)=>{{tl.to(e,{{x:120+i*14,y:((i*37)%19)-9,opacity:0,filter:"blur(10px)",duration:1.1,ease:"power2.in"}},{t_ax[5] + .15:.3f}+i*.018)}})}})();',
          f'tl.to("#sb2b",{{color:"#FFFFFF",duration:.1}},0);',
          # row 3 skeleton on "best", the eye on "be the observer"
          f'tl.to("#row2",{{opacity:1,duration:.01}},{t_best - .2:.3f});',
          depth("#ln2,#nd2,#nm2", t_best - .2),
          f'tl.set("#tt2",{{opacity:1}},0);',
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
          sweep(2, t_obs[2] + .2),
          ]
    write(name, body, "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("toolbox"); print(stills("toolbox", 12))
