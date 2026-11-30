"""Four cards (house / relationship / bank account / body) each NO CHANGE; 0:30 timer; PERCEPTION eye;
WHAT YOU HAVE shrinks, WHAT THEY HAVE grows."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

CW, CH, GAP, CY = 396, 440, 48, 282


def card(i, kind, name):
    x = 96 + i * (CW + GAP)
    inner = (ico(kind, f"i{i}", CW / 2 - 66, 58, 132, WH, 1.25) +
             label("YOUR", 0, 230, f"y{i}", 22, GR, f"width:{CW}px;text-align:center;padding-left:.24em;box-sizing:border-box") +
             T(f"n{i}", escape(name), 0, 266, CW, 44, "yu w", "center") +
             f'<div class="rule" id="cr{i}" style="left:40px;top:350px;width:{CW - 80}px;height:1px;background:rgba(255,255,255,.18)"></div>' +
             f'<div class="a" id="nc{i}" style="left:0;top:368px;width:{CW}px;display:flex;justify-content:center;align-items:center;gap:12px">'
             f'<svg viewBox="0 0 24 24" style="width:40px;height:40px;stroke:{Y};stroke-width:2.4"><g style="stroke-dasharray:1 1">{ICONS["check"]}</g></svg>'
             f'<div class="mm y" style="font-size:24px">NO CHANGE</div></div>')
    return panel(x, CY, CW, CH, f"c{i}", inner, top=True)


def build(name="nochange"):
    c = Cue(name); dur = c.dur
    sent = [times(c, "Your house didn't change"), times(c, "Your relationship didn't change"),
            times(c, "Your bank account didn't change"), times(c, "Your body didn't change")]
    thirty = times(c, "in those thirty seconds")
    per = times(c, "But your perception did")
    sud = c.at("suddenly")
    yh = times(c, "What you have feels smaller")
    th = times(c, "What they have feels bigger")

    body = [amb_html(960, 460, 1400)]
    for i, (k, n) in enumerate([("home", "HOUSE"), ("heart", "RELATIONSHIP"), ("dollar", "BANK ACCOUNT"), ("body", "BODY")]):
        body.append(card(i, k, n))
    # timer under the cards
    body.append(f'<div class="a" id="tm" style="left:0;width:1920px;top:{CY + CH + 64}px;display:flex;justify-content:center;align-items:center;gap:26px">'
                f'<svg id="tmc" viewBox="0 0 24 24" style="width:64px;height:64px;stroke:{Y};stroke-width:1.6"><g style="stroke-dasharray:1 1">'
                f'<circle class="ln d" pathLength="1" cx="12" cy="12" r="9"/></g><path id="hand" class="ln" d="M12 12V6" style="transform-origin:12px 12px"/></svg>'
                f'<div class="me w" id="tmn" style="font-size:72px;letter-spacing:.01em;font-variant-numeric:tabular-nums">0:00</div>'
                f'<div class="mm g" style="font-size:24px">IN THOSE THIRTY SECONDS</div></div>')
    # perception eye
    body.append(gl("eg", 960, 470, 900))
    body.append(f'<div class="a" id="scrim" style="inset:0;background:radial-gradient(ellipse at 50% 46%,rgba(8,8,8,.92) 0%,rgba(8,8,8,.75) 40%,rgba(8,8,8,0) 75%);opacity:0"></div>')
    body.append(f'<svg class="a" id="eye" viewBox="0 0 24 24" style="left:{960 - 170}px;top:{470 - 170}px;width:340px;height:340px;stroke:{Y};stroke-width:.9">'
                f'<g style="stroke-dasharray:1 1"><path class="ln d" pathLength="1" d="M1.5 12s3.8-7 10.5-7 10.5 7 10.5 7-3.8 7-10.5 7S1.5 12 1.5 12z"/></g>'
                f'<g id="iris"><g style="stroke-dasharray:1 1"><circle class="ln d" pathLength="1" cx="12" cy="12" r="3.6"/></g>'
                f'<circle id="pup" cx="12" cy="12" r="1.5" fill="{Y}" stroke="none"/></g></svg>')
    body.append(T("pc", "PERCEPTION", 0, 690, 1920, 150, "ar tx", "center"))
    body.append(label("PERCEPTION", 0, 0, "pcs", 24, Y, "width:1920px;text-align:center;top:268px;padding-left:.24em;box-sizing:border-box"))
    # what you have / what they have
    body.append(f'<div class="rule" id="vd" style="left:959px;top:420px;width:2px;height:330px;background:rgba(255,227,0,.5);transform-origin:center top"></div>')
    body.append(T("yh", W("WHAT YOU", "", "yw") + "<br>" + W("HAVE", "", "yw"), 560 - 400, 500, 800, 92, "yu w", "center", "transform-origin:50% 50%;line-height:.95"))
    body.append(T("th", W("WHAT THEY", "", "tw") + "<br>" + W("HAVE", "", "tw"), 1360 - 400, 500, 800, 92, "yu w", "center", "transform-origin:50% 50%;line-height:.95"))
    body.append(T("yhl", "FEELS SMALLER", 160, 650, 800, 26, "mm g", "center", "opacity:0"))
    body.append(T("thl", "FEELS BIGGER", 960, 760, 800, 26, "mm y", "center", "opacity:0"))
    body.append(gl("tg", 1360, 590, 900))

    js = [ambient(dur), 'tl.set(["#eg","#tg"],{opacity:0},0);', 'tl.set("#hand",{stroke:"#FFE300",strokeWidth:1.6},0);']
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
           f'tl.fromTo("#pc",{{opacity:0,letterSpacing:"0.12em",filter:"blur(16px)"}},{{opacity:1,letterSpacing:"-0.02em",filter:"blur(0px)",duration:.9,ease:"expo.out"}},{per[2] - .08:.3f});',
           f'flash("#eg",{per[3]:.3f});',
           # blink on "did"
           f'tl.to("#eye",{{scaleY:.12,duration:.08,ease:"power2.in"}},{per[3] + .25:.3f});tl.to("#eye",{{scaleY:1,duration:.22,ease:"power2.out"}},{per[3] + .33:.3f});',
           # suddenly: eye shrinks to the top, cards gone
           f'tl.to({cards},{{opacity:0,duration:.5}},{sud - .15:.3f});',
           f'out("#pc",{sud - .15:.3f},.4);',
           f'tl.to("#eye",{{scale:.42,y:-300,duration:.8,ease:"expo.inOut"}},{sud - .1:.3f});tl.to("#eg",{{scale:.5,y:-300,opacity:.6,duration:.8,ease:"expo.inOut"}},{sud - .1:.3f});',
           f'blurIn("#pcs",{sud + .45:.3f},.5,10);',
           f'tl.to("#scrim",{{opacity:.6,duration:.6}},{sud:.3f});',
           # what you have
           f'tl.to("#iris",{{x:-3.4,duration:.5,ease:"power2.inOut"}},{yh[0] - .2:.3f});',
           words_on("#yh .yw", yh[:3]),
           f'tl.fromTo("#vd",{{scaleY:0}},{{scaleY:1,duration:.7,ease:"expo.out"}},{yh[0]:.3f});',
           f'tl.to("#yh",{{scale:.5,color:"#8A8A84",duration:.9,ease:"expo.inOut"}},{yh[4] - .2:.3f});',
           f'tl.fromTo("#yhl",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.6,ease:"expo.out"}},{yh[3]:.3f});',
           # what they have
           f'tl.to("#iris",{{x:3.4,duration:.5,ease:"power2.inOut"}},{th[0] - .2:.3f});',
           words_on("#th .tw", th[:3]),
           f'tl.to("#th",{{scale:1.36,duration:1.0,ease:"expo.out"}},{th[4] - .12:.3f});',
           f'tl.to("#th .tw",{{color:"#FFE300",duration:.4}},{th[4] - .1:.3f});',
           f'tl.fromTo("#tg",{{opacity:0,scale:.5}},{{opacity:1,scale:1.2,duration:1}},{th[4] - .1:.3f});',
           f'tl.fromTo("#thl",{{opacity:0,y:0}},{{opacity:1,y:20,duration:.6,ease:"expo.out"}},{th[3]:.3f});',
           f'tl.to("#th",{{scale:1.42,duration:{max(dur - th[4] - .9, .3):.2f},ease:"none"}},{th[4] + .9:.3f});',
           ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("nochange"); print(stills("nochange"))
