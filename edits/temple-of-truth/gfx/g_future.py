"""Ash: "you'll have 10 000 different ideas of what's going to come to you and you'll ruminate on probably the worst ones".
One point (now) fans into dozens of paths into the future (two depth layers, parallax, slow push); a counter runs to 10,000
on "different ideas"; on "the worst ones" every path dims except one, which burns yellow to its end; headline = his words."""
import sys, random; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

OX, OY = 330, 600


def paths(seed, n, x1, spread, w, col, op, cls):
    r = random.Random(seed); out = []
    for k in range(n):
        ty = OY + (k / (n - 1) - .5) * spread + r.uniform(-18, 18)
        c1x = OX + r.uniform(160, 320); c2x = x1 - r.uniform(280, 520)
        d = f"M{OX} {OY} C{c1x:.0f} {OY + r.uniform(-30, 30):.0f} {c2x:.0f} {ty:.0f} {x1 + r.uniform(-60, 40):.0f} {ty:.0f}"
        out.append(f'<path class="ln {cls}" pathLength="1" d="{d}" stroke="{col}" stroke-width="{w}" opacity="{op}" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>')
    return "".join(out)


def build(name="future"):
    c = Cue(name); dur = c.dur
    t_have = c.at("have"); t_diff = c.at("different"); t_ideas = c.at("ideas")
    t_come = c.at("come"); t_rum = c.at("ruminate"); t_worst = c.at("worst")
    WORST = f"M{OX} {OY} C{OX + 240} {OY + 10} 1180 905 1640 905"
    body = [amb_html(900, 560, 1500), gl("g0", OX, OY, 520), gl("gw", 1560, 905, 760),
            label("WHAT IS TO COME", 96, 92, "lab", 24, Y),
            f'<div class="rule" id="lr" style="left:96px;top:130px;width:260px;transform-origin:left"></div>',
            # depth: a blurred far layer and a sharp near layer, moving at different speeds
            f'<div class="fs" id="far" style="filter:blur(2.2px)"><svg class="a" style="left:0;top:0;width:1920px;height:1080px" viewBox="0 0 1920 1080">'
            + paths(7, 46, 1900, 980, 1.6, "#FFFFFF", .22, "pf") + '</svg></div>',
            f'<div class="fs" id="near"><svg class="a" style="left:0;top:0;width:1920px;height:1080px" viewBox="0 0 1920 1080">'
            + paths(3, 28, 1700, 760, 2.4, "#FFFFFF", .55, "pn2")
            + f'<path id="pw0" class="ln" d="{WORST}" stroke="rgba(255,255,255,.35)" stroke-width="2.4" opacity="0"/>'
            + f'<path id="pw" class="ln" pathLength="1" d="{WORST}" stroke="{Y}" stroke-width="6" style="stroke-dasharray:1 1;stroke-dashoffset:1;filter:drop-shadow(0 0 14px rgba(255,227,0,.85))"/>'
            + f'<circle id="end" cx="1640" cy="905" r="12" fill="#0B0B0B" stroke="{Y}" stroke-width="5" opacity="0"/>'
            + f'<circle id="node" cx="{OX}" cy="{OY}" r="13" fill="{Y}" opacity="0"/>'
            + f'<circle id="ring" cx="{OX}" cy="{OY}" r="13" fill="none" stroke="{Y}" stroke-width="3" opacity="0"/>'
            + '</svg></div>',
            # counter
            f'<div class="a ar w" id="cnt" style="left:1040px;top:190px;width:780px;text-align:right;font-size:150px;opacity:0">0</div>',
            T("ci", W("DIFFERENT IDEAS", "", "iw"), 1040, 352, 780, 46, "ar y", "right", "letter-spacing:.02em"),
            # the headline (his words)
            T("hl", '<span class="hw bh w" style="display:inline-block;font-size:92px">the</span> ' + W("WORST ONES.", "ar", "hw"),
              880, 610, 940, 92, "y", "right", "white-space:nowrap;line-height:1"),
            ]
    js = [ambient(dur, (1, 1.07)), 'tl.set(["#g0","#gw"],{opacity:0},0);',
          words_on("#lab", [max(t_have - .3, .05)], .1, .6), f'grow("#lr",{max(t_have - .3, .05):.3f},.8);',
          f'popIn("#node",{max(t_have - .2, 0):.3f});fadeIn("#g0",{max(t_have - .2, 0):.3f},.8);',
          f'tl.fromTo("#ring",{{attr:{{r:13}},opacity:.9}},{{attr:{{r:60}},opacity:0,duration:1.4,ease:"power2.out",repeat:3}},{max(t_have, 0):.3f});',
          # paths burst outward, near layer first, far layer trailing (depth)
          f'tl.to("#near .pn2",{{strokeDashoffset:0,duration:1.5,ease:"expo.out",stagger:{{each:.035,from:"center"}}}},{t_diff - .15:.3f});',
          f'tl.to("#far .pf",{{strokeDashoffset:0,duration:2.0,ease:"expo.out",stagger:{{each:.03,from:"random"}}}},{t_diff + .1:.3f});',
          f'tl.to("#pw0",{{opacity:1,duration:.6}},{t_diff + .2:.3f});',
          f'tl.fromTo("#far",{{x:-30,scale:1.04}},{{x:40,scale:1,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{x:20}},{{x:-24,duration:{dur:.2f},ease:"none"}},0);',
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
    build(); render("future"); print(stills("future"))
