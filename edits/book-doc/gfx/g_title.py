"""Series title card: YOUR PERCEPTION IS F*CKING UP YOUR LIFE · EPISODE 01 / WHY YOUR MIND / ALWAYS WANTS MORE.
Two justified Archivo lines (same width), letter staggers, a growing rule, a light streak and a sheen across the yellow line."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *


def build(name="title"):
    c = Cue(name); dur = c.dur
    t_lab = c.at("Because"); t_l1 = c.at("once"); t_l2 = c.at("understand"); t_rule = c.at("mechanism")
    t_shine = c.at("looking"); t_life = c.at("life"); t_diff = c.at("differently")
    L1, L2 = "WHY YOUR MIND", "ALWAYS WANTS MORE"
    y0 = 362
    body = [
        f'<div class="glow" id="gl" style="left:360px;top:{y0-380}px;width:1200px;height:1100px;opacity:0"></div>',
        f'<div class="glow" id="gl2" style="left:1100px;top:{y0+10}px;width:700px;height:520px;opacity:0"></div>',
        f'<div class="a cx mm y" id="lab" style="top:{y0}px;font-size:24px">YOUR PERCEPTION IS F*CKING UP YOUR LIFE &middot; EPISODE 01</div>',
        f'<div class="rule" id="lr1" style="left:{960-640}px;top:{y0+12}px;width:120px;transform-origin:right;opacity:.85"></div>',
        f'<div class="rule" id="lr2" style="left:{960+520}px;top:{y0+12}px;width:120px;transform-origin:left;opacity:.85"></div>',
        f'<div class="a cx ar w" id="l1" style="top:{y0+56}px;font-size:150px;white-space:nowrap">{spans(L1)}</div>',
        f'<div class="a cx ar" id="l2" style="top:{y0+56+148}px;font-size:110px;white-space:nowrap">{spans(L2, "tx")}</div>',
        # sheen copy of line 2 (same span layout so it sits exactly on top)
        f'<div class="a cx ar" id="sh" style="top:{y0+56+148}px;font-size:110px;white-space:nowrap;'
        f'background:linear-gradient(100deg,rgba(255,255,255,0) 44%,rgba(255,255,255,.95) 50%,rgba(255,255,255,0) 56%);'
        f'background-size:250% 100%;background-position:100% 0;-webkit-background-clip:text;background-clip:text;color:transparent">{spans(L2)}</div>',
        f'<div class="rule" id="ru" style="left:160px;top:{y0+56+148+120}px;width:1600px;transform-origin:center"></div>',
        f'<div class="streak" id="stk" style="left:0;top:{y0+56+148+118}px;width:620px"></div>',
        f'<div class="streak" id="stk2" style="left:0;top:{y0+40}px;width:420px;height:4px"></div>',
        f'<div class="a" id="tk" style="left:96px;top:{y0-70}px;width:1728px;height:{56+158+128+150}px">{ticks(0)}</div>',
    ]
    js = [
        f'push("#cam",{dur:.2f},1,1.05);',
        f'fadeIn("#gl",0,1.6);drift("#gl",{dur:.2f},60,-30);',
        f'tl.fromTo("#lab",{{opacity:0,letterSpacing:"0.6em",filter:"blur(12px)"}},{{opacity:1,letterSpacing:"0.24em",filter:"blur(0px)",duration:1.4,ease:"expo.out"}},{t_lab:.2f});',
        f'grow("#lr1",{t_lab+.25:.2f},.9);grow("#lr2",{t_lab+.25:.2f},.9);',
        f'letters("#l1 span",{t_l1-.1:.2f},.045,.8);',
        f'letters("#l2 span",{t_l2-.1:.2f},.035,.8);',
        f'tl.set("#sh",{{opacity:0}},0);tl.set("#sh",{{opacity:1}},{t_l2+.9:.2f});',
        # slow parallax of the two lines
        f'tl.fromTo("#l1",{{x:10}},{{x:-14,duration:{dur:.2f},ease:"none"}},0);',
        f'tl.fromTo("#l2,#sh",{{x:-10}},{{x:14,duration:{dur:.2f},ease:"none"}},0);',
        f'grow("#ru",{t_rule-.05:.2f},1.1);',
        f'streak("#stk",{t_rule+.1:.2f},-640,1940,1.2);',
        f'tl.fromTo("#tk .tick",{{opacity:0,scale:1.6}},{{opacity:.9,scale:1,duration:.7,ease:"expo.out",stagger:.06}},{t_rule:.2f});',
        f'tl.fromTo("#sh",{{backgroundPosition:"100% 0"}},{{backgroundPosition:"0% 0",duration:1.3,ease:"power2.inOut"}},{t_shine:.2f});',
        f'tl.fromTo("#gl2",{{opacity:0,scale:.7}},{{opacity:1,scale:1.15,duration:1.2,ease:"power2.out"}},{t_life:.2f});',
        f'tl.to("#gl2",{{opacity:.45,duration:{max(dur-t_life-1.2,.3):.2f}}},{t_life+1.2:.2f});',
        f'streak("#stk2",{t_diff:.2f},-460,1940,1.0);',
        f'tl.fromTo("#sh",{{backgroundPosition:"0% 0"}},{{backgroundPosition:"100% 0",duration:1.0,ease:"power2.inOut"}},{t_diff+.1:.2f});',
    ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("title"); print(stills("title"))
