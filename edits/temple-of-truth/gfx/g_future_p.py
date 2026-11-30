"""PORTRAIT (9:16) port of g_future for the Temple Shorts. Same words, same cue ("future"), same beats.
One point (now) near the bottom fans UPWARD into dozens of paths into the future (blurred far layer + sharp near layer,
parallax, slow push); the 10,000 counter + DIFFERENT IDEAS sit above the fan's tips; on "ruminate" every path dims, one path
burns yellow to its end, and the headline "the WORST / ONES." (his words) lands under the origin, clear of the paths.
Layout in the safe box x 64-888 / y 288-1600 (GFX_SAFE_CENTER scales it).
Run: cd gfx && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 <venv python> g_future_p.py"""
import sys, random; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

OX, OY = 476, 1262          # the point (now)
EX, EY = 770, 676           # end of the worst path


def paths(seed, n, spread, ytip, arc, w, col, op, cls):
    """n curves from (OX,OY) up to tips spread across x, tips on a shallow arc (outer tips lower)"""
    r = random.Random(seed); out = []
    for k in range(n):
        u = k / (n - 1) - .5
        tx = OX + u * spread + r.uniform(-14, 14)
        ty = ytip + (abs(u) * 2) ** 2 * arc + r.uniform(-40, 30)
        c1y = OY - r.uniform(200, 300); c2y = ty + r.uniform(90, 170)
        d = f"M{OX} {OY} C{OX + u * r.uniform(120, 220):.0f} {c1y:.0f} {tx - u * r.uniform(200, 320):.0f} {c2y:.0f} {tx:.0f} {ty:.0f}"
        out.append(f'<path class="ln {cls}" pathLength="1" d="{d}" stroke="{col}" stroke-width="{w}" opacity="{op}" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>')
    return "".join(out)


