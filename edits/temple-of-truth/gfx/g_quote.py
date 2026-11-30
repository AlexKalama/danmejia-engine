"""Ash: "eleanor roosevelt says no one can make you feel inferior without your consent".
Book-style quote card: a large Bodoni-H yellow quote mark lands from depth, the attribution (growing rule + tracked
ELEANOR ROOSEVELT) lands on her name, then the quote word by word on his words, inferior / consent in Bodoni-H italic yellow.
A light sweep runs across the finished quote; far dust + a blurred far closing mark drift against the near text; slow push."""
import sys, random; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

QX, Y1, LH = 360, 350, 126


def dust(idn, seed, n, blur, op, rmin, rmax):
    r = random.Random(seed)
    c = "".join(f'<circle cx="{r.uniform(-80, 2000):.0f}" cy="{r.uniform(-60, 1140):.0f}" r="{r.uniform(rmin, rmax):.1f}" '
                f'fill="{"#FFFFFF" if r.random() > .3 else Y}" opacity="{r.uniform(.25, 1) * op:.2f}"/>' for _ in range(n))
    return (f'<div class="fs" id="{idn}" style="filter:blur({blur}px)"><svg class="a" style="left:0;top:0;width:1920px;height:1080px" '
            f'viewBox="0 0 1920 1080">{c}</svg></div>')


LINES = [[("NO", 0), ("ONE", 0), ("CAN", 0), ("MAKE", 0), ("YOU", 0)],
         [("FEEL", 0), ("inferior", 1), ("WITHOUT", 0)],
         [("YOUR", 0), ("consent.", 1)]]


def quote(idn, overlay=False):
    out = []
    for k, ln in enumerate(LINES):
        ws = []
        for w, b in ln:
            st = "display:inline-block;" + ("font-size:132px;line-height:.7;" if b else "")
            cls = ("bh " + ("" if overlay else "y")) if b else ("yu " + ("" if overlay else "w"))
            if overlay: st += "color:transparent;"
            elif b: st += "text-shadow:0 0 40px rgba(255,227,0,.28);"
            ws.append(f'<span class="{"" if overlay else "qw "}{cls}" style="{st}">{escape(w)}</span>')
        bg = ('background:linear-gradient(100deg,rgba(255,255,255,0) 42%,rgba(255,255,255,.9) 50%,rgba(255,255,255,0) 58%);'
              'background-size:260% 100%;background-position:100% 0;-webkit-background-clip:text;background-clip:text;') if overlay else ""
        out.append(f'<div class="a yu" style="left:{QX}px;top:{Y1 + k * LH}px;font-size:100px;white-space:nowrap;{bg}">{" ".join(ws)}</div>')
    return f'<div class="fs" id="{idn}">{"".join(out)}</div>'


def build(name="quote"):
    c = Cue(name); dur = c.dur
    t_el = c.at("eleanor"); t_ro = c.at("roosevelt")
    tq = times(c, "no one can make you feel inferior without your consent")
    t_end = tq[-1] + .25
    AY = Y1 + 3 * LH + 40
    body = [amb_html(860, 520, 1500), gl("gq", QX - 70, Y1 + 10, 560), gl("gc", 1180, Y1 + 2 * LH + 60, 620),
            dust("far", 31, 140, 2.6, .35, .8, 2.2),
            f'<div class="fs" id="farq" style="filter:blur(5px);opacity:0"><div class="a bh y" style="left:1430px;top:520px;font-size:560px;line-height:1;opacity:.10">&rdquo;</div></div>',
            f'<div class="fs" id="qm"><div class="a bh y" id="qmk" style="left:{QX - 200}px;top:{Y1 - 190}px;font-size:420px;line-height:1;'
            f'text-shadow:0 0 50px rgba(255,227,0,.35)">&ldquo;</div></div>',
            f'<div class="fs" id="near">', quote("q"), quote("qs", True),
            f'<div class="rule" id="ar" style="left:{QX + 4}px;top:{AY + 14}px;width:96px;transform-origin:left;box-shadow:0 0 12px rgba(255,227,0,.5)"></div>',
            f'<div class="a mm y" id="att" style="left:{QX + 124}px;top:{AY}px;font-size:28px;white-space:nowrap">'
            f'<span class="aw" style="display:inline-block">ELEANOR</span> <span class="aw" style="display:inline-block">ROOSEVELT</span></div>',
            '</div>',
            f'<div class="streak" id="stk" style="left:0;top:{AY + 12}px;width:300px;height:4px"></div>',
            dust("nd", 41, 14, 3.5, .5, 2.5, 4.5)]
    js = [ambient(dur, (1, 1.04)), 'tl.set(["#gq","#gc"],{opacity:0},0);',
          f'tl.fromTo("#far",{{x:30}},{{x:-40,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#nd",{{x:140,y:10}},{{x:-200,y:-16,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#farq",{{x:60,opacity:0}},{{x:-50,opacity:1,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#qm",{{x:-26,y:6}},{{x:22,y:-6,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{x:8}},{{x:-10,duration:{dur:.2f},ease:"none"}},0);',
          # quote mark lands from depth
          f'tl.fromTo("#qmk",{{opacity:0,scale:1.6,filter:"blur(24px)",transformOrigin:"50% 60%"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:1.0,ease:"expo.out"}},0.0);',
          f'tl.to("#gq",{{opacity:.9,duration:1.2}},0.1);',
          # attribution on her name
          f'grow("#ar",{t_el:.3f},.8);streak("#stk",{t_el + .1:.3f},{QX - 200},{QX + 700},.9);',
          f'tl.fromTo("#att .aw",{{opacity:0,letterSpacing:"0.6em",filter:"blur(10px)"}},{{opacity:1,letterSpacing:"0.24em",filter:"blur(0px)",duration:.9,ease:"expo.out",stagger:{t_ro - t_el:.2f}}},{t_el + .05:.3f});',
          # the quote, word by word
          words_on("#q .qw", tq, .06, .6, 34, 14),
          f'tl.fromTo("#q .bh",{{scale:1.25}},{{scale:1,duration:.7,ease:"expo.out"}},{tq[6] - .06:.3f});',
          f'tl.fromTo(document.querySelectorAll("#q .bh")[1],{{scale:1.25}},{{scale:1,duration:.7,ease:"expo.out"}},{tq[-1] - .06:.3f});',
          f'tl.to("#gc",{{opacity:.85,duration:.9}},{tq[-1]:.3f});',
          f'tl.to(document.querySelectorAll("#q .bh")[1],{{textShadow:"0 0 46px rgba(255,227,0,.65)",duration:.6,yoyo:true,repeat:1}},{tq[-1] + .3:.3f});',
          # light sweep across the finished quote
          f'tl.set("#qs",{{opacity:0}},0);tl.set("#qs",{{opacity:1}},{t_end:.3f});',
          f'tl.fromTo("#qs .a",{{backgroundPosition:"100% 0"}},{{backgroundPosition:"0% 0",duration:1.4,ease:"power2.inOut",stagger:.12}},{t_end:.3f});',
          f'tl.set("#qs",{{opacity:0}},{t_end + 1.8:.3f});',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("quote"); print(stills("quote", 12))
