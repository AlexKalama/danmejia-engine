"""Dan: "are you in control of your heart are you in control of your digestion are you in control of all these things like
are you making your heart beat".
A thin-line anatomical heart (body, auricles, aorta + branches, vena cava, pulmonary trunk, coronary vessels) draws in and
beats on its own steady rhythm from start to end (lub-dub, glow + ripple each beat), a live ECG strip under it.
Right column on his words: ARE YOU IN CONTROL OF / YOUR heart? / YOUR digestion? (flowing intestine line icon) /
ALL THESE THINGS; then ARE YOU MAKING / your heart / beat? while the heart keeps beating by itself."""
import sys, random; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

HX, HY, HS = 207, 160, 1.5        # heart svg left/top and scale (svg box 420 x 480)
CX0 = 900                          # right column left


def dust(idn, seed, n, blur, op, rmin, rmax):
    r = random.Random(seed)
    c = "".join(f'<circle cx="{r.uniform(-80, 2000):.0f}" cy="{r.uniform(-60, 1140):.0f}" r="{r.uniform(rmin, rmax):.1f}" '
                f'fill="{"#FFFFFF" if r.random() > .3 else Y}" opacity="{r.uniform(.25, 1) * op:.2f}"/>' for _ in range(n))
    return (f'<div class="fs" id="{idn}" style="filter:blur({blur}px)"><svg class="a" style="left:0;top:0;width:1920px;height:1080px" '
            f'viewBox="0 0 1920 1080">{c}</svg></div>')


BODY = ("M128 196 C96 214 84 262 96 306 C112 364 170 420 270 452 C302 440 320 400 328 352 C336 300 332 246 306 214 "
        "C292 198 270 190 250 194 C224 198 204 186 182 186 C162 186 144 188 128 196 Z")
OUT = [  # main outlines (white)
    BODY,
    "M128 196 C104 186 92 160 104 140 C114 124 136 126 146 140",                       # right auricle
    "M306 214 C326 200 342 206 344 222 C346 238 334 248 324 250",                       # left auricle
    "M186 190 C182 140 186 96 214 72 C244 46 296 52 314 86 C322 102 322 124 318 156",  # aorta outer
    "M222 188 C220 150 224 120 240 106 C258 92 280 96 288 112 C294 124 294 140 292 160",  # aorta inner
    "M146 140 L144 58 M170 150 L168 62",                                                 # superior vena cava
    "M236 196 C238 170 250 150 268 140 C284 132 302 132 318 138 M262 212 C266 188 278 172 294 168 C306 164 318 166 330 170",  # pulmonary trunk
    "M318 138 C326 142 332 156 330 170",
]
BR = ["M206 80 C202 60 198 44 196 24 M222 70 C220 52 218 38 218 22",                  # aortic branches
      "M240 62 C240 46 240 34 242 20 M252 60 C254 46 256 34 258 22",
      "M268 60 C274 46 280 34 288 24 M280 66 C288 54 296 44 304 36"]
COR = ["M250 198 C246 240 258 300 284 372 C292 396 294 420 284 442",                     # anterior interventricular
       "M262 272 C282 280 302 290 320 304", "M272 330 C254 346 236 362 216 384",
       "M150 222 C128 262 122 302 138 342 C158 382 196 412 236 430",
       "M118 292 C128 300 136 312 140 324", "M300 240 C312 256 320 276 324 296"]


