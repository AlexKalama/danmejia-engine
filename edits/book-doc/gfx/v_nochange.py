"""Vertical (9:16) version of g_nochange.py, same words, same cues, same look.
Four cards (house / relationship / bank account / body) in a 2x2 grid, each NO CHANGE; 0:30 timer; PERCEPTION eye;
WHAT YOU HAVE shrinks, WHAT THEY HAVE grows (stacked).  Run with GFX_PORTRAIT=1."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

SL, SW, SCX, SCY = 64, 824, 476, 719     # safe box left / width / centre
CW, CH, GX, GY = 380, 316, 24, 22        # card size, gaps
X0, Y0 = SCX - CW - GX // 2, 314         # grid origin
EYC = 610                                # eye centre y


def card(i, kind, name):
    x = X0 + (i % 2) * (CW + GX); y = Y0 + (i // 2) * (CH + GY)
    inner = (ico(kind, f"i{i}", CW / 2 - 46, 30, 92, WH, 1.25) +
             label("YOUR", 0, 136, f"y{i}", 34, GR, f"width:{CW}px;text-align:center;padding-left:.24em;box-sizing:border-box") +
             T(f"n{i}", escape(name), 0, 182, CW, 44, "yu w", "center") +
             f'<div class="rule" id="cr{i}" style="left:36px;top:248px;width:{CW - 72}px;height:1px;background:rgba(255,255,255,.18)"></div>' +
             f'<div class="a" id="nc{i}" style="left:0;top:260px;width:{CW}px;display:flex;justify-content:center;align-items:center;gap:12px">'
             f'<svg viewBox="0 0 24 24" style="width:40px;height:40px;stroke:{Y};stroke-width:2.4"><g style="stroke-dasharray:1 1">{ICONS["check"]}</g></svg>'
             f'<div class="mm y" style="font-size:34px">NO CHANGE</div></div>')
    return panel(x, y, CW, CH, f"c{i}", inner, top=True)


def build(name="v_nochange", key="nochange"):
    c = Cue(key); dur = c.dur
    sent = [times(c, "Your house didn't change"), times(c, "Your relationship didn't change"),
            times(c, "Your bank account didn't change"), times(c, "Your body didn't change")]
    thirty = times(c, "in those thirty seconds")
    per = times(c, "But your perception did")
    sud = c.at("suddenly")
    yh = times(c, "What you have feels smaller")
    th = times(c, "What they have feels bigger")

    body = [amb_html(SCX, 700, 1200)]
    for i, (k, n) in enumerate([("home", "HOUSE"), ("heart", "RELATIONSHIP"), ("dollar", "BANK ACCOUNT"), ("body", "BODY")]):
        body.append(card(i, k, n))
    # timer under the cards (clock + number, label below)
    ty = Y0 + 2 * CH + GY + 26
    body.append(f'<div class="a" id="tm" style="left:{SL}px;width:{SW}px;top:{ty}px;display:flex;flex-direction:column;align-items:center;gap:8px">'
                f'<div style="display:flex;align-items:center;gap:24px">'
                f'<svg id="tmc" viewBox="0 0 24 24" style="width:64px;height:64px;stroke:{Y};stroke-width:1.6"><g style="stroke-dasharray:1 1">'
                f'<circle class="ln d" pathLength="1" cx="12" cy="12" r="9"/></g><path id="hand" class="ln" d="M12 12V6" style="transform-origin:12px 12px"/></svg>'
                f'<div class="me w" id="tmn" style="font-size:72px;line-height:1;letter-spacing:.01em;font-variant-numeric:tabular-nums">0:00</div></div>'
                f'<div class="mm g" style="font-size:34px;padding-left:.24em">IN THOSE THIRTY SECONDS</div></div>')
    # perception eye
    body.append(gl("eg", SCX, EYC, 800))
    body.append(f'<div class="a" id="scrim" style="inset:0;background:radial-gradient(ellipse at {SCX}px {EYC}px,rgba(8,8,8,.92) 0%,rgba(8,8,8,.75) 30%,rgba(8,8,8,0) 60%);opacity:0"></div>')
    body.append(f'<svg class="a" id="eye" viewBox="0 0 24 24" style="left:{SCX - 160}px;top:{EYC - 160}px;width:320px;height:320px;stroke:{Y};stroke-width:.9">'
                f'<g style="stroke-dasharray:1 1"><path class="ln d" pathLength="1" d="M1.5 12s3.8-7 10.5-7 10.5 7 10.5 7-3.8 7-10.5 7S1.5 12 1.5 12z"/></g>'
                f'<g id="iris"><g style="stroke-dasharray:1 1"><circle class="ln d" pathLength="1" cx="12" cy="12" r="3.6"/></g>'
                f'<circle id="pup" cx="12" cy="12" r="1.5" fill="{Y}" stroke="none"/></g></svg>')
    body.append(T("pc", "PERCEPTION", SL, 814, SW, 88, "ar tx", "center", "white-space:nowrap"))
    # after "suddenly" the eye rises to EYS and the small PERCEPTION label sits under it
    EYS, DY = 372, 372 - EYC
    body.append(label("PERCEPTION", SL, 0, "pcs", 34, Y, f"width:{SW}px;text-align:center;top:{EYS + 74}px;padding-left:.24em;box-sizing:border-box"))
    # what you have (above) / what they have (below), split by a horizontal rule
    body.append(f'<div class="rule" id="vd" style="left:{SCX - 220}px;top:770px;width:440px;height:2px;background:rgba(255,227,0,.5);transform-origin:center"></div>')
    body.append(T("yh", W("WHAT YOU", "", "yw") + "<br>" + W("HAVE", "", "yw"), SL, 548, SW, 92, "yu w", "center", "transform-origin:50% 50%;line-height:.95"))
    body.append(T("th", W("WHAT THEY", "", "tw") + "<br>" + W("HAVE", "", "tw"), SL, 846, SW, 92, "yu w", "center", "transform-origin:50% 50%;line-height:.95"))
    body.append(T("yhl", "FEELS SMALLER", SL, 704, SW, 34, "mm g", "center", "opacity:0;padding-left:.24em;box-sizing:border-box"))
    body.append(T("thl", "FEELS BIGGER", SL, 1066, SW, 34, "mm y", "center", "opacity:0;padding-left:.24em;box-sizing:border-box"))
    body.append(gl("tg", SCX, 933, 800))

    js = [ambient(dur), f'tl.set("#cam",{{transformOrigin:"{SCX}px {SCY}px"}},0);',
          'tl.set(["#eg","#tg"],{opacity:0},0);', 'tl.set("#hand",{stroke:"#FFE300",strokeWidth:1.6},0);']
    for i, s in enumerate(sent):
        tc = s[-1]
        js += [panel_in(f"c{i}", s[0] - .1, .65), ico_in(f"i{i}", s[0] - .05, .9),
               f'blurIn("#y{i}",{s[1] - .1:.3f},.4,12);blurIn("#n{i}",{s[1] - .08:.3f},.5,16);',
               f'grow("#cr{i}",{tc - .25:.3f},.5);',
               f'tl.fromTo("#nc{i}",{{opacity:0,y:14,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.45,ease:"expo.out"}},{tc - .06:.3f});',
               f'draw("#nc{i} .d",{tc - .02:.3f},.4,"expo.out");',
               f'tl.fromTo("#i{i}",{{y:0}},{{y:-6,duration:1.4,ease:"sine.inOut",yoyo:true,repeat:{max(int((per[0] - s[0]) / 1.4), 1)}}},{s[0] + .9:.3f});']
    # timer
    js += [f'blurIn("#tm",{thirty[0] - .08:.3f},.5,16);draw("#tmc .d",{thirty[0] - .05:.3f},.8);',
           f'(()=>{{const o={{v:0}},e=document.querySelector("#tmn");tl.to(o,{{v:30,duration:{max(thirty[3] - thirty[0], .6):.2f},ease:"power2.out",'
           f'onUpdate:()=>{{e.textContent="0:"+String(Math.round(o.v)).padStart(2,"0")}}}},{thirty[0]:.3f});}})();',
           f'tl.fromTo("#hand",{{rotation:0,svgOrigin:"12 12"}},{{rotation:180,svgOrigin:"12 12",duration:{max(thirty[3] - thirty[0], .6):.2f},ease:"power2.out"}},{thirty[0]:.3f});',
           f'tl.to("#tmn",{{color:"#FFE300",duration:.3}},{thirty[2]:.3f});']
    # perception
    cards = '["#c0","#c1","#c2","#c3","#tm"]'
    js += [f'tl.to({cards},{{opacity:.2,filter:"blur(4px)",scale:.96,duration:.6,ease:"power2.out",stagger:.04}},{per[0] - .1:.3f});',
           f'tl.to("#scrim",{{opacity:1,duration:.6}},{per[0] - .1:.3f});',
           f'draw("#eye .d",{per[2] - .25:.3f},.9,"expo.out");tl.fromTo("#eye",{{opacity:0,scale:.75,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.8,ease:"expo.out"}},{per[2] - .25:.3f});',
           f'tl.fromTo("#eg",{{opacity:0,scale:.6}},{{opacity:.9,scale:1,duration:.9}},{per[2]:.3f});',
           f'tl.fromTo("#pc",{{opacity:0,letterSpacing:"0.08em",filter:"blur(16px)"}},{{opacity:1,letterSpacing:"-0.02em",filter:"blur(0px)",duration:.9,ease:"expo.out"}},{per[2] - .08:.3f});',
           f'flash("#eg",{per[3]:.3f});',
           # blink on "did"
           f'tl.to("#eye",{{scaleY:.12,duration:.08,ease:"power2.in"}},{per[3] + .25:.3f});tl.to("#eye",{{scaleY:1,duration:.22,ease:"power2.out"}},{per[3] + .33:.3f});',
           # suddenly: eye shrinks to the top, cards gone
           f'tl.to({cards},{{opacity:0,duration:.5}},{sud - .15:.3f});',
           f'out("#pc",{sud - .15:.3f},.4);',
           f'tl.to("#eye",{{scale:.42,y:{DY},duration:.8,ease:"expo.inOut"}},{sud - .1:.3f});tl.to("#eg",{{scale:.5,y:{DY},opacity:.6,duration:.8,ease:"expo.inOut"}},{sud - .1:.3f});',
           f'blurIn("#pcs",{sud + .45:.3f},.5,10);',
           f'tl.to("#scrim",{{opacity:.6,y:{DY},duration:.6}},{sud:.3f});',
           # what you have (the eye glances down at the upper word, then further down at the lower one)
           f'tl.to("#iris",{{x:-1.6,y:1.6,duration:.5,ease:"power2.inOut"}},{yh[0] - .2:.3f});',
           words_on("#yh .yw", yh[:3]),
           f'tl.fromTo("#vd",{{scaleX:0}},{{scaleX:1,duration:.7,ease:"expo.out"}},{yh[0]:.3f});',
           f'tl.to("#yh",{{scale:.5,color:"#8A8A84",duration:.9,ease:"expo.inOut"}},{yh[4] - .2:.3f});',
           f'tl.fromTo("#yhl",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.6,ease:"expo.out"}},{yh[3]:.3f});',
           # what they have
           f'tl.to("#iris",{{x:1.6,y:3.2,duration:.5,ease:"power2.inOut"}},{th[0] - .2:.3f});',
           words_on("#th .tw", th[:3]),
           f'tl.to("#th",{{scale:1.36,duration:1.0,ease:"expo.out"}},{th[4] - .12:.3f});',
           f'tl.to("#th .tw",{{color:"#FFE300",duration:.4}},{th[4] - .1:.3f});',
           f'tl.fromTo("#tg",{{opacity:0,scale:.5}},{{opacity:1,scale:1.2,duration:1}},{th[4] - .1:.3f});',
           f'tl.fromTo("#thl",{{opacity:0,y:0}},{{opacity:1,y:20,duration:.6,ease:"expo.out"}},{th[3]:.3f});',
           f'tl.to("#th",{{scale:1.42,duration:{max(dur - th[4] - .9, .3):.2f},ease:"none"}},{th[4] + .9:.3f});',
           ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("v_nochange"); print(stills("v_nochange"))
