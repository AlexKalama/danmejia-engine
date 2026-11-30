"""PORTRAIT (9:16) port of g_quote.py for the Temple Shorts.  Same cue ("quote"), same words, same beats:
"eleanor roosevelt says no one can make you feel inferior without your consent".
Book-style quote card in the tall frame: the large Bodoni-H yellow opening quote mark lands from depth at the top-left of the
safe box, the quote is stacked in five lines (NO ONE CAN / MAKE YOU FEEL / inferior / WITHOUT YOUR / consent.) with the two
Bodoni-H italic yellow words on their own big lines, the attribution (growing rule + tracked ELEANOR ROOSEVELT) lands on her
name below the quote, a light sweep runs across the finished quote; far dust + a blurred far closing mark drift, slow push.
Layout in the safe box x 64-888 / y 288-1600 (GFX_SAFE_CENTER scales it to x 192-888).
Run: cd gfx && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 /Users/aktorking/.ai-video-editor/venv/bin/python g_quote_p.py"""
import sys, random; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

QX = 104                      # left edge of the quote block (widest line 755 px -> 104..859, centred on the box)
TOPS = [580, 692, 790, 972, 1070]
SZ = [96, 96, 160, 96, 160]
LINES = [[("NO", 0), ("ONE", 0), ("CAN", 0)],
         [("MAKE", 0), ("YOU", 0), ("FEEL", 0)],
         [("inferior", 1)],
         [("WITHOUT", 0), ("YOUR", 0)],
         [("consent.", 1)]]
AY = 1290                     # attribution line


def pdust(idn, seed, n, blur, op, rmin, rmax):
    """dust over the whole frame in layout coords (the safe-centre scale maps layout -180..1130 x -80..2240 onto the frame)"""
    r = random.Random(seed)
    c = "".join(f'<circle cx="{r.uniform(-180, 1130):.0f}" cy="{r.uniform(-80, 2240):.0f}" r="{r.uniform(rmin, rmax):.1f}" '
                f'fill="{"#FFFFFF" if r.random() > .3 else Y}" opacity="{r.uniform(.25, 1) * op:.2f}"/>' for _ in range(n))
    return (f'<div class="fs" id="{idn}" style="filter:blur({blur}px)"><svg class="a" style="left:-180px;top:-80px;width:1310px;height:2320px" '
            f'viewBox="-180 -80 1310 2320">{c}</svg></div>')


def quote(idn, overlay=False):
    out = []
    for k, ln in enumerate(LINES):
        ws = []
        for w, b in ln:
            st = "display:inline-block;"
            cls = ("bh " + ("" if overlay else "y")) if b else ("yu " + ("" if overlay else "w"))
            if overlay: st += "color:transparent;"
            elif b: st += "text-shadow:0 0 44px rgba(255,227,0,.28);"
            ws.append(f'<span class="{"" if overlay else "qw "}{cls}" style="{st}">{escape(w)}</span>')
        bg = ('background:linear-gradient(100deg,rgba(255,255,255,0) 42%,rgba(255,255,255,.9) 50%,rgba(255,255,255,0) 58%);'
              'background-size:260% 100%;background-position:100% 0;-webkit-background-clip:text;background-clip:text;') if overlay else ""
        fam = "bh" if ln[0][1] else "yu"
        out.append(f'<div class="a {fam}" style="left:{QX}px;top:{TOPS[k]}px;font-size:{SZ[k]}px;line-height:1;white-space:nowrap;{bg}">{" ".join(ws)}</div>')
    return f'<div class="fs" id="{idn}">{"".join(out)}</div>'