def build(name="future_p", key="future"):
    c = Cue(key); dur = c.dur
    t_have = c.at("have"); t_diff = c.at("different"); t_ideas = c.at("ideas")
    t_come = c.at("come"); t_rum = c.at("ruminate"); t_worst = c.at("worst")
    WORST = f"M{OX} {OY} C{OX + 60} {OY - 270} {EX - 20} {EY + 220} {EX} {EY}"
    svg = f'<svg class="a" style="left:0;top:0;width:{CW_}px;height:{CH_}px" viewBox="0 0 {CW_} {CH_}">'
    body = [f'<style>#cam{{transform-origin:540px 842px}}</style>',
            amb_html(476, 980, 1500), gl("g0", OX, OY, 560), gl("gw", EX - 20, EY, 680),
            label("WHAT IS TO COME", 96, 300, "lab", 28, Y),
            '<div class="rule" id="lr" style="left:96px;top:344px;width:270px;transform-origin:left"></div>',
            # counter + its words, above the tips of the fan
            f'<div class="a ar w" id="cnt" style="left:64px;top:374px;width:824px;text-align:center;font-size:164px;opacity:0">0</div>',
            T("ci", W("DIFFERENT IDEAS", "", "iw"), 64, 534, 824, 50, "ar y", "center", "letter-spacing:.02em"),
            # depth: a blurred far layer and a sharp near layer, moving at different speeds
            f'<div class="fs" id="far" style="filter:blur(2.2px)">{svg}'
            + paths(7, 46, 830, 640, 130, 1.6, "#FFFFFF", .22, "pf") + '</svg></div>',
            f'<div class="fs" id="near">{svg}'
            + paths(3, 28, 760, 666, 120, 2.4, "#FFFFFF", .55, "pn2")
            + f'<path id="pw0" class="ln" d="{WORST}" stroke="rgba(255,255,255,.35)" stroke-width="2.4" opacity="0"/>'
            + f'<path id="pw" class="ln" pathLength="1" d="{WORST}" stroke="{Y}" stroke-width="6" style="stroke-dasharray:1 1;stroke-dashoffset:1;filter:drop-shadow(0 0 14px rgba(255,227,0,.85))"/>'
            + f'<circle id="end" cx="{EX}" cy="{EY}" r="13" fill="#0B0B0B" stroke="{Y}" stroke-width="5" opacity="0"/>'
            + f'<circle id="node" cx="{OX}" cy="{OY}" r="14" fill="{Y}" opacity="0"/>'
            + f'<circle id="ring" cx="{OX}" cy="{OY}" r="14" fill="none" stroke="{Y}" stroke-width="3" opacity="0"/>'
            + '</svg></div>',
            # the headline (his words), under the point, clear of the paths
            T("hl", '<span class="hw bh w" style="display:inline-block;font-size:112px">the</span> ' + W("WORST", "ar", "hw")
              + '<br>' + W("ONES.", "ar", "hw"),
              64, 1360, 824, 116, "y", "center", "white-space:nowrap;line-height:.98"),
            ]
    js = [ambient(dur, (1, 1.03)), 'tl.set(["#g0","#gw"],{opacity:0},0);',
          words_on("#lab", [max(t_have - .3, .05)], .1, .6), f'grow("#lr",{max(t_have - .3, .05):.3f},.8);',
          f'popIn("#node",{max(t_have - .2, 0):.3f});fadeIn("#g0",{max(t_have - .2, 0):.3f},.8);',
          f'tl.fromTo("#ring",{{attr:{{r:14}},opacity:.9}},{{attr:{{r:64}},opacity:0,duration:1.4,ease:"power2.out",repeat:3}},{max(t_have, 0):.3f});',
          # paths burst outward, near layer first, far layer trailing (depth)
          f'tl.to("#near .pn2",{{strokeDashoffset:0,duration:1.5,ease:"expo.out",stagger:{{each:.035,from:"center"}}}},{t_diff - .15:.3f});',
          f'tl.to("#far .pf",{{strokeDashoffset:0,duration:2.0,ease:"expo.out",stagger:{{each:.03,from:"random"}}}},{t_diff + .1:.3f});',
          f'tl.to("#pw0",{{opacity:1,duration:.6}},{t_diff + .2:.3f});',
          f'tl.fromTo("#far",{{y:30,scale:1.04,transformOrigin:"476px 1262px"}},{{y:-36,scale:1,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{y:-16}},{{y:20,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.set("#cnt",{{opacity:1}},{t_diff - .1:.3f});',
          f'count("#cnt",0,10000,{t_diff - .1:.3f},{max(t_come - t_diff, 1.4):.2f});',
          f'tl.fromTo("#cnt",{{filter:"blur(14px)",y:24}},{{filter:"blur(0px)",y:0,duration:.6,ease:"expo.out"}},{t_diff - .1:.3f});',
          words_on("#ci .iw", [t_diff, t_ideas], .06, .6),
          # rumination: everything dims, one path burns yellow to its end
          f'tl.to(["#near .pn2","#far .pf"],{{opacity:.06,duration:.9,ease:"power2.out"}},{t_rum - .1:.3f});',
          f'dim("#cnt",{t_rum:.3f},.25,.8);dim("#ci",{t_rum:.3f},.25,.8);',
          f'tl.to("#pw",{{strokeDashoffset:0,duration:{max(t_worst - t_rum + .5, .9):.2f},ease:"power2.inOut"}},{t_rum - .05:.3f});',
          f'tl.to("#end",{{opacity:1,duration:.2}},{t_worst + .35:.3f});press("#end",{t_worst + .35:.3f});',
          f'tl.fromTo("#gw",{{opacity:0,scale:.6}},{{opacity:1,scale:1.1,duration:1.0,ease:"power2.out"}},{t_worst + .2:.3f});',
          words_on("#hl .hw", [t_worst - .25, t_worst, t_worst + .2], .06, .6),
          f'out("#lab,#lr",{dur - .45:.3f},.4);',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("future_p"); print(stills("future_p"))
