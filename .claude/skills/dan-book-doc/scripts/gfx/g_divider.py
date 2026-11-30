"""Section dividers (replace the old chapter cards, Dan 2026-11-20). Same look Dan liked on TIME / COMPARISON:
glow, corner-tick frame, big YU title with a yellow rule wiping under it and a light streak, but NO "chapter" label,
NO number, and every line lands on the word he speaks (Cue timing). Spec in dividers.py."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *
from dividers import DV


def build(name):
    c = Cue(name); dur = c.dur; spec = DV[name]
    main = next(x for x in spec if x[0] == "main"); pre = next((x for x in spec if x[0] == "pre"), None); strike = next((x for x in spec if x[0] == "strike"), None)
    tm = c.at(main[2], after=0) - .05                       # the title lands on its spoken word
    tp = c.at(pre[2], after=0) - .05 if pre else None
    ts = c.at(strike[2], after=0) if strike else None
    title = main[1]; fs = 118 if len(title) <= 14 else int(118 * 14 / len(title))
    fw, fh = 1420, 470; fx, fy = 960 - fw // 2, 540 - fh // 2 - 10
    body = [
        f'<div class="glow" id="gl" style="left:460px;top:60px;width:1000px;height:960px;opacity:0"></div>',
        f'<div class="a" id="fr" style="left:{fx}px;top:{fy}px;width:{fw}px;height:{fh}px">'
        f'<div class="tick" style="left:0;top:0;width:34px;height:34px;border-width:2px 0 0 2px"></div>'
        f'<div class="tick" style="right:0;top:0;width:34px;height:34px;border-width:2px 2px 0 0"></div>'
        f'<div class="tick" style="left:0;bottom:0;width:34px;height:34px;border-width:0 0 2px 2px"></div>'
        f'<div class="tick" style="right:0;bottom:0;width:34px;height:34px;border-width:0 2px 2px 0"></div></div>',
        f'<div class="streak" id="sw" style="left:0;top:0;width:520px;height:1080px;opacity:0;'
        f'background:linear-gradient(90deg,transparent,rgba(255,227,0,.10),rgba(255,255,255,.16),rgba(255,227,0,.10),transparent)"></div>',
        f'<div class="fs" id="wrap">',
        (f'<div class="a cx mm y" id="lab" style="top:{fy+118}px;font-size:26px;opacity:0">{spans(pre[1])}</div>' if pre else ''),
        f'<div class="a cx" style="top:{fy+192}px"><div style="display:inline-block;position:relative">'
        f'<div class="yu w" id="tt" style="font-size:{fs}px;white-space:nowrap">{spans(title)}</div>'
        f'<div class="rule" id="ru" style="left:0;right:0;bottom:-46px;height:3px;box-shadow:0 0 16px rgba(255,227,0,.45)"></div>'
        + (f'<div class="rule" id="sk" style="left:-2%;right:-2%;top:52%;height:{max(6, fs // 14)}px;box-shadow:0 0 18px rgba(255,227,0,.6)"></div>' if strike else '')
        + '</div></div>',
        f'<div class="streak" id="stk" style="left:0;top:{fy+192+int(fs*.92)+44}px;width:360px;height:4px"></div>',
        '</div>',
    ]
    js = [
        f'push("#cam",{dur:.2f},1,1.045);',
        # the transition in: a light sweep crosses the frame while the frame ticks snap in
        f'tl.fromTo("#sw",{{x:-600,opacity:0}},{{x:1960,opacity:1,duration:.9,ease:"power2.inOut"}},0);tl.to("#sw",{{opacity:0,duration:.2}},.75);',
        f'fadeIn("#gl",0,.8);drift("#gl",{dur:.2f},40,-24);',
        f'tl.fromTo("#fr .tick",{{opacity:0,scale:1.8}},{{opacity:.9,scale:1,duration:.55,ease:"expo.out",stagger:.04}},0);',
        f'tl.fromTo("#fr",{{scale:1.04}},{{scale:1,duration:.7,ease:"expo.out"}},0);',
    ]
    if pre:
        js.append(f'tl.fromTo("#lab",{{opacity:0,letterSpacing:"0.55em",filter:"blur(10px)"}},{{opacity:1,letterSpacing:"0.24em",filter:"blur(0px)",duration:.55,ease:"expo.out"}},{max(tp, .05):.3f});')
    js += [
        f'letters("#tt span",{max(tm, .1):.3f},.02,.45);',
        f'tl.fromTo("#ru",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:.6,ease:"expo.inOut"}},{max(tm, .1) + .15:.3f});',
        f'tl.set("#stk",{{left:{960-200}}},0);streak("#stk",{max(tm, .1) + .3:.3f},-560,560,.7);',
        f'tl.fromTo("#tt",{{letterSpacing:"-0.03em"}},{{letterSpacing:"-0.015em",duration:{dur:.2f},ease:"none"}},0);',
    ]
    if strike:
        js.append(f'tl.fromTo("#sk",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:.45,ease:"expo.inOut"}},{ts:.3f});')
    js += [f'tl.to("#wrap,#fr",{{opacity:0,filter:"blur(16px)",scale:1.03,duration:.35,ease:"power2.in"}},{dur-.35:.3f});',
           f'tl.to("#gl",{{opacity:0,duration:.35}},{dur-.35:.3f});']
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    for n in (sys.argv[1:] or list(DV)):
        build(n); render(n); print(stills(n))
