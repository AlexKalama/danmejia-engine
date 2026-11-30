"""PORTRAIT (9:16) port of g_control.py for the Temple Shorts.  Same cue ("control"), same words, same beats:
"you control what you can control and you release what you can't and that release what you can't is a surrender to life".
The same 3D disc in perspective (tilted, slowly turning, thickness layer) sits in the middle of the tall frame: the bright
yellow inner disc = WHAT YOU CAN / CONTROL. (label stacked ABOVE the disc, a vertical leader drops onto the disc), the outer
ring of particles = release / WHAT YOU CAN'T (label stacked BELOW the ring, short leader up to it); on "release" the ring
loosens, on the second "release" it dissolves outward; release wave + glow on "surrender"; the final line
A surrender / TO LIFE. lands at the bottom of the stack. Far/near dust parallax, slow push.
Layout in the safe box x 64-888 / y 288-1600 (GFX_SAFE_CENTER scales it to x 192-888).
Run: cd gfx && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 /Users/aktorking/.ai-video-editor/venv/bin/python g_control_p.py"""
import sys, random, math; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

CX, CY, S = 476, 830, 1000    # disc centre (layout), svg box size
RI, RO = 160, 320
L, WD = 64, 824                # safe box column
CANT = "WHAT YOU CAN'T"


def pdust(idn, seed, n, blur, op, rmin, rmax):
    r = random.Random(seed)
    c = "".join(f'<circle cx="{r.uniform(-180, 1130):.0f}" cy="{r.uniform(-80, 2240):.0f}" r="{r.uniform(rmin, rmax):.1f}" '
                f'fill="{"#FFFFFF" if r.random() > .3 else Y}" opacity="{r.uniform(.25, 1) * op:.2f}"/>' for _ in range(n))
    return (f'<div class="fs" id="{idn}" style="filter:blur({blur}px)"><svg class="a" style="left:-180px;top:-80px;width:1310px;height:2320px" '
            f'viewBox="-180 -80 1310 2320">{c}</svg></div>')


def plane(idn, inner, dy=0, extra=""):
    return (f'<div class="a pl" id="{idn}" style="left:{CX - S / 2:.0f}px;top:{CY - S / 2 + dy:.0f}px;width:{S}px;height:{S}px;{extra}">'
            f'<svg class="a" viewBox="{-S / 2} {-S / 2} {S} {S}" style="left:0;top:0;width:{S}px;height:{S}px">{inner}</svg></div>')


