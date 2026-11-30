"""VERTICAL (9:16) two statements, same look as g_missing, re-laid out for Shorts:
THAT IS / important.  ->  panel 01 SOMETHING IS MISSING FROM MY LIFE. (top)  =/=  panel 02 I BECAME ACCUSTOMED ... already here. (below)
->  THE MIND DOESN'T ALWAYS TELL YOU THE difference.  Every word lands on its spoken word via Cue("missing").
Run: GFX_PORTRAIT=1 python3 v_missing.py"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

SAFE_C = (476, 719)


def build(name="v_missing", key="missing"):
    c = Cue(key); dur = c.dur
    t_imp0 = c.at("That is"); t_imp = c.at("important")
    t_huge = c.at("huge"); t_diff1 = c.at("difference")
    ls_t = times(c, "Something is missing from my life"); t_some, t_miss = ls_t[0], ls_t[2]
    rs_t = times(c, "I became accustomed to something that is already here"); t_i, t_alr, t_here = rs_t[0], rs_t[7], rs_t[8]
    bl_t = times(c, "But the mind doesn't always tell you the difference"); t_but, t_mind, t_diff2 = bl_t[0], bl_t[2], bl_t[8]

    PW, LX = 776, SAFE_C[0] - 776 // 2          # panels 88..864
    P1Y, P1H = 312, 236
    P2Y, P2H = 636, 318
    pad = 48
    body = [f'<style>#cam{{transform-origin:{SAFE_C[0]}px {SAFE_C[1]}px}}</style>',
            amb_html(476, 700, 1100),
            # opening line, stacked
            T("op", f'<span class="w" id="op1" style="display:inline-block">THAT IS</span><br>'
                    f'<span class="bh y" id="op2" style="display:inline-block;font-size:120px;margin-top:10px">important.</span>',
              64, 590, 824, 96, "yu w", "center"),
            ]
    # panels (header: icon + number + rule, then the statement)
    lin = (ico("x", "ix", pad - 10, 18, 70, GR, 1.4) +
           label("01", pad + 84, 38, "ln1", 34, GR) +
           f'<div class="rule" id="lr1" style="left:{pad}px;top:100px;width:{PW - 2 * pad}px;background:rgba(138,138,132,.55);transform-origin:left"></div>' +
           T("ls", W("SOMETHING IS MISSING FROM MY LIFE.", "", "lw"),
             pad, 124, PW - 2 * pad, 52, "yu", "left", "color:#C9C9C2;line-height:.98"))
    rin = (ico("check", "ic", pad - 8, 18, 70, Y, 1.6) +
           label("02", pad + 84, 38, "ln2", 34, Y) +
           f'<div class="rule" id="rr1" style="left:{pad}px;top:100px;width:{PW - 2 * pad}px;transform-origin:left"></div>' +
           T("rs", W("I BECAME ACCUSTOMED TO SOMETHING THAT IS", "", "rw") +
             '<div id="rk" class="bh y" style="font-size:84px;margin-top:16px;white-space:nowrap;letter-spacing:-.02em">' + W("already here.", "", "rk") + '</div>',
             pad, 124, PW - 2 * pad, 48, "yu w", "left", "line-height:.98"))
    body += [panel(LX, P1Y, PW, P1H, "pl", lin, top=False), panel(LX, P2Y, PW, P2H, "pr", rin, top=True)]
    # not-equal sign, drawn, in the gap between the panels
    nx, ny = SAFE_C[0], (P1Y + P1H + P2Y) / 2
    NS = 84
    body.append(gl("neqg", nx, ny, 460))
    body.append(f'<svg class="a" id="neq" viewBox="0 0 120 120" style="left:{nx - NS / 2:.0f}px;top:{ny - NS / 2:.0f}px;width:{NS}px;height:{NS}px;stroke:{Y};stroke-width:9">'
                f'<g style="stroke-dasharray:1 1"><path class="ln d" pathLength="1" d="M18 44h84"/><path class="ln d" pathLength="1" d="M18 78h84"/>'
                f'<path class="ln d" pathLength="1" d="M80 12L40 108"/></g></svg>')
    # bottom line, two lines
    body.append(T("bl", W("THE MIND DOESN'T ALWAYS TELL", "", "bw") + '<br>' + W("YOU THE", "", "bw") +
                  ' <span class="bw bh y" style="display:inline-block;font-size:66px">difference.</span>',
                  64, P2Y + P2H + 30, 824, 44, "yu w", "center", "line-height:1.12"))
    body.append(f'<div class="streak" id="stk" style="left:0;top:{ny - 3:.0f}px;width:520px"></div>')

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
          f'streak("#stk",{t_diff1:.3f},-520,370,.9);',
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
    build(); render("v_missing"); print(stills("v_missing"))
