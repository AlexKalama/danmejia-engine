"""The strange equation: THEY HAVE THAT + THEY LOOK HAPPY = MAKING THEM HAPPY -> IF I HAD THAT... I'D BE HAPPY TOO.
Then every term is struck through, and A STORY lands."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

OPW = 120  # operator column


def term(idn, words, cls="w", extra=""):
    """inline-block term with its own strike bar (#idn-s)"""
    return (f'<span class="term" id="{idn}" style="position:relative;display:inline-block;{extra}">{words}'
            f'<i class="strike" id="{idn}-s" style="left:-10px;right:-10px;top:46%;width:auto;transform:scaleX(0)"></i></span>')


def row(idn, y, op, inner, size=78):
    return (f'<div class="a" id="{idn}" style="left:{EX}px;top:{y}px;display:flex;align-items:center;white-space:nowrap">'
            f'<div class="op" id="{idn}-op" style="width:{OPW}px;flex:none;display:flex;justify-content:center">{op}</div>'
            f'<div class="yu w" style="font-size:{size}px">{inner}</div></div>')


EX = 470


def build(name="equation"):
    c = Cue(name); dur = c.dur
    lab_t = times(c, "mind performs this strange equation")
    t_str, t_eq = lab_t[3], lab_t[4]
    r1 = times(c, "They have that"); r2 = times(c, "They look happy")
    r3a = c.at("That must"); r3 = times(c, "making them happy")
    r4 = times(c, "If I had that"); r5 = times(c, "I'd be happy too")
    st = times(c, "But you're looking at the outside of somebody else's life")
    sty = times(c, "creating a story"); sub = times(c, "about what it feels like to live inside it")

    opsym = lambda s: f'<div class="me y" style="font-size:96px;line-height:1">{s}</div>'
    body = [amb_html(960, 480, 1500), gl("sg", 960, 470, 900),
            label("YOUR MIND PERFORMS THIS STRANGE EQUATION", 96, 92, "lab", 24, Y),
            f'<div class="rule" id="lr" style="left:96px;top:130px;width:260px;transform-origin:left"></div>',
            T("big", W("strange", "", "bgw") + " " + W("equation.", "", "bgw"), 0, 430, 1920, 180, "bh y", "center", "line-height:1"),
            ]
    Y1, Y2, YR, Y3, Y4, Y5 = 196, 292, 400, 420, 556, 650
    body.append(row("r1", Y1, "", term("t1", W("THEY HAVE THAT", "", "r1w"))))
    body.append(row("r2", Y2, opsym("+"), term("t2", W("THEY LOOK", "", "r2w") + ' <span class="r2w y" style="display:inline-block">HAPPY</span>')))
    body.append(f'<div class="rule" id="er" style="left:{EX + 20}px;top:{YR}px;width:900px;height:3px;transform-origin:left"></div>')
    body.append(row("r3", Y3, opsym("="), term("t3", W("MAKING THEM", "", "r3w") + ' <span class="r3w y" style="display:inline-block">HAPPY</span>')))
    arrow = (f'<svg id="ar" viewBox="0 0 24 24" style="width:78px;height:78px;stroke:{Y};stroke-width:2.2"><g style="stroke-dasharray:1 1">'
             f'<path class="ln d" pathLength="1" d="M3 12h16M13.5 6l6 6-6 6"/></g></svg>')
    body.append(row("r4", Y4, arrow, term("t4", W("IF I HAD THAT…", "", "r4w"))))
    body.append(row("r5", Y5, "", term("t5", W("I'D BE", "", "r5w") + ' <span class="r5w bh y" style="display:inline-block;font-size:118px">happy</span> ' + W("TOO.", "", "r5w")), 78))
    # outside line
    body.append(T("ol", W("THE", "", "ow") + ' <span class="ow y" style="display:inline-block">OUTSIDE</span> ' +
                  W("OF SOMEBODY ELSE'S LIFE.", "", "ow"), 0, 858, 1920, 62, "yu w", "center"))
    # story
    body.append(T("story", W("a", "", "sw") + " " + W("story", "", "sw"), 0, 286, 1920, 260, "bh y", "center", "line-height:1;text-shadow:0 0 60px rgba(255,227,0,.25)"))
    body.append(f'<div class="rule" id="sr" style="left:760px;top:604px;width:400px;transform-origin:center"></div>')
    body.append(T("sub", W("ABOUT WHAT IT FEELS LIKE", "", "uw") + "<br>" + W("TO LIVE", "", "uw") + ' <span class="uw bh y" style="display:inline-block;font-size:96px">inside</span> ' + W("IT.", "", "uw"),
                  0, 650, 1920, 72, "yu w", "center", "line-height:1.08"))
    body.append(f'<div class="streak" id="stk" style="left:0;top:{YR - 2}px;width:520px"></div>')

    js = [ambient(dur), 'tl.set("#sg",{opacity:0},0);',
          words_on("#lab", [lab_t[0]], .1, .6), f'grow("#lr",{lab_t[0]:.3f},.8);',
          words_on("#big .bgw", [t_str, t_eq], .08, .7, 40, 20),
          f'tl.fromTo("#big",{{scale:1}},{{scale:1.08,duration:{r1[0] - t_str:.2f},ease:"none"}},{t_str:.3f});',
          f'out("#big",{r1[0] - .38:.3f},.32);',
          words_on("#r1 .r1w", r1),
          f'popIn("#r2-op",{r2[0] - .12:.3f});', words_on("#r2 .r2w", r2),
          f'grow("#er",{r3a - .2:.3f},.7);streak("#stk",{r3a - .2:.3f},{EX - 300},{EX + 900},.8);',
          f'popIn("#r3-op",{r3a - .1:.3f});', words_on("#r3 .r3w", r3),
          f'tl.fromTo("#r4-op",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:.5,ease:"expo.out"}},{r4[0] - .12:.3f});draw("#ar .d",{r4[0] - .12:.3f},.5,"expo.out");',
          words_on("#r4 .r4w", r4),
          words_on("#r5 .r5w", r5),
          f'tl.to("#sg",{{opacity:.7,duration:.8}},{r5[2]:.3f});',
          ]
    # strikes, one by one through "But you're looking at the outside of somebody else's life"
    sk = [st[0], st[2], st[5], st[7], st[9]]   # but, looking, outside, somebody, life
    for k, t in enumerate(sk):
        js.append(strike_js(f"t{k + 1}-s", t - .05, .45))
        js.append(f'tl.to("#r{k + 1} .r{k + 1}w",{{opacity:.42,duration:.5}},{t + .1:.3f});')
    js.append(words_on("#ol .ow", st[4:], .06, .5, 24, 10))
    # story
    js += [f'tl.to(["#r1","#r2","#r3","#r4","#r5","#er","#ol"],{{opacity:.0,filter:"blur(10px)",y:-20,duration:.6,ease:"power2.in",stagger:.03}},{sty[0] - .15:.3f});',
           f'tl.to("#lab",{{opacity:.5,duration:.5}},{sty[0]:.3f});',
           f'tl.fromTo("#story .sw",{{opacity:0,scale:1.3,filter:"blur(22px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.8,ease:"expo.out",stagger:{max(sty[2] - sty[1], .1):.2f}}},{sty[1] - .08:.3f});',
           f'tl.to("#sg",{{opacity:1,scale:1.2,duration:1}},{sty[2]:.3f});flash("#sg",{sty[2]:.3f});',
           f'tl.fromTo("#story",{{scale:1}},{{scale:1.05,duration:{dur - sty[1]:.2f},ease:"none"}},{sty[1]:.3f});',
           f'grow("#sr",{sub[0] - .1:.3f},.7);',
           words_on("#sub .uw", sub)]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("equation"); print(stills("equation"))