def build(name="heart"):
    c = Cue(name); dur = c.dur
    q1 = times(c, "are you in control of your heart")
    q2 = times(c, "are you in control of your digestion")
    q3 = times(c, "are you in control of all these things")
    q4 = times(c, "are you making your heart beat")

    ln = lambda d, col, w, cls, op=1: (f'<path class="ln {cls}" pathLength="1" d="{d}" stroke="{col}" stroke-width="{w}" opacity="{op}" '
                                       f'style="stroke-dasharray:1 1;stroke-dashoffset:1"/>')
    heart = (f'<defs><radialGradient id="hf" cx="45%" cy="55%" r="60%"><stop offset="0" stop-color="#FFE300" stop-opacity=".16"/>'
             f'<stop offset="1" stop-color="#FFE300" stop-opacity="0"/></radialGradient></defs>'
             f'<path id="hfill" d="{BODY}" fill="url(#hf)" opacity="0"/>'
             + "".join(ln(d, "rgba(255,227,0,.85)", 1.5, "hc") for d in COR)
             + "".join(ln(d, "#FFFFFF", 2.6, "ho") for d in OUT)
             + "".join(ln(d, "#FFFFFF", 2.2, "hb") for d in BR)
             + '<ellipse cx="157" cy="58" rx="13" ry="4" class="ln hb2" stroke="#fff" stroke-width="2" opacity="0"/>')
    W_, H_ = 420, 480
    hsvg = (f'<div class="a" id="hwrap" style="left:{HX}px;top:{HY}px;width:{W_ * HS:.0f}px;height:{H_ * HS:.0f}px">'
            f'<svg class="a" id="hsv" viewBox="40 0 {W_} {H_}" style="left:0;top:0;width:{W_ * HS:.0f}px;height:{H_ * HS:.0f}px;'
            f'filter:drop-shadow(0 0 10px rgba(255,227,0,.25))"><g id="hg">{heart}</g></svg></div>')
    hcx, hcy = HX + (220 - 40) * HS, HY + 320 * HS
    rip = (f'<svg class="a" style="left:0;top:0;width:1920px;height:1080px" viewBox="0 0 1920 1080">'
           f'<ellipse id="rp" cx="{hcx:.0f}" cy="{hcy:.0f}" rx="200" ry="230" fill="none" stroke="{Y}" stroke-width="1.6" opacity="0"/></svg>')
    # ECG strip
    EX0, EX1, EY = 170, 770, 935
    ecg = (f'<svg class="a" id="ecg" style="left:0;top:0;width:1920px;height:1080px;opacity:0" viewBox="0 0 1920 1080">'
           f'<path d="M{EX0} {EY} H{EX1}" stroke="rgba(255,255,255,.10)" stroke-width="1" fill="none"/>'
           f'<path id="ecl" d="M{EX0} {EY} H{EX1}" stroke="{Y}" stroke-width="2.4" fill="none" stroke-linejoin="round" '
           f'style="filter:drop-shadow(0 0 6px rgba(255,227,0,.8))"/>'
           f'<circle id="ech" cx="{EX1}" cy="{EY}" r="5" fill="#fff" style="filter:drop-shadow(0 0 8px #FFE300)"/></svg>')
    # small icons for the list
    pulse_ico = (f'<svg class="a" id="ic1" viewBox="0 0 110 110" style="left:{CX0}px;top:425px;width:96px;height:96px">'
                 f'<circle cx="55" cy="55" r="50" fill="none" stroke="rgba(255,255,255,.16)" stroke-width="1.5"/>'
                 f'<path class="ln" d="M12 58 H38 L46 34 L58 80 L67 46 L73 58 H98" stroke="rgba(255,255,255,.3)" stroke-width="2"/>'
                 f'<path id="ic1f" class="ln" pathLength="1" d="M12 58 H38 L46 34 L58 80 L67 46 L73 58 H98" stroke="{Y}" stroke-width="3" '
                 f'style="stroke-dasharray:.3 .7;filter:drop-shadow(0 0 5px #FFE300)"/></svg>')
    GUT = "M18 26 H80 C96 26 96 46 80 46 H30 C14 46 14 66 30 66 H80 C96 66 96 86 80 86 H22"
    gut_ico = (f'<svg class="a" id="ic2" viewBox="0 0 110 110" style="left:{CX0}px;top:595px;width:96px;height:96px">'
               f'<circle cx="55" cy="55" r="50" fill="none" stroke="rgba(255,255,255,.16)" stroke-width="1.5"/>'
               f'<path id="ic2a" class="ln" pathLength="1" d="{GUT}" stroke="#fff" stroke-width="2.2" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
               f'<path id="ic2f" class="ln" pathLength="1" d="{GUT}" stroke="{Y}" stroke-width="3.2" '
               f'style="stroke-dasharray:.16 .84;stroke-dashoffset:0;opacity:0;filter:drop-shadow(0 0 5px #FFE300)"/></svg>')
    TX = CX0 + 124
    yw = lambda t, cls, extra="": f'<span class="{cls}" style="display:inline-block;{extra}">{escape(t)}</span>'
    body = [amb_html(760, 560, 1500), gl("gh", hcx, hcy, 760), gl("g2", 1300, 560, 900),
            dust("far", 13, 150, 2.6, .35, .8, 2.2),
            label("THE BODY", 128, 118, "lab", 24, Y),
            f'<div class="rule" id="lr" style="left:128px;top:156px;width:170px;transform-origin:left"></div>',
            '<div class="fs" id="hlay">', rip, hsvg, ecg, '</div>',
            # phase A
            '<div class="fs" id="pa">',
            f'<div class="a yu w" id="qa" style="left:{CX0}px;top:300px;font-size:58px;white-space:nowrap">{W("ARE YOU IN CONTROL OF", "", "qaw")}</div>',
            pulse_ico, gut_ico,
            f'<div class="a yu w" id="i1" style="left:{TX}px;top:412px;font-size:58px;white-space:nowrap">'
            f'{yw("YOUR", "i1w")} {yw("heart?", "i1w bh y", "font-size:104px;line-height:.8;text-shadow:0 0 40px rgba(255,227,0,.3)")}</div>',
            f'<div class="a yu w" id="i2" style="left:{TX}px;top:582px;font-size:58px;white-space:nowrap">'
            f'{yw("YOUR", "i2w")} {yw("digestion?", "i2w bh y", "font-size:104px;line-height:.8;text-shadow:0 0 40px rgba(255,227,0,.3)")}</div>',
            f'<div class="a mm g" id="i3" style="left:{CX0 + 4}px;top:752px;font-size:26px;white-space:nowrap">'
            f'{W("ALL THESE THINGS", "", "i3w")} <span class="i3w" style="display:inline-block">&hellip;</span></div>',
            '</div>',
            # phase B
            '<div class="fs" id="pb">',
            f'<div class="a yu w" id="fa" style="left:{CX0}px;top:300px;font-size:72px;white-space:nowrap">{W("ARE YOU MAKING", "", "fw")}</div>',
            f'<div class="a bh y" id="fb" style="left:{CX0 - 6}px;top:392px;font-size:136px;line-height:1;white-space:nowrap;text-shadow:0 0 50px rgba(255,227,0,.3)">'
            f'{yw("your", "fw")} {yw("heart", "fw")}</div>',
            f'<div class="a bh y" id="fc" style="left:{CX0 - 6}px;top:546px;font-size:136px;line-height:1;white-space:nowrap;text-shadow:0 0 50px rgba(255,227,0,.3)">'
            f'{yw("beat?", "fw")}</div>',
            '</div>',
            '<div class="a" id="sweep" style="left:0;top:-200px;width:420px;height:1480px;opacity:0;mix-blend-mode:screen;filter:blur(36px);'
            'transform:rotate(14deg);background:linear-gradient(90deg,rgba(255,236,150,0),rgba(255,236,150,.13) 50%,rgba(255,236,150,0))"></div>',
            dust("near", 37, 16, 3.5, .5, 2.5, 4.5)]

    B0, P = 0.55, 0.84   # first beat, beat period (~71 bpm), independent of his words
    nb = int((dur - B0) / P) + 1
    js = [ambient(dur, (1, 1.035)), 'tl.set(["#gh","#g2"],{opacity:0},0);',
          f'tl.fromTo("#far",{{x:30}},{{x:-40,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{x:150,y:10}},{{x:-220,y:-20,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#hlay",{{x:-14,y:6}},{{x:16,y:-8,duration:{dur:.2f},ease:"sine.inOut"}},0);',
          f'tl.fromTo("#hwrap",{{rotationY:-14,transformPerspective:1600}},{{rotationY:10,transformPerspective:1600,duration:{dur:.2f},ease:"sine.inOut"}},0);',
          f'tl.fromTo("#pa,#pb",{{x:10}},{{x:-10,duration:{dur:.2f},ease:"none"}},0);',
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
          f'hb.fromTo("#rp",{{attr:{{rx:200,ry:230}},opacity:.55}},{{attr:{{rx:380,ry:420}},opacity:0,duration:.75,ease:"power2.out",immediateRender:false}},0);'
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
          f'tl.fromTo(document.querySelectorAll("#i1 .i1w")[1],{{scale:1.25}},{{scale:1,duration:.7,ease:"expo.out"}},{q1[6] - .06:.3f});',
          # Q2: digestion (the repeat of "are you in control of" pulses the line)
          f'press("#qa",{q2[0] + .5:.3f});tl.to("#i1",{{opacity:.55,duration:.5}},{q2[5] - .1:.3f});tl.to("#ic1",{{opacity:.5,duration:.5}},{q2[5] - .1:.3f});',
          f'tl.fromTo("#ic2",{{opacity:0,scale:.6,filter:"blur(8px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.6,ease:"back.out(2)"}},{q2[5] - .2:.3f});',
          f'draw("#ic2a",{q2[5] - .2:.3f},.9);tl.to("#ic2f",{{opacity:1,duration:.3}},{q2[6] + .3:.3f});',
          f'tl.fromTo("#ic2f",{{strokeDashoffset:0}},{{strokeDashoffset:-{(dur - q2[6]) / 1.4:.2f},duration:{dur - q2[6]:.2f},ease:"none"}},{q2[6]:.3f});',
          words_on("#i2 .i2w", q2[5:], .06, .6, 30, 14),
          f'tl.fromTo(document.querySelectorAll("#i2 .i2w")[1],{{scale:1.25}},{{scale:1,duration:.7,ease:"expo.out"}},{q2[6] - .06:.3f});',
          f'tl.to("#g2",{{opacity:.5,duration:1}},{q2[6]:.3f});',
          # Q3: all these things
          f'press("#qa",{q3[0] + .2:.3f});tl.to("#i2",{{opacity:.55,duration:.5}},{q3[5] - .1:.3f});tl.to("#ic2",{{opacity:.5,duration:.5}},{q3[5] - .1:.3f});',
          words_on("#i3 .i3w", q3[5:] + [q3[7] + .15], .06, .5, 18, 10),
          # Q4: are you making your heart beat? (the heart keeps its own rhythm)
          f'tl.to("#pa > *",{{opacity:0,y:-24,filter:"blur(14px)",duration:.4,ease:"power2.in",stagger:.03}},{q4[0] - .45:.3f});',
          words_on("#pb .fw", q4, .06, .6, 34, 16),
          f'tl.fromTo("#fc .fw",{{scale:1.3}},{{scale:1,duration:.8,ease:"expo.out",immediateRender:false}},{q4[5] - .06:.3f});',
          f'tl.to("#ecg",{{opacity:1,duration:.6}},{q4[2]:.3f});tl.to("#gh",{{opacity:1,duration:.8}},{q4[4]:.3f});',
          f'tl.fromTo("#sweep",{{x:-500,opacity:1}},{{x:2100,opacity:1,duration:1.6,ease:"power1.inOut"}},{q4[5] - .2:.3f});',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("heart"); print(stills("heart", 12))
