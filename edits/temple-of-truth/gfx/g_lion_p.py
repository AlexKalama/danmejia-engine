"""PORTRAIT (9:16) port of g_lion for the Temple Shorts. Same words, same cue ("lion"), same beats.
Top: the same faceted thin-line lion medallion (dashed ring, tiger stripes on a blurred far layer on "tiger"), centred.
Below it, one centred text stack: WE'RE NOT RUNNING / FROM A LION (struck on "lion") / A TIGER (struck on "tiger"),
a rule, WE'RE NOT TRYING TO MAKE SURE, staying alive (Bodoni yellow) / ALL DAY. + streak. Parallax layers + slow push.
Layout in the safe box x 64-888 / y 288-1600 (GFX_SAFE_CENTER scales it).
Run: cd gfx && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 <venv python> g_lion_p.py"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *
from g_lion import lion_svg, stripes_svg

MX, MY = 476, 650            # medallion centre
S = 0.84                     # medallion scale vs the long-form (lion 600 units -> 470 px)
TX, TW = 64, 824             # centred text column


def build(name="lion_p", key="lion"):
    c = Cue(key); dur = c.dur
    t_we, t_not, t_run = times(c, "We're not running")
    t_from, t_a, t_lion = times(c, "from a lion")
    t_we2 = c.at("we're"); t_a2, t_tiger = times(c, "a tiger")
    tt = times(c, "We're not trying to make sure")
    t_st, t_al, t_all, t_day = times(c, "staying alive all day")
    LS = round(560 * S); FS = round(700 * S)              # lion px, ring/stripe field px
    LX, LY = MX - round(280 * S), MY - round(299 * S)     # lion box (ring centre sits at lion (280,299) like the long-form)
    FX, FY = MX - FS // 2, MY - FS // 2
    strike = lambda i: strk(i, -14, 36, 0, "width:auto;right:-14px;height:8px")
    body = [f'<style>#cam{{transform-origin:540px 842px}}</style>',
            amb_html(476, 820, 1400), gl("gl1", MX, MY + 20, 720), gl("gl2", 476, 1440, 820),
            label("SURVIVAL INSTINCT", 96, 300, "lab", 28, Y),
            '<div class="rule" id="lr" style="left:96px;top:344px;width:300px;transform-origin:left"></div>',
            # far layer: tiger stripes (blurred, slower)
            f'<div class="fs" id="far" style="filter:blur(1.6px)"><svg class="a" viewBox="0 0 700 700" style="left:{FX}px;top:{FY}px;width:{FS}px;height:{FS}px">'
            + stripes_svg() + '</svg></div>',
            # mid layer: ring
            f'<div class="fs" id="mid"><svg class="a" viewBox="0 0 700 700" style="left:{FX}px;top:{FY}px;width:{FS}px;height:{FS}px">'
            f'<circle id="ring" cx="350" cy="350" r="338" fill="none" stroke="#FFFFFF" stroke-width="1.4" stroke-dasharray="2 10" opacity="0"/>'
            f'<circle id="ring2" class="ln" pathLength="1" cx="350" cy="350" r="318" stroke="{Y}" stroke-width="1.6" opacity=".55" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
            '</svg></div>',
            # near layer: the lion
            f'<div class="fs" id="near"><svg class="a" id="lion" viewBox="0 0 600 600" style="left:{LX}px;top:{LY}px;width:{LS}px;height:{LS}px;'
            f'filter:drop-shadow(0 0 10px rgba(255,227,0,.25))">' + lion_svg() + '</svg></div>',
            # centred text stack
            T("l1", W("WE'RE NOT RUNNING", "", "a1"), TX, 994, TW, 58, "yu w", "center", "white-space:nowrap"),
            T("l2", '<span style="position:relative;display:inline-block">' + W("FROM A LION", "", "a2") + strike("s1") + '</span>',
              TX, 1064, TW, 90, "ar w", "center", "white-space:nowrap"),
            T("l3", '<span style="position:relative;display:inline-block">' + W("A TIGER", "", "a3") + strike("s2") + '</span>',
              TX, 1160, TW, 90, "ar w", "center", "white-space:nowrap"),
            '<div class="rule" id="sep" style="left:176px;top:1278px;width:600px;height:1px;opacity:.45;transform-origin:center"></div>',
            T("l4", W("WE'RE NOT TRYING TO MAKE SURE", "", "a4"), TX, 1302, TW, 44, "yu g", "center", "white-space:nowrap"),
            T("l5", W("staying alive", "", "a5"), TX, 1360, TW, 112, "bh", "center", f"white-space:nowrap;color:{Y}"),
            T("l6", W("ALL DAY.", "", "a6"), TX, 1478, TW, 100, "ar w", "center", "white-space:nowrap"),
            '<div class="streak" id="stk" style="left:0;top:1584px;width:420px"></div>',
            ]
    js = [ambient(dur, (1, 1.03)), 'tl.set(["#gl1","#gl2"],{opacity:0},0);',
          words_on("#lab", [0.05], 0, .6), 'grow("#lr",.05,.8);',
          # lion draws in (mane first, then face, eyes last)
          'tl.to("#lion .mo",{strokeDashoffset:0,duration:1.0,ease:"power2.inOut"},0.05);',
          'tl.to("#lion .mr",{strokeDashoffset:0,duration:.9,ease:"expo.out",stagger:{each:.012,from:"start"}},0.15);',
          'tl.to("#lion .fc",{strokeDashoffset:0,duration:.7,ease:"power2.out",stagger:.03},0.3);',
          f'tl.to("#lion .ey",{{strokeDashoffset:0,duration:.4,ease:"power2.out"}},{t_lion - .15:.3f});',
          f'tl.to("#lion .vd,#lion .vd2",{{opacity:1,duration:.3,stagger:.02}},{t_lion - .1:.3f});',
          'tl.fromTo("#lion",{scale:.9,opacity:0},{scale:1,opacity:1,duration:1.2,ease:"expo.out"},0.05);',
          f'tl.fromTo("#gl1",{{opacity:0,scale:.7}},{{opacity:.9,scale:1,duration:1.2,ease:"power2.out"}},{t_lion - .3:.3f});',
          'tl.to("#ring",{opacity:.5,duration:.8},.2);tl.to("#ring2",{strokeDashoffset:0,duration:1.4,ease:"power2.inOut"},.25);',
          f'tl.fromTo("#ring",{{rotation:0,svgOrigin:"350 350"}},{{rotation:40,duration:{dur:.2f},ease:"none"}},0);',
          # parallax: far slow + blurred, near faster
          f'tl.fromTo("#far",{{x:-20,y:10,scale:1.05,transformOrigin:"{MX}px {MY}px"}},{{x:24,y:-8,scale:1,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#mid",{{x:8}},{{x:-12,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{x:12,y:6}},{{x:-22,y:-6,duration:{dur:.2f},ease:"none"}},0);',
          # text: lion
          words_on("#l1 .a1", [t_we, t_not, t_run], .06, .55),
          words_on("#l2 .a2", [t_from, t_a, t_lion], .06, .55),
          strike_js("s1", t_lion + .22, .42), f'press("#l2",{t_lion + .22:.3f});',
          f'dim("#l2",{t_lion + .6:.3f},.45,.6);',
          # tiger: stripes draw behind, lion recedes a little
          words_on("#l3 .a3", [t_a2, t_tiger], .06, .55),
          f'tl.to("#far .ts",{{strokeDashoffset:0,duration:.9,ease:"expo.out",stagger:{{each:.035,from:"edges"}}}},{t_tiger - .3:.3f});',
          f'tl.to("#far .ts",{{fill:"rgba(255,227,0,.16)",duration:.8,ease:"power2.out",stagger:.03}},{t_tiger + .2:.3f});',
          f'tl.to("#lion",{{opacity:.55,duration:.6}},{t_tiger:.3f});',
          strike_js("s2", t_tiger + .3, .42), f'press("#l3",{t_tiger + .3:.3f});',
          f'dim("#l3",{t_tiger + .7:.3f},.45,.6);dim("#l1",{t_tiger + .7:.3f},.55,.6);',
          f'grow("#sep",{tt[0] - .1:.3f},.8);',
          words_on("#l4 .a4", tt, .05, .5, 18, 10),
          # staying alive all day: everything above recedes, the end line lands
          f'tl.to(["#lion","#far"],{{opacity:.22,filter:"blur(3px)",duration:.7,ease:"power2.out"}},{t_st - .2:.3f});',
          f'tl.to("#ring2",{{opacity:.25,duration:.6}},{t_st - .2:.3f});',
          words_on("#l5 .a5", [t_st, t_al], .06, .55),
          words_on("#l6 .a6", [t_all, t_day], .06, .55),
          f'tl.fromTo("#gl2",{{opacity:0,scale:.6}},{{opacity:.9,scale:1,duration:.9,ease:"power2.out"}},{t_st:.3f});',
          f'tl.fromTo("#l5",{{textShadow:"0 0 0px rgba(255,227,0,0)"}},{{textShadow:"0 0 34px rgba(255,227,0,.55)",duration:.6}},{t_al + .1:.3f});',
          f'streak("#stk",{t_day:.3f},-120,620,.7);',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("lion_p"); print(stills("lion_p"))
