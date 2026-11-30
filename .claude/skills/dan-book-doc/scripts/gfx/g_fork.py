"""One line splits in two: THIS WOULD BE COOL TO EXPERIENCE (spark) / I NEED THIS TO FINALLY FEEL OKAY (grey);
the second becomes an endless staircase (NEVER ENOUGH) that flattens to one line: NORMAL."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

SX, SY = 560, 540          # split point
UY, LY, EX = 330, 750, 1000
NS, STW, STH, BX, BY = 6, 140, 70, 540, 800   # staircase


def build(name="fork"):
    c = Cue(name); dur = c.dur
    mot = times(c, "completely different motivations")
    one = c.at("One says"); up = times(c, "This would be cool to experience")
    oth = c.at("The other says"); lo = times(c, "I need this to finally feel okay")
    appr = times(c, "approach life from the second one")
    ne = times(c, "there may never be enough")
    lv = times(c, "every new level eventually becomes normal")

    upd = f"M{SX} {SY} C{SX + 210} {SY} {SX + 200} {UY} {SX + 420} {UY} L{EX} {UY}"
    lod = f"M{SX} {SY} C{SX + 210} {SY} {SX + 200} {LY} {SX + 420} {LY} L{EX} {LY}"
    body = [amb_html(960, 520, 1400), gl("ug", EX, UY, 700), gl("sg", 960, 600, 1100),
            label("COMPLETELY DIFFERENT MOTIVATIONS", 96, 92, "lab", 24, Y),
            f'<div class="rule" id="lr" style="left:96px;top:130px;width:260px;transform-origin:left"></div>',
            f'<div class="fs" id="fork"><svg class="a" style="left:0;top:0;width:1920px;height:1080px" viewBox="0 0 1920 1080">'
            f'<path id="p0" class="ln" pathLength="1" d="M120 {SY} L{SX} {SY}" stroke="{Y}" stroke-width="4" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
            f'<path id="pu0" class="ln" d="{upd}" stroke="rgba(255,255,255,.10)" stroke-width="3"/>'
            f'<path id="pl0" class="ln" d="{lod}" stroke="rgba(255,255,255,.10)" stroke-width="3"/>'
            f'<path id="pu" class="ln" pathLength="1" d="{upd}" stroke="{Y}" stroke-width="4" style="stroke-dasharray:1 1;stroke-dashoffset:1;filter:drop-shadow(0 0 10px rgba(255,227,0,.7))"/>'
            f'<path id="pl" class="ln" pathLength="1" d="{lod}" stroke="#8A8A84" stroke-width="4" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
            f'<circle id="node" cx="{SX}" cy="{SY}" r="10" fill="#0B0B0B" stroke="{Y}" stroke-width="4"/>'
            f'<circle id="ldot" cx="{EX + 18}" cy="{LY}" r="11" fill="#0B0B0B" stroke="#8A8A84" stroke-width="4"/>'
            f'</svg>'
            + ico("spark", "spk", EX - 22, UY - 52, 104, Y, 1.5) +
            label("ONE SAYS", 1100, UY - 112, "l1", 24, Y) +
            T("us", W("THIS WOULD BE", "", "uw") + ' <span class="uw y" style="display:inline-block">COOL</span> ' + W("TO", "", "uw") +
              ' <span class="uw y" style="display:inline-block">EXPERIENCE.</span>', 1100, UY - 66, 724, 66, "yu w", "left", "line-height:.98") +
            label("THE OTHER SAYS", 1100, LY - 112, "l2", 24, GR) +
            T("ls", W("I NEED THIS TO FINALLY FEEL OKAY.", "", "lw"), 1100, LY - 66, 724, 66, "yu", "left", "line-height:.98;color:#A9A9A2") +
            '</div>']
    # staircase
    st = []
    for k in range(NS):
        x, y = BX + STW * k, BY - STH * k
        st.append(f'<div class="a sth" id="h{k}" style="left:{x}px;top:{y - 2}px;width:{STW + 2}px;height:4px;background:{Y};transform-origin:left center;box-shadow:0 0 14px rgba(255,227,0,.45)"></div>')
        if k < NS - 1:
            st.append(f'<div class="a stv" id="v{k}" style="left:{x + STW - 2 + 2}px;top:{y - STH - 2}px;width:4px;height:{STH + 2}px;background:{Y};transform-origin:center bottom"></div>')
    body.append('<div class="fs" id="stairs">' + "".join(st) +
                f'<div class="a" id="com" style="left:0;top:0;width:0;height:0;opacity:0"><div style="position:absolute;left:-40px;top:-40px;width:80px;height:80px;border-radius:50%;background:radial-gradient(circle,#fff 0 14%,{Y} 30%,rgba(255,227,0,0) 70%)"></div></div>' +
                label("NEW LEVEL", BX + STW * (NS - 1), BY - STH * (NS - 1) - 58, "nl", 22, Y) + '</div>')
    body.append(T("ne", '<span class="nw bh y" style="display:inline-block;font-size:150px">never</span> ' + W("ENOUGH.", "ar", "nw"),
                  0, 150, 1920, 128, "w", "center", "line-height:1;white-space:nowrap"))
    body.append(T("nm", "NORMAL", 0, BY - 230, 1920, 200, "ar tx", "center"))
    body.append(T("lvl", W("EVERY NEW LEVEL EVENTUALLY BECOMES", "", "vw") + ' <span class="vw y" style="display:inline-block">NORMAL.</span>', 0, BY + 44, 1920, 30, "mm w", "center", "letter-spacing:.2em"))

    js = [ambient(dur), 'tl.set(["#ug","#sg"],{opacity:0},0);',
          words_on("#lab", [mot[0]], .1, .6), f'grow("#lr",{mot[0]:.3f},.8);',
          f'tl.to("#p0",{{strokeDashoffset:0,duration:{max(one - .3, .6):.2f},ease:"power2.inOut"}},.1);',
          f'popIn("#node",{max(one - .5, .4):.3f});',
          # upper branch
          f'tl.to("#pu",{{strokeDashoffset:0,duration:.8,ease:"expo.out"}},{one - .1:.3f});',
          f'blurIn("#l1",{one:.3f},.45,10);',
          words_on("#us .uw", up),
          ico_in("spk", up[3] - .1, .8), f'tl.to("#spk",{{rotation:90,duration:{max(appr[0] - up[3], 1):.2f},ease:"sine.inOut"}},{up[3] + .6:.3f});',
          f'tl.fromTo("#ug",{{opacity:0,scale:.5}},{{opacity:.9,scale:1,duration:.8}},{up[3]:.3f});flash("#ug",{up[3] + .05:.3f});',
          # lower branch
          f'tl.to("#pl",{{strokeDashoffset:0,duration:.8,ease:"expo.out"}},{oth - .1:.3f});popIn("#ldot",{oth + .55:.3f});',
          f'blurIn("#l2",{oth:.3f},.45,10);',
          words_on("#ls .lw", lo),
          # approach life from the second one: lower lights, upper dims
          f'tl.to(["#pu","#spk","#us","#l1"],{{opacity:.18,duration:.6}},{appr[0] - .1:.3f});tl.to("#ug",{{opacity:0,duration:.6}},{appr[0]:.3f});',
          f'tl.to("#pl",{{stroke:"#FFFFFF",duration:.5}},{appr[-2]:.3f});tl.to("#ls",{{color:"#FFFFFF",duration:.5}},{appr[-2]:.3f});',
          f'tl.to("#ldot",{{stroke:"#FFFFFF",scale:1.3,svgOrigin:"{EX + 18} {LY}",duration:.4}},{appr[-1]:.3f});',
          # never enough: fork goes, staircase draws
          f'tl.to("#fork",{{opacity:0,x:-80,filter:"blur(10px)",duration:.6,ease:"power2.in"}},{ne[0] - .2:.3f});',
          f'tl.to("#lab",{{opacity:.45,duration:.5}},{ne[0]:.3f});',
          ]
    for k in range(NS):
        t = ne[0] + .15 + k * .09
        js.append(f'tl.fromTo("#h{k}",{{scaleX:0}},{{scaleX:1,duration:.3,ease:"expo.out"}},{t:.3f});')
        if k < NS - 1:
            js.append(f'tl.fromTo("#v{k}",{{scaleY:0}},{{scaleY:1,duration:.22,ease:"expo.out"}},{t + .2:.3f});')
    js.append(f'tl.fromTo("#sg",{{opacity:0}},{{opacity:.8,duration:.9}},{ne[0]:.3f});')
    js.append(words_on("#ne .nw", [ne[2], ne[4]], .08, .7, 30, 18))
    # endless comet climbing the stairs, looping until the flatten
    pts = []
    for k in range(NS):
        x, y = BX + STW * k, BY - STH * k
        pts += [(x, y), (x + STW, y)]
    t0, t1 = ne[0] + .7, lv[3] - .1
    cyc = .95; n = max(int((t1 - t0) / cyc), 1)
    js.append(f'tl.set("#com",{{x:{BX},y:{BY}}},0);')
    for r in range(n):
        tc = t0 + r * cyc
        js.append(f'tl.set("#com",{{x:{BX},y:{BY},opacity:1}},{tc:.3f});')
        seg = (cyc - .12) / (len(pts) - 1)
        for j, (x, y) in enumerate(pts[1:]):
            js.append(f'tl.to("#com",{{x:{x},y:{y},duration:{seg:.3f},ease:"none"}},{tc + j * seg:.3f});')
        js.append(f'tl.to("#com",{{opacity:0,duration:.1}},{tc + cyc - .12:.3f});')
    # every new level: steps flash in turn
    js.append(words_on("#lvl .vw", lv, .06, .5, 16, 8))
    for k in range(NS):
        t = lv[0] + (lv[2] - lv[0]) * k / (NS - 1)
        js.append(f'tl.to("#h{k}",{{boxShadow:"0 0 30px rgba(255,227,0,.95)",duration:.12}},{t:.3f});tl.to("#h{k}",{{boxShadow:"0 0 14px rgba(255,227,0,.45)",duration:.4}},{t + .12:.3f});')
    js.append(f'popIn("#nl",{lv[2] - .08:.3f});')
    # flatten
    tf = lv[3] - .05; fd = max(lv[5] - tf - .1, .8)
    js.append(f'out("#nl",{tf:.3f},.3);out("#ne",{tf + .2:.3f},.5);')
    for k in range(NS):
        js.append(f'tl.to("#h{k}",{{y:{STH * k},duration:{fd:.2f},ease:"expo.inOut"}},{tf:.3f});')
        if k < NS - 1:
            js.append(f'tl.to("#v{k}",{{scaleY:0,y:{STH * (k + 1)},duration:{fd:.2f},ease:"expo.inOut"}},{tf:.3f});')
    js.append(f'tl.to("#stairs",{{x:{960 - (BX + STW * NS / 2):.0f},duration:{fd:.2f},ease:"expo.inOut"}},{tf:.3f});')
    js.append(f'tl.to("#sg",{{opacity:.4,duration:{fd:.2f}}},{tf:.3f});')
    js.append(f'tl.fromTo("#nm",{{opacity:0,letterSpacing:"0.2em",filter:"blur(18px)"}},{{opacity:1,letterSpacing:"-0.02em",filter:"blur(0px)",duration:.9,ease:"expo.out"}},{lv[5] - .1:.3f});')
    js.append(f'tl.to(".sth",{{background:"#FFFFFF",boxShadow:"0 0 0 rgba(0,0,0,0)",duration:.6}},{lv[5]:.3f});')
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("fork"); print(stills("fork"))
