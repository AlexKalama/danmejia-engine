"""Calendar block: 3 MONTHS / 90 DAYS; pages fly off while the counter rolls to 0; THREE MONTHS YOU WILL NEVER GET BACK."""
import sys, random; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

CX, CYP, CWD, CHT, HD = 210, 236, 540, 600, 116   # card x, y, w, h, header height
RX, RW = 900, 924


def page_inner(num, idn=None):
    i = f' id="{idn}"' if idn else ""
    return (f'<div class="me w"{i} style="position:absolute;left:0;top:{86}px;width:{CWD}px;text-align:center;font-size:250px;line-height:1;'
            f'letter-spacing:-.04em;font-variant-numeric:tabular-nums">{num}</div>'
            f'<div class="mm g" style="position:absolute;left:0;top:{360}px;width:{CWD}px;text-align:center;font-size:26px;padding-left:.24em;box-sizing:border-box">DAYS</div>')


def build(name="calendar"):
    c = Cue(name); dur = c.dur
    q = times(c, "I can't wait until three months from now")
    ask = times(c, "you are basically asking three months of your life to disappear faster")
    fin = times(c, "Three months you will never get back")
    t_dis, t_fast = ask[9], ask[10]

    PH = CHT - HD
    rings = "".join(f'<div class="a" style="left:{CX + x}px;top:{CYP - 26}px;width:20px;height:58px;border-radius:10px;background:#1a1a18;'
                    f'box-shadow:inset 0 0 0 2px rgba(255,255,255,.18),0 4px 10px rgba(0,0,0,.6)"></div>' for x in (130, CWD - 150))
    card = (f'<div class="pn" id="cal" style="left:{CX}px;top:{CYP}px;width:{CWD}px;height:{CHT}px">'
            f'<div class="yb" style="position:absolute;left:0;top:0;width:{CWD}px;height:{HD}px"></div>'
            f'<div style="position:absolute;left:0;top:{HD}px;width:{CWD}px;height:{PH}px" id="base"><div id="bi" style="opacity:0">{page_inner(90, "cnt")}</div></div>'
            f'{ticks()}</div>')
    # sheets that fly off (above the card's page area)
    t0, D, NSH = t_dis - .05, max(min(fin[0] - t_dis - .45, 1.7), .9), 11
    sheets = []
    for k in range(NSH):
        v = round(90 * (1 - k / NSH))
        sheets.append(f'<div class="a sheet" id="s{k}" style="left:{CX}px;top:{CYP + HD}px;width:{CWD}px;height:{PH}px;border-radius:0 0 18px 18px;'
                      f'background:#121211 url(tex/paper_k.jpg) center/1920px 1080px;box-shadow:0 -1px 0 rgba(255,255,255,.08),0 10px 30px rgba(0,0,0,.5);'
                      f'z-index:{20 + NSH - k};opacity:0;transform-origin:50% 0%">{page_inner(v)}</div>')
    body = [amb_html(760, 520, 1300), gl("cg", CX + CWD / 2, CYP + CHT / 2, 900), card, rings, "".join(sheets),
            # quote
            T("q1", W("“I CAN'T WAIT UNTIL", "", "qw"), RX, 372, RW, 74, "yu w"),
            T("q2", W("3", "ar tx", "qw") + " " + W("MONTHS", "ar tx", "qw"), RX, 468, RW, 132, "", "left", "line-height:1;white-space:nowrap"),
            T("q3", W("FROM NOW…”", "", "qw"), RX, 634, RW, 74, "yu w"),
            # disappear faster
            T("df", W("DISAPPEAR", "ar", "dw") + "<br>" + '<span class="dw bh y" style="display:inline-block;font-size:200px;margin-top:6px">faster.</span>',
              RX, 400, RW, 116, "w", "left", "line-height:1;white-space:nowrap"),
            # final line
            T("fl", W("THREE MONTHS", "", "fw") + "<br>" + W("YOU WILL", "", "fw") +
              '<div style="height:224px;line-height:224px"><span class="fw bh y" style="display:inline-block;font-size:236px">never</span></div>' +
              W("GET BACK.", "", "fw"), RX, 250, RW, 100, "yu w", "left", "line-height:.96;white-space:nowrap"),
            ]
    for k, (x0, x1) in enumerate([(-300, 1900)]):
        body.append(f'<div class="streak" id="stk" style="left:0;top:{CYP + HD + 4}px;width:560px"></div>')

    js = [ambient(dur, (1, 1.045)), 'tl.set("#cg",{opacity:0},0);',
          panel_in("cal", .08, .8), f'tl.fromTo("#cg",{{opacity:0}},{{opacity:.5,duration:1.2}},.2);',
          f'tl.set(".sheet",{{opacity:1}},{q[4] - .2:.3f});',   # sheets stack hidden until the number shows
          f'tl.fromTo("#s0 .me,#s0 .mm",{{opacity:0,y:20,filter:"blur(14px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.7,ease:"expo.out",stagger:.12}},{q[4] - .1:.3f});',
          f'tl.set(".sheet:not(#s0)",{{opacity:1}},{q[4] + .7:.3f});',
          words_on("#q1 .qw", q[:4]),
          words_on("#q2 .qw", q[4:6], .08, .7, 40, 18),
          words_on("#q3 .qw", q[6:]),
          f'streak("#stk",{q[4]:.3f},-560,{CX + CWD},.8);',
          # asking ... : quote softens, page highlights on "three months of your life"
          f'tl.to(["#q1","#q3"],{{opacity:.35,filter:"blur(2px)",duration:.6}},{ask[0]:.3f});',
          f'tl.to("#s0 .me",{{color:"#FFE300",duration:.3}},{ask[4]:.3f});press("#cal",{ask[4]:.3f});tl.to("#cg",{{opacity:1,duration:.5}},{ask[4]:.3f});',
          f'tl.to("#s0 .me",{{scale:1.06,duration:{t_dis - ask[4]:.2f},ease:"none"}},{ask[4]:.3f});',
          f'out(["#q1","#q2","#q3"],{t_dis - .35:.3f},.3);',
          words_on("#df .dw", [t_dis, t_fast], .08, .6, 40, 18),
          f'tl.set("#bi",{{opacity:1}},{t0:.3f});',
          ]
    # counter rolls 90 -> 0 linearly under the sheets
    js.append(f'(()=>{{const o={{v:90}},e=document.querySelector("#cnt");tl.to(o,{{v:0,duration:{D:.2f},ease:"none",onUpdate:()=>{{e.textContent=Math.round(o.v)}}}},{t0:.3f});}})();')
    rnd = random.Random(7)
    for k in range(NSH):
        tk = t0 + D * k / NSH
        dx = -rnd.uniform(120, 420); rot = -rnd.uniform(14, 38)
        js.append(f'tl.to("#s{k}",{{x:{dx:.0f},y:{-rnd.uniform(420, 620):.0f},rotation:{rot:.1f},rotationX:40,transformPerspective:1400,duration:.5,ease:"power2.in"}},{tk:.3f});tl.to("#s{k}",{{opacity:0,filter:"blur(4px)",duration:.22,ease:"power1.in"}},{tk + .28:.3f});')
    js += [f'tl.to("#cnt",{{color:"#FFE300",duration:.2}},{t0 + D - .1:.3f});flash("#cg",{t0 + D:.3f});',
           f'out("#df",{fin[0] - .3:.3f},.3);',
           f'tl.to("#cal",{{opacity:.55,duration:.6}},{fin[0]:.3f});tl.to("#cg",{{opacity:.35,duration:.6}},{fin[0]:.3f});',
           words_on("#fl .fw", fin, .07, .6, 34, 14),
           f'tl.to("#fl .bh",{{textShadow:"0 0 50px rgba(255,227,0,.55)",duration:.6}},{fin[4]:.3f});']
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("calendar"); print(stills("calendar"))