def build(name="control_p", cue="control"):
    c = Cue(cue); dur = c.dur
    t_c1 = c.at("control")
    tw = times(c, "what you can control")
    t_and = c.at("and")
    tr = times(c, "release what you can't")
    tr2 = times(c, "release what you can't")
    tf = times(c, "a surrender to life")

    r = random.Random(17)
    parts, moves = [], []
    for k in range(160):
        a = k / 160 * 2 * math.pi + r.uniform(-.01, .01); rr = RO + r.uniform(-5, 5)
        R2 = RO + r.uniform(40, 170); a2 = a + r.uniform(-.25, .25)
        parts.append(f'<circle class="op" cx="{rr * math.cos(a):.1f}" cy="{rr * math.sin(a):.1f}" r="{r.uniform(1.8, 3.8):.1f}" '
                     f'fill="{Y if r.random() < .35 else "#FFFFFF"}" opacity="0"/>')
        moves.append([round(R2 * math.cos(a2), 1), round(R2 * math.sin(a2), 1), round(r.uniform(0, .5), 2),
                      round((RO + 30) * math.cos(a + .04), 1), round((RO + 30) * math.sin(a + .04), 1)])
    ticks_ = "".join(f'<path class="otk" d="M{(RO + 16) * math.cos(a):.1f} {(RO + 16) * math.sin(a):.1f} L{(RO + 30) * math.cos(a):.1f} {(RO + 30) * math.sin(a):.1f}" '
                     f'stroke="rgba(255,255,255,.35)" stroke-width="1.4"/>' for a in [k / 90 * 2 * math.pi for k in range(90)])
    defs = (f'<defs><radialGradient id="dg" cx="42%" cy="38%" r="70%"><stop offset="0" stop-color="#FFF8C4"/><stop offset=".45" stop-color="#FFE300"/>'
            f'<stop offset="1" stop-color="#B89600"/></radialGradient>'
            f'<linearGradient id="sg" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".75"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="dc"><circle r="{RI}"/></clipPath></defs>')
    spin = (defs + f'<circle id="mr" r="242" fill="none" stroke="rgba(255,255,255,.16)" stroke-width="1.2" stroke-dasharray="4 10"/>'
            f'<circle id="or" class="ln" pathLength="1" r="{RO}" stroke="rgba(255,255,255,.55)" stroke-width="1.6" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
            f'<g id="otk" opacity="0">{ticks_}</g><g id="ops">{"".join(parts)}</g>'
            f'<g id="disc" style="opacity:0"><circle r="{RI}" fill="url(#dg)"/>'
            f'<circle r="{RI - 36}" fill="none" stroke="rgba(11,11,11,.28)" stroke-width="1.5"/><circle r="{RI - 74}" fill="none" stroke="rgba(11,11,11,.22)" stroke-width="1.5"/>'
            f'<circle r="{RI - 108}" fill="none" stroke="rgba(11,11,11,.18)" stroke-width="1.5"/>'
            f'<g clip-path="url(#dc)"><rect id="sheen" x="-90" y="-240" width="110" height="480" fill="url(#sg)" opacity=".55" transform="translate(-360 0) rotate(20)"/></g>'
            f'<circle r="{RI}" fill="none" stroke="#FFF6B0" stroke-width="2.5"/></g>'
            f'<circle id="wave" r="{RI}" fill="none" stroke="{Y}" stroke-width="3" opacity="0"/>'
            f'<circle id="wave2" r="{RI}" fill="none" stroke="#fff" stroke-width="1.5" opacity="0"/>')
    edge = (f'<g id="edge" style="opacity:0"><circle r="{RI}" fill="#6E5A00"/><circle r="{RI}" fill="none" stroke="rgba(255,227,0,.5)" stroke-width="2"/></g>')

    DT = CY - 96                          # top edge of the tilted inner disc (screen-ish)
    box = lambda idn, top, inner, extra="": f'<div class="a" id="{idn}" style="left:{L}px;top:{top}px;width:{WD}px;text-align:center;white-space:nowrap;{extra}">{inner}</div>'
    body = [f'<style>#cam{{transform-origin:540px 880px}}</style>',
            amb_html(476, 860, 1400), gl("gd", CX, CY, 700), gl("gw", CX, CY, 1200),
            pdust("far", 7, 160, 2.6, .35, .8, 2.2),
            label("CONTROL · RELEASE", L + 8, 300, "lab", 28, Y),
            f'<div class="rule" id="lr" style="left:{L + 8}px;top:344px;width:250px;transform-origin:left"></div>',
            '<div class="fs" id="stage">',
            plane("pedge", edge, 20), plane("pmain", f'<g id="spin">{spin}</g>'),
            '</div>',
            # top label: WHAT YOU CAN / CONTROL.  + leader down onto the disc
            box("ll", 410, f'<div class="mm y" style="font-size:34px">{W("WHAT YOU CAN", "", "lw")}</div>'
                           f'<div class="yu w" style="font-size:108px;margin-top:16px"><span class="lw" style="display:inline-block">CONTROL.</span></div>'),
            f'<div class="a" id="lld" style="left:{CX - 1}px;top:578px;width:2px;height:{DT - 584}px;background:linear-gradient(180deg,rgba(255,227,0,.2),{Y});transform-origin:top"></div>',
            f'<div class="a" id="lldot" style="left:{CX - 7}px;top:{DT - 7}px;width:14px;height:14px;border-radius:50%;background:{Y};box-shadow:0 0 14px {Y}"></div>',
            # bottom label: release / WHAT YOU CAN'T  + short leader up to the ring
            f'<div class="a" id="rld" style="left:{CX - 1}px;top:1064px;width:2px;height:36px;background:rgba(255,255,255,.6);transform-origin:top"></div>',
            box("rl", 1110, f'<div class="bh y" style="font-size:132px;line-height:1"><span class="rw" style="display:inline-block">release</span></div>'
                            f'<div class="mm w" style="font-size:34px;margin-top:18px">{W(CANT, "", "rw")}</div>'),
            # final line: A surrender / TO LIFE.
            box("fl", 1358, f'<span class="fw yu w" style="display:inline-block;font-size:96px">A</span> '
                            f'<span class="fw bh y" style="display:inline-block;font-size:132px;line-height:.8;text-shadow:0 0 44px rgba(255,227,0,.35)">surrender</span><br>'
                            f'<span class="fw yu w" style="display:inline-block;font-size:100px;margin-top:26px">TO</span> '
                            f'<span class="fw yu w" style="display:inline-block;font-size:100px;margin-top:26px">LIFE.</span>', "line-height:1;font-size:96px"),
            pdust("near", 29, 18, 3.5, .5, 2.5, 4.5)]
    M = json.dumps(moves)
    tilt = lambda a: f'{{rotationX:{a},transformPerspective:1700,transformOrigin:"50% 50%"}}'
    js = [ambient(dur, (1, 1.04)), 'tl.set(["#gd","#gw"],{opacity:0},0);',
          f'tl.fromTo("#far",{{x:20,y:10}},{{x:-30,y:-14,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{x:90,y:30}},{{x:-130,y:-40,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#stage",{{y:10}},{{y:-12,duration:{dur:.2f},ease:"sine.inOut"}},0);',
          f'tl.fromTo(".pl",{tilt(60)},{{rotationX:53,transformPerspective:1700,transformOrigin:"50% 50%",duration:{dur:.2f},ease:"sine.inOut"}},0);',
          f'tl.fromTo("#spin",{{rotation:0,svgOrigin:"0 0"}},{{rotation:70,svgOrigin:"0 0",duration:{dur:.2f},ease:"none"}},0);',
          words_on("#lab", [0.05], .05, .6), 'grow("#lr",.05,.8);',
          # inner disc blooms on "control"
          f'tl.fromTo("#disc,#edge",{{opacity:0,scale:.2,svgOrigin:"0 0"}},{{opacity:1,scale:1,svgOrigin:"0 0",duration:1.0,ease:"expo.out"}},{t_c1 - .15:.3f});',
          f'tl.fromTo("#gd",{{opacity:0,scale:.5}},{{opacity:1,scale:1,duration:1.2,ease:"expo.out"}},{t_c1 - .1:.3f});',
          f'tl.to("#sheen",{{attr:{{transform:"translate(360 0) rotate(20)"}},duration:1.4,ease:"power2.inOut"}},{t_c1 + .5:.3f});',
          f'tl.to("#sheen",{{attr:{{transform:"translate(-360 0) rotate(20)"}},duration:.01}},{t_c1 + 2:.3f});',
          f'tl.to("#sheen",{{attr:{{transform:"translate(360 0) rotate(20)"}},duration:1.4,ease:"power2.inOut"}},{tf[1]:.3f});',
          f'tl.fromTo("#lld",{{scaleY:0}},{{scaleY:1,duration:.7,ease:"expo.inOut"}},{tw[0] - .1:.3f});popIn("#lldot",{tw[0] + .3:.3f});',
          words_on("#ll .lw", tw[:3] + [tw[3]], .06, .55, 26, 12),
          # outer ring + particles on "and"
          f'draw("#or",{t_and - .1:.3f},1.0);tl.to("#otk",{{opacity:1,duration:.8}},{t_and:.3f});',
          f'tl.to("#ops .op",{{opacity:.95,duration:.5,stagger:{{each:.004,from:"start"}}}},{t_and - .05:.3f});',
          f'tl.fromTo("#rld",{{scaleY:0}},{{scaleY:1,duration:.5,ease:"expo.inOut"}},{tr[0] - .1:.3f});',
          words_on("#rl .rw", tr, .06, .6, 26, 14),
          # first release: the ring loosens
          f'tl.to("#or",{{opacity:.35,duration:.8}},{tr[0]:.3f});',
          f'(()=>{{const E=document.querySelectorAll("#ops .op"),M={M};E.forEach((e,i)=>{{'
          f'tl.to(e,{{attr:{{cx:M[i][3],cy:M[i][4]}},duration:1.2,ease:"sine.inOut"}},{tr[0] + .1:.3f}+M[i][2]*.4);'
          f'tl.to(e,{{attr:{{cx:M[i][0],cy:M[i][1]}},opacity:0,duration:1.5,ease:"power2.in"}},{tr2[0] - .1:.3f}+M[i][2]);}})}})();',
          # second release: it dissolves outward
          f'tl.to("#or",{{attr:{{r:{RO + 100}}},opacity:0,duration:1.2,ease:"power2.in"}},{tr2[0]:.3f});',
          f'tl.to("#otk",{{opacity:0,scale:1.22,svgOrigin:"0 0",duration:1.2,ease:"power2.in"}},{tr2[0]:.3f});',
          f'tl.to("#mr",{{opacity:0,duration:1}},{tr2[0]:.3f});',
          f'tl.to("#rl,#rld",{{opacity:.4,filter:"blur(1px)",duration:.8}},{tr2[3] + .1:.3f});tl.to("#ll,#lld,#lldot",{{opacity:.55,duration:.8}},{tr2[3] + .1:.3f});',
          # surrender: a release wave and the disc glows
          f'tl.fromTo("#wave",{{attr:{{r:{RI}}},opacity:.9}},{{attr:{{r:{RO + 150}}},opacity:0,duration:1.6,ease:"power2.out",immediateRender:false}},{tf[1] - .05:.3f});',
          f'tl.fromTo("#wave2",{{attr:{{r:{RI}}},opacity:.6}},{{attr:{{r:{RO + 90}}},opacity:0,duration:1.6,ease:"power2.out",immediateRender:false}},{tf[1] + .3:.3f});',
          f'tl.to("#gw",{{opacity:.8,duration:1.2}},{tf[1]:.3f});tl.to("#gd",{{scale:1.25,duration:1.2}},{tf[1]:.3f});',
          words_on("#fl .fw", tf, .06, .6, 30, 14),
          f'tl.fromTo(document.querySelectorAll("#fl .fw")[1],{{scale:1.3}},{{scale:1,duration:.8,ease:"expo.out"}},{tf[1] - .06:.3f});',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    assert PORTRAIT and SAFE_CENTER, "run with GFX_PORTRAIT=1 GFX_SAFE_CENTER=1"
    build(); render("control_p"); print(stills("control_p", 8))
