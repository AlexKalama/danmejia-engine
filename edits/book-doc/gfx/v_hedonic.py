"""Vertical (1080x1920) term reveal: HEDONIC / ADAPTATION land on the words in the middle of the safe column, shrink up,
then the definition sentence lands word by word in a tall panel. Same look and cue timing as g_hedonic.py."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *

SENT = "Human beings are remarkably good at adapting to changes in their circumstances."
SX, SW, CXS = 84, 784, 476                     # safe column (64-888) minus the 5 % camera push, push origin = safe centre


def build(name="v_hedonic"):
    c = Cue("hedonic"); dur = c.dur
    t0 = c.at("called"); t_h = c.at("hedonic"); t_a = c.at("adaptation"); t_basic = c.at("basic"); t_simple = c.at("simple")
    words = SENT.split(); tw = [c.at(w) for w in words]
    t_hum = tw[0]
    px, py, pw, ph = SX, 650, SW, 460
    sent = []
    for i, w in enumerate(words):
        if w == "adapting":
            sent.append(f'<span id="w{i}" style="display:inline-block;position:relative;margin-right:.24em">'
                        f'<span class="bh y" style="font-size:74px;line-height:.9">adapting</span>'
                        f'<span class="rule" id="aru" style="left:0;right:0;bottom:-10px;height:3px"></span></span>')
        else:
            sent.append(f'<span id="w{i}" style="display:inline-block;margin-right:.24em">{escape(w)}</span>')
    body = [
        f'<div class="glow" id="gl" style="left:{CXS-600}px;top:180px;width:1200px;height:1000px;opacity:0"></div>',
        label("PSYCHOLOGY", SX, 314, "lab", 34), f'<div class="rule" id="lr" style="left:{SX}px;top:364px;width:260px;transform-origin:left"></div>',
        f'<div class="fs" id="wd">'
        f'<div class="a ar w" id="h1" style="left:{SX}px;width:{SW}px;text-align:center;top:570px;font-size:112px;white-space:nowrap">{spans("HEDONIC")}</div>'
        f'<div class="a ar" id="h2" style="left:{SX}px;width:{SW}px;text-align:center;top:680px;font-size:88px;white-space:nowrap">{spans("ADAPTATION", "tx")}</div></div>',
        f'<div class="streak" id="stk" style="left:0;top:800px;width:600px"></div>',
        label("THE BASIC IDEA", px, py - 70, "bi", 34),
        f'<div class="rule" id="bir" style="left:{px+420}px;top:{py-54}px;width:{pw-420}px;height:1px;opacity:.5;transform-origin:left"></div>',
        f'<div class="pn top" id="pn" style="left:{px}px;top:{py}px;width:{pw}px;height:{ph}px">{ticks()}'
        f'<div class="a" style="left:48px;top:64px;width:5px;height:{ph-128}px;background:{Y};opacity:.85" id="qb"></div>'
        f'<div class="a yu w" style="left:86px;top:56px;width:{pw-130}px;font-size:56px;line-height:1.2;letter-spacing:-.02em">{"".join(sent)}</div></div>',
    ]
    js = [
        f'tl.set("#cam",{{transformOrigin:"{CXS}px 719px"}},0);push("#cam",{dur:.2f},1,1.05);', f'fadeIn("#gl",0,1.2);',
        f'blurIn("#lab",{t0-.1:.2f});grow("#lr",{t0:.2f});',
        f'letters("#h1 span",{t_h-.1:.2f},.04,.7);',
        f'letters("#h2 span",{t_a-.1:.2f},.035,.7);',
        f'streak("#stk",{t_a+.25:.2f},-620,1100,1.0);',
        f'tl.fromTo("#wd",{{scale:1.04}},{{scale:1,duration:{t_basic-t_h:.2f},ease:"power1.out"}},{t_h:.2f});',
        # make room: words shrink up
        f'tl.to("#wd",{{scale:.8,y:-160,transformOrigin:"{CXS}px 570px",duration:1.0,ease:"expo.inOut"}},{t_basic-.15:.2f});',
        f'blurIn("#bi",{c.at("idea", after=0)-.05:.2f});grow("#bir",{c.at("idea", after=0):.2f},.9);',
        f'tl.fromTo("#bir",{{opacity:.5}},{{opacity:.9,duration:.3}},{t_simple:.2f});',
        panel_in("pn", t_hum - .35, .7),
        f'wipeUp("#qb",{t_hum-.1:.2f},.8);',
    ]
    for i, t in enumerate(tw):
        js.append(f'blurIn("#w{i}",{t-.06:.2f},.45,16);')
    ia = words.index("adapting")
    js.append(f'grow("#aru",{tw[ia]+.15:.2f},.6);tl.set("#aru",{{transformOrigin:"left"}},0);')
    js.append(f'tl.fromTo("#w{ia}",{{textShadow:"0 0 0px rgba(255,227,0,0)"}},{{textShadow:"0 0 30px rgba(255,227,0,.55)",duration:.6}},{tw[ia]:.2f});')
    js.append(f'tl.to("#gl",{{x:0,y:200,scale:.8,duration:2,ease:"power2.inOut"}},{t_hum:.2f});')
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("v_hedonic"); print(stills("v_hedonic"))
