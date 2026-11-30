"""Term reveal: HEDONIC / ADAPTATION land on the words, move up, then the definition sentence lands word by word in a panel."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *

SENT = "Human beings are remarkably good at adapting to changes in their circumstances."


def build(name="hedonic"):
    c = Cue(name); dur = c.dur
    t0 = c.at("called"); t_h = c.at("hedonic"); t_a = c.at("adaptation"); t_basic = c.at("basic"); t_simple = c.at("simple")
    words = SENT.split(); tw = [c.at(w) for w in words]
    t_hum = tw[0]
    px, py, pw, ph = 250, 500, 1420, 400
    sent = []
    for i, w in enumerate(words):
        if w == "adapting":
            sent.append(f'<span id="w{i}" style="display:inline-block;position:relative;margin-right:.24em">'
                        f'<span class="bh y" style="font-size:92px;line-height:.9">adapting</span>'
                        f'<span class="rule" id="aru" style="left:0;right:0;bottom:-10px;height:3px"></span></span>')
        else:
            sent.append(f'<span id="w{i}" style="display:inline-block;margin-right:.24em">{escape(w)}</span>')
    body = [
        f'<div class="glow" id="gl" style="left:360px;top:-80px;width:1200px;height:1000px;opacity:0"></div>',
        label("PSYCHOLOGY", 96, 88, "lab", 24), f'<div class="rule" id="lr" style="left:96px;top:126px;width:200px;transform-origin:left"></div>',
        f'<div class="fs" id="wd">'
        f'<div class="a cx ar w" id="h1" style="top:300px;font-size:230px;white-space:nowrap">{spans("HEDONIC")}</div>'
        f'<div class="a cx ar" id="h2" style="top:510px;font-size:200px;white-space:nowrap">{spans("ADAPTATION", "tx")}</div></div>',
        f'<div class="streak" id="stk" style="left:0;top:720px;width:600px"></div>',
        label("THE BASIC IDEA", px + 2, py - 58, "bi", 24),
        f'<div class="rule" id="bir" style="left:{px+300}px;top:{py-46}px;width:{pw-300}px;height:1px;opacity:.5;transform-origin:left"></div>',
        f'<div class="pn top" id="pn" style="left:{px}px;top:{py}px;width:{pw}px;height:{ph}px">{ticks()}'
        f'<div class="a" style="left:70px;top:72px;width:5px;height:{ph-144}px;background:{Y};opacity:.85" id="qb"></div>'
        f'<div class="a yu w" style="left:120px;top:66px;width:{pw-200}px;font-size:74px;line-height:1.18;letter-spacing:-.02em">{"".join(sent)}</div></div>',
    ]
    js = [
        f'push("#cam",{dur:.2f},1,1.05);', f'fadeIn("#gl",0,1.2);',
        f'blurIn("#lab",{t0-.1:.2f});grow("#lr",{t0:.2f});',
        f'letters("#h1 span",{t_h-.1:.2f},.04,.7);',
        f'letters("#h2 span",{t_a-.1:.2f},.035,.7);',
        f'streak("#stk",{t_a+.25:.2f},-620,1940,1.0);',
        f'tl.fromTo("#wd",{{scale:1.04}},{{scale:1,duration:{t_basic-t_h:.2f},ease:"power1.out"}},{t_h:.2f});',
        # make room: words shrink up
        f'tl.to("#wd",{{scale:.52,y:-178,transformOrigin:"960px 300px",duration:1.0,ease:"expo.inOut"}},{t_basic-.15:.2f});',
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
    js.append(f'tl.to("#gl",{{x:-40,y:220,scale:.8,duration:2,ease:"power2.inOut"}},{t_hum:.2f});')
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("hedonic"); print(stills("hedonic"))