def build(name="quote_p", cue="quote"):
    c = Cue(cue); dur = c.dur
    t_el = c.at("eleanor"); t_ro = c.at("roosevelt")
    tq = times(c, "no one can make you feel inferior without your consent")
    t_end = tq[-1] + .25
    body = [amb_html(476, 860, 1400), gl("gq", QX + 60, 470, 560), gl("gc", 520, 1150, 640),
            pdust("far", 31, 150, 2.6, .35, .8, 2.2),
            f'<div class="fs" id="farq" style="filter:blur(5px);opacity:0"><div class="a bh y" style="left:560px;top:1130px;font-size:520px;line-height:1;opacity:.10">&rdquo;</div></div>',
            f'<div class="fs" id="qm"><div class="a bh y" id="qmk" style="left:{QX - 34}px;top:330px;font-size:380px;line-height:1;'
            f'text-shadow:0 0 50px rgba(255,227,0,.35)">&ldquo;</div></div>',
            f'<div class="fs" id="near">', quote("q"), quote("qs", True),
            f'<div class="rule" id="ar" style="left:{QX + 4}px;top:{AY + 16}px;width:110px;transform-origin:left;box-shadow:0 0 12px rgba(255,227,0,.5)"></div>',
            f'<div class="a mm y" id="att" style="left:{QX + 140}px;top:{AY}px;font-size:34px;white-space:nowrap">'
            f'<span class="aw" style="display:inline-block">ELEANOR</span> <span class="aw" style="display:inline-block">ROOSEVELT</span></div>',
            '</div>',
            f'<div class="streak" id="stk" style="left:0;top:{AY + 14}px;width:300px;height:4px"></div>',
            pdust("nd", 41, 18, 3.5, .5, 2.5, 4.5)]
    js = [ambient(dur, (1, 1.04)), 'tl.set(["#gq","#gc"],{opacity:0},0);',
          f'tl.fromTo("#far",{{x:20,y:10}},{{x:-30,y:-14,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#nd",{{x:90,y:30}},{{x:-120,y:-40,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#farq",{{x:40,opacity:0}},{{x:-40,opacity:1,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#qm",{{x:-18,y:8}},{{x:16,y:-8,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{x:6}},{{x:-8,duration:{dur:.2f},ease:"none"}},0);',
          # quote mark lands from depth
          f'tl.fromTo("#qmk",{{opacity:0,scale:1.6,filter:"blur(24px)",transformOrigin:"50% 40%"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:1.0,ease:"expo.out"}},0.0);',
          f'tl.to("#gq",{{opacity:.9,duration:1.2}},0.1);',
          # attribution on her name
          f'grow("#ar",{t_el:.3f},.8);streak("#stk",{t_el + .1:.3f},-120,620,.9);',
          f'tl.fromTo("#att .aw",{{opacity:0,letterSpacing:"0.6em",filter:"blur(10px)"}},{{opacity:1,letterSpacing:"0.24em",filter:"blur(0px)",duration:.9,ease:"expo.out",stagger:{t_ro - t_el:.2f}}},{t_el + .05:.3f});',
          # the quote, word by word
          words_on("#q .qw", tq, .06, .6, 34, 14),
          f'tl.fromTo("#q .bh",{{scale:1.25,transformOrigin:"0% 60%"}},{{scale:1,duration:.7,ease:"expo.out"}},{tq[6] - .06:.3f});',
          f'tl.fromTo(document.querySelectorAll("#q .bh")[1],{{scale:1.25,transformOrigin:"0% 60%"}},{{scale:1,duration:.7,ease:"expo.out"}},{tq[-1] - .06:.3f});',
          f'tl.to("#gc",{{opacity:.85,duration:.9}},{tq[-1]:.3f});',
          f'tl.to(document.querySelectorAll("#q .bh")[1],{{textShadow:"0 0 50px rgba(255,227,0,.65)",duration:.6,yoyo:true,repeat:1}},{tq[-1] + .3:.3f});',
          # light sweep across the finished quote
          f'tl.set("#qs",{{opacity:0}},0);tl.set("#qs",{{opacity:1}},{t_end:.3f});',
          f'tl.fromTo("#qs .a",{{backgroundPosition:"100% 0"}},{{backgroundPosition:"0% 0",duration:1.4,ease:"power2.inOut",stagger:.12}},{t_end:.3f});',
          f'tl.set("#qs",{{opacity:0}},{t_end + 1.9:.3f});',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    assert PORTRAIT and SAFE_CENTER, "run with GFX_PORTRAIT=1 GFX_SAFE_CENTER=1"
    build(); render("quote_p"); print(stills("quote_p", 8))
