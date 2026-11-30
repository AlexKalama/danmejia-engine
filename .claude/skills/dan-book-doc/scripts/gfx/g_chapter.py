"""Chapter cards ch1..ch8: CHAPTER 0N label, YU title with a yellow rule wiping under it, a corner-tick frame,
a giant outlined chapter numeral behind. Title comes from cues.json ("N|TITLE"); timings scale for short cards."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *


def build(name="ch1"):
    c = Cue(name); dur = c.dur
    num, title = c.d["title"].split("|", 1); num = int(num)
    k = min(1.0, max(.45, (dur - .35) / 2.4))          # time scale for short cards (ch3 / ch6)
    fs = 110 if len(title) <= 20 else int(110 * 20 / len(title))
    fw, fh = 1380, 470; fx, fy = 960 - fw // 2, 540 - fh // 2 - 10
    T = lambda s: f"{s * k:.3f}"
    body = [
        f'<div class="glow" id="gl" style="left:460px;top:60px;width:1000px;height:960px;opacity:0"></div>',
        f'<div class="a cx ar" id="bgn" style="top:{540-300}px;font-size:560px;color:transparent;-webkit-text-stroke:2px rgba(255,227,0,.2);opacity:0">{num:02d}</div>',
        f'<div class="a" id="fr" style="left:{fx}px;top:{fy}px;width:{fw}px;height:{fh}px">'
        f'<div class="tick" style="left:0;top:0;width:34px;height:34px;border-width:2px 0 0 2px"></div>'
        f'<div class="tick" style="right:0;top:0;width:34px;height:34px;border-width:2px 2px 0 0"></div>'
        f'<div class="tick" style="left:0;bottom:0;width:34px;height:34px;border-width:0 0 2px 2px"></div>'
        f'<div class="tick" style="right:0;bottom:0;width:34px;height:34px;border-width:0 2px 2px 0"></div></div>',
        f'<div class="fs" id="wrap">',
        f'<div class="a cx mm y" id="lab" style="top:{fy+124}px;font-size:26px">CHAPTER {num:02d}</div>',
        f'<div class="a cx" style="top:{fy+192}px"><div style="display:inline-block;position:relative">'
        f'<div class="yu w" id="tt" style="font-size:{fs}px;white-space:nowrap">{spans(title)}</div>'
        f'<div class="rule" id="ru" style="left:0;right:0;bottom:-46px;height:3px;box-shadow:0 0 16px rgba(255,227,0,.45)"></div></div></div>',
        f'<div class="streak" id="stk" style="left:0;top:{fy+192+int(fs*.92)+44}px;width:360px;height:4px"></div>',
        '</div>',
    ]
    js = [
        f'push("#cam",{dur:.2f},1,1.045);',
        f'fadeIn("#gl",0,{T(1.0)});drift("#gl",{dur:.2f},40,-24);',
        f'tl.fromTo("#bgn",{{opacity:0,scale:1.12,filter:"blur(20px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:{T(1.1)},ease:"expo.out"}},0);',
        f'tl.fromTo("#bgn",{{y:12}},{{y:-18,duration:{dur:.2f},ease:"none"}},0);',
        f'tl.fromTo("#fr .tick",{{opacity:0,scale:1.8}},{{opacity:.9,scale:1,duration:{T(.55)},ease:"expo.out",stagger:{T(.04)}}},0);',
        f'tl.fromTo("#fr",{{scale:1.04}},{{scale:1,duration:{T(.7)},ease:"expo.out"}},0);',
        f'tl.fromTo("#lab",{{opacity:0,letterSpacing:"0.55em",filter:"blur(10px)"}},{{opacity:1,letterSpacing:"0.24em",filter:"blur(0px)",duration:{T(.6)},ease:"expo.out"}},{T(.02)});',
        f'letters("#tt span",{T(.1)},{.022 * k:.3f},{T(.5)});',
        f'tl.fromTo("#ru",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:{T(.6)},ease:"expo.inOut"}},{T(.3)});',
        f'tl.set("#stk",{{left:{960-200}}},0);streak("#stk",{T(.42)},-560,560,{T(.7)});',
        f'tl.fromTo("#tt",{{letterSpacing:"-0.03em"}},{{letterSpacing:"-0.015em",duration:{dur:.2f},ease:"none"}},0);',
        f'tl.to("#wrap,#fr,#bgn",{{opacity:0,filter:"blur(16px)",scale:1.03,duration:.35,ease:"power2.in"}},{dur-.35:.3f});',
        f'tl.to("#gl",{{opacity:0,duration:.35}},{dur-.35:.3f});',
    ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    for n in (sys.argv[1:] or [f"ch{i}" for i in range(1, 9)]):
        build(n); render(n); print(stills(n))
