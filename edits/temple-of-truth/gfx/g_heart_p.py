"""PORTRAIT (9:16) port of g_heart.py for the Temple Shorts.  Same cue ("heart"), same words, same beats:
"are you in control of your heart are you in control of your digestion are you in control of all these things like
are you making your heart beat".
Top half: the same thin-line anatomical heart (reused paths from g_heart) centred, drawing in and beating on its own steady
rhythm (lub-dub, glow + ripple every beat), the live ECG strip under it.  Bottom half: the question list on his words
(ARE YOU IN CONTROL OF / pulse icon + YOUR heart? / flowing intestine icon + YOUR digestion? / ALL THESE THINGS ...) as one
left-aligned block centred in the safe box; then it clears and the centred finale ARE YOU MAKING / your heart / beat? lands
while the heart keeps beating by itself.  Far/near dust parallax, light sweep, slow push.
Layout in the safe box x 64-888 / y 288-1600 (GFX_SAFE_CENTER scales it to x 192-888).
Run: cd gfx && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 /Users/aktorking/.ai-video-editor/venv/bin/python g_heart_p.py"""
import sys, random; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *
from g_heart import BODY, OUT, BR, COR

HS = 1.5                           # heart scale (svg box 420 x 480)
HX, HY = round(476 - (220 - 40) * HS), 352
CL = 90                            # left edge of the question list block (widest row ~758 px -> centred on x 476)
L, WD = 64, 824


def pdust(idn, seed, n, blur, op, rmin, rmax):
    r = random.Random(seed)
    c = "".join(f'<circle cx="{r.uniform(-180, 1130):.0f}" cy="{r.uniform(-80, 2240):.0f}" r="{r.uniform(rmin, rmax):.1f}" '
                f'fill="{"#FFFFFF" if r.random() > .3 else Y}" opacity="{r.uniform(.25, 1) * op:.2f}"/>' for _ in range(n))
    return (f'<div class="fs" id="{idn}" style="filter:blur({blur}px)"><svg class="a" style="left:-180px;top:-80px;width:1310px;height:2320px" '
            f'viewBox="-180 -80 1310 2320">{c}</svg></div>')


