"""Two statements on two dark panels: SOMETHING IS MISSING  =/=  I BECAME ACCUSTOMED ... ALREADY HERE."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *


def build(name="missing"):
    c = Cue(name); dur = c.dur
    t_imp0 = c.at("That is"); t_imp = c.at("important")
    t_huge = c.at("huge"); t_diff1 = c.at("difference")
    ls_t = times(c, "Something is missing from my life"); t_some, t_miss = ls_t[0], ls_t[2]
    rs_t = times(c, "I became accustomed to something that is already here"); t_i, t_alr, t_here = rs_t[0], rs_t[7], rs_t[8]
    bl_t = times(c, "But the mind doesn't always tell you the difference"); t_but, t_mind, t_diff2 = bl_t[0], bl_t[2], bl_t[8]

    PY, PH, PW = 168, 584, 776
    LX, RX = 96, 1920 - 96 - PW
    pad = 64
    body = [amb_html(960, 520, 1400),
            # opening line
            T("op", f'<span class="w" id="op1" style="display:inline-block">THAT IS</span> '
                    f'<span class="bh y" id="op2" style="display:inline-block;font-size:150px;margin-left:16px">important.</span>',
              0, 420, 1920, 96, "yu w", "center"),
            ]
    # panels
    lin = (ico("x", "ix", pad - 10, 62, 92, GR, 1.4) +
           label("01", pad + 110, 96, "ln1", 24, GR) +
           f'<div class="rule" id="lr1" style="left:{pad}px;top:186px;width:{PW - 2 * pad}px;background:rgba(138,138,132,.55);transform-origin:left"></div>' +
           T("ls", W("SOMETHING IS MISSING FROM MY LIFE.", "", "lw"),
             pad, 262, PW - 2 * pad, 82, "yu", "left", "color:#C9C9C2;line-height:.98"))
    rin = (ico("check", "ic", pad - 8, 62, 92, Y, 1.6) +
           label("02", pad + 110, 96, "ln2", 24, Y) +
           f'<div class="rule" id="rr1" style="left:{pad}px;top:186px;width:{PW - 2 * pad}px;transform-origin:left"></div>' +
           T("rs", W("I BECAME ACCUSTOMED TO SOMETHING THAT IS", "", "rw") +
             '<div id="rk" class="bh y" style="font-size:94px;margin-top:22px;white-space:nowrap;letter-spacing:-.02em">' + W("already here.", "", "rk") + '</div>',
             pad, 236, PW - 2 * pad, 64, "yu w", "left", "line-height:.98"))
    body += [panel(LX, PY, PW, PH, "pl", lin, top=False), panel(RX, PY, PW, PH, "pr", rin, top=True)]
    # not-equal sign, drawn
    nx, ny = 960, PY + PH / 2
    body.append(gl("neqg", nx, ny, 560))
    body.append(f'<svg class="a" id="neq" viewBox="0 0 120 120" style="left:{nx - 60}px;top:{ny - 60}px;width:120px;height:120px;stroke:{Y};stroke-width:9">'
                f'<g style="stroke-dasharray:1 1"><path class="ln d" pathLength="1" d="M18 44h84"/><path class="ln d" pathLength="1" d="M18 78h84"/>'
                f'<path class="ln d" pathLength="1" d="M80 12L40 108"/></g></svg>')
    # bottom line
    body.append(T("bl", W("THE MIND DOESN'T ALWAYS TELL YOU THE", "", "bw") + ' <span class="bw bh y" style="display:inline-block;font-size:74px">difference.</span>',
                  0, PY + PH + 60, 1920, 56, "yu w", "center"))
    body.append(f'<div class="streak" id="stk" style="left:0;top:{PY - 40}px;width:520px"></div>')

    js = [ambient(dur),
          f'tl.fromTo("#op1",{{opacity:0,y:24,filter:"blur(14px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.5,ease:"expo.out"}},{max(t_imp0 - .05, 0):.3f});',
          f'tl.fromTo("#op2",{{opacity:0,scale:1.3,filter:"blur(18px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.7,ease:"expo.out"}},{t_imp - .08:.3f});',
          f'tl.fromTo("#op",{{scale:1}},{{scale:1.06,duration:{t_huge - t_imp0:.2f},ease:"none"}},{t_imp0:.3f});',
          f'out("#op",{t_huge - .42:.3f},.4);',
          # panels on "huge", neq on "difference"
          panel_in("pl", t_huge - .05, .7), panel_in("pr", t_huge + .12, .7),
          f'grow("#lr1",{t_huge + .2:.3f},.8);grow("#rr1",{t_huge + .35:.3f},.8);',
          f'blurIn("#ln1",{t_huge + .3:.3f});blurIn("#ln2",{t_huge + .45:.3f});',
          f'draw("#neq .d",{t_diff1 - .1:.3f},.75,"expo.out");tl.fromTo("#neq",{{opacity:0,scale:.6,rotation:-20}},{{opacity:1,scale:1,rotation:0,duration:.7,ease:"back.out(2)"}},{t_diff1 - .1:.3f});',
          f'tl.fromTo("#neqg",{{opacity:0,scale:.5}},{{opacity:.6,scale:1,duration:.8,ease:"power2.out"}},{t_diff1:.3f});',
          f'streak("#stk",{t_diff1:.3f},-500,1900,.9);',
          # left statement
          words_on("#ls .lw", ls_t),
          ico_in("ix", t_miss - .05, .7),
          f'tl.to("#pl",{{boxShadow:"0 22px 60px rgba(0,0,0,.6), inset 0 0 0 1px rgba(255,255,255,.16)",duration:.5}},{t_some:.3f});',
          # right statement
          words_on("#rs .rw", rs_t[:7]),
          words_on("#rk .rk", rs_t[7:], .08, .7, 40, 16),
          ico_in("ic", t_here - .05, .6),
          f'tl.to("#pr",{{boxShadow:"0 22px 80px rgba(255,227,0,.14), inset 0 0 0 1px rgba(255,227,0,.35)",duration:.6}},{t_here:.3f});',
          f'tl.to("#pl",{{opacity:.75,duration:.6}},{t_i:.3f});',
          # soften + glow
          f'tl.to(["#pl","#pr"],{{opacity:.5,filter:"blur(2.5px)",scale:.97,duration:1.1,ease:"power2.inOut"}},{t_mind - .1:.3f});',
          words_on("#bl .bw", bl_t[1:]),
          f'tl.to("#neq",{{scale:1.35,filter:"drop-shadow(0 0 22px rgba(255,227,0,.9))",duration:.8,ease:"expo.out"}},{t_diff2 - .1:.3f});',
          f'tl.to("#neqg",{{opacity:1,scale:1.5,duration:1.0,ease:"power2.out"}},{t_diff2 - .1:.3f});',
          f'flash("#neqg",{t_diff2:.3f});',
          f'tl.to("#neq",{{rotation:6,duration:{max(dur - t_diff2, .5):.2f},ease:"sine.inOut"}},{t_diff2 + .6:.3f});',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("missing"); print(stills("missing"))