def build(name="heart_p", cue="heart"):
    c = Cue(cue); dur = c.dur
    q1 = times(c, "are you in control of your heart")
    q2 = times(c, "are you in control of your digestion")
    q3 = times(c, "are you in control of all these things")
    q4 = times(c, "are you making your heart beat")

    ln = lambda d, col, w, cls, op=1: (f'<path class="ln {cls}" pathLength="1" d="{d}" stroke="{col}" stroke-width="{w}" opacity="{op}" '
                                       f'style="stroke-dasharray:1 1;stroke-dashoffset:1"/>')
    heart = (f'<defs><radialGradient id="hf" cx="45%" cy="55%" r="60%"><stop offset="0" stop-color="#FFE300" stop-opacity=".16"/>'
             f'<stop offset="1" stop-color="#FFE300" stop-opacity="0"/></radialGradient></defs>'
             f'<path id="hfill" d="{BODY}" fill="url(#hf)" opacity="0"/>'
             + "".join(ln(d, "rgba(255,227,0,.85)", 1.6, "hc") for d in COR)
             + "".join(ln(d, "#FFFFFF", 2.8, "ho") for d in OUT)
             + "".join(ln(d, "#FFFFFF", 2.4, "hb") for d in BR)
             + '<ellipse cx="157" cy="58" rx="13" ry="4" class="ln hb2" stroke="#fff" stroke-width="2" opacity="0"/>')
    W_, H_ = 420, 480
    hsvg = (f'<div class="a" id="hwrap" style="left:{HX}px;top:{HY}px;width:{W_ * HS:.0f}px;height:{H_ * HS:.0f}px">'
            f'<svg class="a" id="hsv" viewBox="40 0 {W_} {H_}" style="left:0;top:0;width:{W_ * HS:.0f}px;height:{H_ * HS:.0f}px;'
            f'filter:drop-shadow(0 0 10px rgba(255,227,0,.25))"><g id="hg">{heart}</g></svg></div>')
    hcx, hcy = HX + (220 - 40) * HS, HY + 320 * HS
    full = 'class="a" style="left:0;top:0;width:1080px;height:1920px" viewBox="0 0 1080 1920"'
    rip = (f'<svg {full}><ellipse id="rp" cx="{hcx:.0f}" cy="{hcy:.0f}" rx="200" ry="230" fill="none" stroke="{Y}" stroke-width="1.6" opacity="0"/></svg>')
    # ECG strip under the heart
    EX0, EX1, EY = 116, 836, 1092
    ecg = (f'<svg class="a" id="ecg" style="left:0;top:0;width:1080px;height:1920px;opacity:0" viewBox="0 0 1080 1920">'
           f'<path d="M{EX0} {EY} H{EX1}" stroke="rgba(255,255,255,.10)" stroke-width="1" fill="none"/>'
           f'<path id="ecl" d="M{EX0} {EY} H{EX1}" stroke="{Y}" stroke-width="2.6" fill="none" stroke-linejoin="round" '
           f'style="filter:drop-shadow(0 0 6px rgba(255,227,0,.8))"/>'
           f'<circle id="ech" cx="{EX1}" cy="{EY}" r="5.5" fill="#fff" style="filter:drop-shadow(0 0 8px #FFE300)"/></svg>')
    # list icons (inline in their rows)
    IS = "position:relative;flex:none;width:110px;height:110px"
    pulse_ico = (f'<svg id="ic1" viewBox="0 0 110 110" style="{IS}">'
                 f'<circle cx="55" cy="55" r="50" fill="none" stroke="rgba(255,255,255,.16)" stroke-width="1.5"/>'
                 f'<path class="ln" d="M12 58 H38 L46 34 L58 80 L67 46 L73 58 H98" stroke="rgba(255,255,255,.3)" stroke-width="2"/>'
                 f'<path id="ic1f" class="ln" pathLength="1" d="M12 58 H38 L46 34 L58 80 L67 46 L73 58 H98" stroke="{Y}" stroke-width="3" '
                 f'style="stroke-dasharray:.3 .7;filter:drop-shadow(0 0 5px #FFE300)"/></svg>')
    GUT = "M18 26 H80 C96 26 96 46 80 46 H30 C14 46 14 66 30 66 H80 C96 66 96 86 80 86 H22"
    gut_ico = (f'<svg id="ic2" viewBox="0 0 110 110" style="{IS}">'
               f'<circle cx="55" cy="55" r="50" fill="none" stroke="rgba(255,255,255,.16)" stroke-width="1.5"/>'
               f'<path id="ic2a" class="ln" pathLength="1" d="{GUT}" stroke="#fff" stroke-width="2.2" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
               f'<path id="ic2f" class="ln" pathLength="1" d="{GUT}" stroke="{Y}" stroke-width="3.2" '
               f'style="stroke-dasharray:.16 .84;stroke-dashoffset:0;opacity:0;filter:drop-shadow(0 0 5px #FFE300)"/></svg>')
    yw = lambda t, cls, extra="": f'<span class="{cls}" style="display:inline-block;{extra}">{escape(t)}</span>'
    big = "font-size:88px;line-height:.8;text-shadow:0 0 40px rgba(255,227,0,.3)"
    row = lambda idn, top, icon, inner: (f'<div class="a" id="{idn}" style="left:{CL}px;top:{top}px;display:flex;align-items:center;gap:22px">'
                                         f'{icon}{inner}</div>')
    ctr = lambda idn, top, inner, cls, extra="": f'<div class="a {cls}" id="{idn}" style="left:{L}px;top:{top}px;width:{WD}px;text-align:center;white-space:nowrap;{extra}">{inner}</div>'
    body = [f'<style>#cam{{transform-origin:540px 880px}}</style>',
            amb_html(476, 860, 1400), gl("gh", hcx, hcy, 760), gl("g2", 476, 1340, 900),
            pdust("far", 13, 160, 2.6, .35, .8, 2.2),
            label("THE BODY", L + 8, 300, "lab", 28, Y),
            f'<div class="rule" id="lr" style="left:{L + 8}px;top:344px;width:190px;transform-origin:left"></div>',
            '<div class="fs" id="hlay">', rip, hsvg, ecg, '</div>',
            # phase A: the question list
            '<div class="fs" id="pa">',
            f'<div class="a yu w" id="qa" style="left:{CL}px;top:1146px;font-size:56px;white-space:nowrap">{W("ARE YOU IN CONTROL OF", "", "qaw")}</div>',
            row("r1", 1222, pulse_ico, f'<div class="yu w" id="i1" style="font-size:56px;white-space:nowrap">'
                                       f'{yw("YOUR", "i1w")} {yw("heart?", "i1w bh y", big)}</div>'),
            row("r2", 1362, gut_ico, f'<div class="yu w" id="i2" style="font-size:56px;white-space:nowrap">'
                                     f'{yw("YOUR", "i2w")} {yw("digestion?", "i2w bh y", big)}</div>'),
            f'<div class="a mm g" id="i3" style="left:{CL + 4}px;top:1508px;font-size:30px;white-space:nowrap">'
            f'{W("ALL THESE THINGS", "", "i3w")} <span class="i3w" style="display:inline-block">&hellip;</span></div>',
            '</div>',
            # phase B: the centred finale
            '<div class="fs" id="pb">',
            ctr("fa", 1160, W("ARE YOU MAKING", "", "fw"), "yu w", "font-size:72px"),
            ctr("fb", 1262, f'{yw("your", "fw")} {yw("heart", "fw")}', "bh y", "font-size:128px;line-height:1;text-shadow:0 0 50px rgba(255,227,0,.3)"),
            ctr("fc", 1406, yw("beat?", "fw"), "bh y", "font-size:128px;line-height:1;text-shadow:0 0 50px rgba(255,227,0,.3)"),
            '</div>',
            '<div class="a" id="sweep" style="left:0;top:-300px;width:420px;height:2600px;opacity:0;mix-blend-mode:screen;filter:blur(36px);'
            'transform:rotate(14deg);background:linear-gradient(90deg,rgba(255,236,150,0),rgba(255,236,150,.13) 50%,rgba(255,236,150,0))"></div>',
            pdust("near", 37, 18, 3.5, .5, 2.5, 4.5)]

    B0, P = 0.55, 0.84   # first beat, beat period (~71 bpm), independent of his words (same as the long-form)
    nb = int((dur - B0) / P) + 1
    js = [ambient(dur, (1, 1.035)), 'tl.set(["#gh","#g2"],{opacity:0},0);',
          f'tl.fromTo("#far",{{x:20,y:10}},{{x:-30,y:-14,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{x:90,y:30}},{{x:-130,y:-40,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#hlay",{{x:-10,y:6}},{{x:10,y:-8,duration:{dur:.2f},ease:"sine.inOut"}},0);',
          f'tl.fromTo("#hwrap",{{rotationY:-14,transformPerspective:1600}},{{rotationY:10,transformPerspective:1600,duration:{dur:.2f},ease:"sine.inOut"}},0);',
          f'tl.fromTo("#pa,#pb",{{x:8}},{{x:-8,duration:{dur:.2f},ease:"none"}},0);',
          words_on("#lab", [0.05], .05, .6), 'grow("#lr",.05,.8);',
          # the heart draws in, depth blur to sharp
          f'tl.fromTo("#hwrap",{{opacity:0,scale:.82,filter:"blur(16px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:1.1,ease:"expo.out"}},0.0);',
          f'tl.to("#hg .ho",{{strokeDashoffset:0,duration:1.1,ease:"power2.inOut",stagger:.06}},0.05);',
          f'tl.to("#hg .hb",{{strokeDashoffset:0,duration:.7,ease:"power2.out",stagger:.08}},0.6);tl.to("#hg .hb2",{{opacity:1,duration:.4}},.8);',
          f'tl.to("#hg .hc",{{strokeDashoffset:0,duration:1.0,ease:"power2.out",stagger:.07}},0.7);',
          f'tl.to("#hfill",{{opacity:1,duration:.8}},.6);tl.to("#gh",{{opacity:.6,duration:1}},.3);',
          f'tl.to("#ecg",{{opacity:.75,duration:.6}},.4);',
          # heartbeat: its own steady rhythm (lub-dub), glow + ripple every beat
          f'(()=>{{const hb=gsap.timeline({{repeat:{nb - 1}}});'
          f'hb.to("#hsv",{{scale:1.065,duration:.09,ease:"power2.out",transformOrigin:"50% 62%"}},0)'
          f'.to("#hsv",{{scale:.99,duration:.12,ease:"power2.in"}},.09).to("#hsv",{{scale:1.035,duration:.08,ease:"power2.out"}},.21)'
          f'.to("#hsv",{{scale:1,duration:.36,ease:"power2.out"}},.29).to({{}},{{duration:{P - .65:.2f}}},.65);'
          f'hb.fromTo("#gh",{{scale:1.12}},{{scale:1,duration:.5,ease:"power2.out"}},0);'
          f'hb.fromTo("#rp",{{attr:{{rx:200,ry:230}},opacity:.55}},{{attr:{{rx:360,ry:400}},opacity:0,duration:.75,ease:"power2.out",immediateRender:false}},0);'
          f'tl.add(hb,{B0});}})();',
          # live ECG strip, spikes exactly on the beats
          f'(()=>{{const o={{p:0}},a=document.getElementById("ecl"),h=document.getElementById("ech"),X0={EX0},X1={EX1},Y0={EY},V=230,B={B0},P={P};'
          f'const e=t=>{{if(t<B-.2)return 0;const p=((t-B)%P+P)%P;'
          f'if(p<.025)return -p/.025*62; if(p<.05)return -62+(p-.025)/.025*84; if(p<.075)return 22-(p-.05)/.025*22;'
          f'if(p>.22&&p<.36)return -10*Math.sin((p-.22)/.14*Math.PI); if(p>P-.12&&p<P-.04)return -5*Math.sin((p-P+.12)/.08*Math.PI);return 0}};'
          f'tl.to(o,{{p:{dur:.3f},duration:{dur:.3f},ease:"none",onUpdate:()=>{{const t=o.p;let d="";'
          f'for(let x=X0;x<=X1;x+=2){{const ta=t-(X1-x)/V+.05;d+=(x==X0?"M":"L")+x+" "+(Y0+e(ta)).toFixed(1)+" "}}'
          f'a.setAttribute("d",d);h.setAttribute("cy",(Y0+e(t+.05)).toFixed(1))}}}},0)}})();',
          # Q1: heart
          words_on("#qa .qaw", q1[:5], .06, .5, 26, 12),
          f'tl.fromTo("#ic1",{{opacity:0,scale:.6,filter:"blur(8px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.6,ease:"back.out(2)"}},{q1[5] - .15:.3f});',
          f'tl.fromTo("#ic1f",{{strokeDashoffset:1}},{{strokeDashoffset:-{(dur - q1[5]) / .9:.0f},duration:{dur - q1[5]:.2f},ease:"none"}},{q1[5]:.3f});',
          words_on("#i1 .i1w", q1[5:], .06, .6, 30, 14),
          f'tl.fromTo(document.querySelectorAll("#i1 .i1w")[1],{{scale:1.25,transformOrigin:"0% 60%"}},{{scale:1,duration:.7,ease:"expo.out"}},{q1[6] - .06:.3f});',
          # Q2: digestion (the repeat of "are you in control of" pulses the line)
          f'press("#qa",{q2[0] + .5:.3f});tl.to("#i1",{{opacity:.55,duration:.5}},{q2[5] - .1:.3f});tl.to("#ic1",{{opacity:.5,duration:.5}},{q2[5] - .1:.3f});',
          f'tl.fromTo("#ic2",{{opacity:0,scale:.6,filter:"blur(8px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.6,ease:"back.out(2)"}},{q2[5] - .2:.3f});',
          f'draw("#ic2a",{q2[5] - .2:.3f},.9);tl.to("#ic2f",{{opacity:1,duration:.3}},{q2[6] + .3:.3f});',
          f'tl.fromTo("#ic2f",{{strokeDashoffset:0}},{{strokeDashoffset:-{(dur - q2[6]) / 1.4:.2f},duration:{dur - q2[6]:.2f},ease:"none"}},{q2[6]:.3f});',
          words_on("#i2 .i2w", q2[5:], .06, .6, 30, 14),
          f'tl.fromTo(document.querySelectorAll("#i2 .i2w")[1],{{scale:1.25,transformOrigin:"0% 60%"}},{{scale:1,duration:.7,ease:"expo.out"}},{q2[6] - .06:.3f});',
          f'tl.to("#g2",{{opacity:.5,duration:1}},{q2[6]:.3f});',
          # Q3: all these things
          f'press("#qa",{q3[0] + .2:.3f});tl.to("#i2",{{opacity:.55,duration:.5}},{q3[5] - .1:.3f});tl.to("#ic2",{{opacity:.5,duration:.5}},{q3[5] - .1:.3f});',
          words_on("#i3 .i3w", q3[5:] + [q3[7] + .15], .06, .5, 18, 10),
          # Q4: are you making your heart beat? (the heart keeps its own rhythm)
          f'tl.to("#pa > *",{{opacity:0,y:-24,filter:"blur(14px)",duration:.4,ease:"power2.in",stagger:.03}},{q4[0] - .45:.3f});',
          words_on("#pb .fw", q4, .06, .6, 34, 16),
          f'tl.fromTo("#fc .fw",{{scale:1.3}},{{scale:1,duration:.8,ease:"expo.out",immediateRender:false}},{q4[5] - .06:.3f});',
          f'tl.to("#ecg",{{opacity:1,duration:.6}},{q4[2]:.3f});tl.to("#gh",{{opacity:1,duration:.8}},{q4[4]:.3f});',
          f'tl.fromTo("#sweep",{{x:-600,opacity:1}},{{x:1300,opacity:1,duration:1.6,ease:"power1.inOut"}},{q4[5] - .2:.3f});',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    assert PORTRAIT and SAFE_CENTER, "run with GFX_PORTRAIT=1 GFX_SAFE_CENTER=1"
    build(); render("heart_p"); print(stills("heart_p", 8))
