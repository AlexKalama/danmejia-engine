"""Subscribe motion graphic (print style of tools/cinematic/dyn_cta_print): avatar card, cursor presses SUBSCRIBE -> SUBSCRIBED,
bell rings; LIKE chip pops and fills yellow; help more people find this series."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

AVATAR = "/Users/aktorking/Downloads/danmejia-engine/tools/cinematic/dyn_cta_print/avatar.png"
CX, CY, CWD, CHT = 400, 384, 1120, 210
BTW, BTH = 360, 104
BELL = 104
BTX = CWD - 40 - BELL - 22 - BTW          # button x inside card
CSS2 = f"""<style>
.card{{position:absolute;border:1px solid rgba(255,227,0,.62);border-radius:4px;background:#121211 url(tex/paper_k.jpg) center/1920px 1080px;
  box-shadow:0 34px 80px rgba(0,0,0,.7),0 8px 20px rgba(0,0,0,.5);overflow:hidden}}
.sheen{{position:absolute;top:-30%;bottom:-30%;left:-30%;width:22%;transform:skewX(-20deg);background:linear-gradient(90deg,rgba(255,227,0,0),rgba(255,227,0,.16),rgba(255,227,0,0))}}
#btn{{position:absolute;left:{BTX}px;top:{(CHT - BTH) // 2}px;width:{BTW}px;height:{BTH}px;border-radius:3px;overflow:hidden;
  box-shadow:0 10px 24px rgba(0,0,0,.55)}}
#btn .t1,#btn .t2{{position:absolute;left:0;top:0;width:100%;height:100%;display:flex;align-items:center;justify-content:center;gap:14px;font-family:YU;font-size:36px;letter-spacing:.1em}}
#btn .t1{{background:{Y} url(tex/paper_y.jpg) center/1920px 1080px;color:{K}}}
#btn .t2{{background:#0E0E0D url(tex/paper_k.jpg) center/1920px 1080px;color:{Y};box-shadow:inset 0 0 0 2px rgba(255,227,0,.75);opacity:0;font-size:32px}}
#bell{{position:absolute;left:{CWD - 40 - BELL}px;top:{(CHT - BELL) // 2}px;width:{BELL}px;height:{BELL}px;border-radius:3px;
  background:#F4F1EA url(tex/paper_w.jpg) center/1920px 1080px;display:flex;align-items:center;justify-content:center;box-shadow:0 10px 24px rgba(0,0,0,.55)}}
.arc{{position:absolute;top:50%;width:20px;height:48px;margin-top:-24px;border:3px solid {Y};border-radius:50%;opacity:0}}
.arc.l{{left:-28px;border-right:none;border-top-color:transparent;border-bottom-color:transparent}}
.arc.r{{right:-28px;border-left:none;border-top-color:transparent;border-bottom-color:transparent}}
#lk{{position:absolute;left:{960 - 170}px;top:708px;width:340px;height:110px;border:1px solid rgba(255,227,0,.6);border-radius:4px;overflow:hidden;
  background:#121211 url(tex/paper_k.jpg) center/1920px 1080px;box-shadow:0 22px 50px rgba(0,0,0,.6)}}
#lkf{{position:absolute;inset:0;background:{Y} url(tex/paper_y.jpg) center/1920px 1080px;opacity:0}}
#lkin{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:20px;font-family:YU;font-size:40px;letter-spacing:.14em;color:#fff}}
.pt{{position:absolute;width:14px;height:14px;margin:-7px;border-radius:50%;opacity:0}}
</style>"""


def build(name="cta"):
    c = Cue(name); dur = c.dur
    lead = times(c, "If this gave you something to think about")
    sub = c.at("subscribe")
    miss = times(c, "so you don't miss the next chapter")
    like = times(c, "like the video")
    help_ = times(c, "help more people find this series")
    copy_asset(name, AVATAR, "avatar.png")

    bell_svg = (f'<svg id="bsv" viewBox="0 0 24 24" style="width:58px;height:58px;stroke:{K};stroke-width:1.8;overflow:visible">'
                f'<path class="ln" d="M6 16.5V11a6 6 0 0 1 12 0v5.5l1.6 2H4.4z"/><path class="ln" d="M10 21a2.1 2.1 0 0 0 4 0"/><path class="ln" d="M12 3v2"/></svg>')
    thumb = (f'<svg id="th" viewBox="0 0 24 24" style="width:50px;height:50px;stroke:#fff;stroke-width:1.7;overflow:visible"><g style="stroke-dasharray:1 1">'
             f'<path class="ln d" pathLength="1" d="M7.5 10.5V20.5H3.5V10.5z"/>'
             f'<path class="ln d" pathLength="1" d="M7.5 10.5l3.6-7c1.5 0 2.5 1.2 2.2 2.7L12.7 9.5H19a2 2 0 0 1 2 2.4l-1.4 6.9a2.1 2.1 0 0 1-2 1.7H7.5"/></g></svg>')
    card = (f'<div class="card" id="sb" style="left:{CX}px;top:{CY}px;width:{CWD}px;height:{CHT}px">'
            f'<div id="av" style="position:absolute;left:40px;top:{(CHT - 140) // 2}px;width:140px;height:140px;border-radius:50%;'
            f'box-shadow:0 0 0 4px {Y},0 10px 26px rgba(0,0,0,.6)"><img src="avatar.png" style="width:100%;height:100%;border-radius:50%;display:block"/></div>'
            f'<div class="yu w" id="nm" style="position:absolute;left:216px;top:{CHT // 2 - 32}px;font-size:66px;white-space:nowrap">DAN MEJIA</div>'
            f'<div id="btn"><div class="t1" id="t1">SUBSCRIBE</div><div class="t2" id="t2">'
            f'<svg viewBox="0 0 24 24" style="width:34px;height:34px;stroke:{Y};stroke-width:2.6"><path class="ln" d="M4 12.5l5 5L20 6.5"/></svg>SUBSCRIBED</div></div>'
            f'<div id="bell"><span class="arc l"></span><span class="arc r"></span>{bell_svg}</div>'
            f'<i class="sheen" id="ssh"></i></div>')
    body = [CSS2, amb_html(960, 480, 1500), gl("cg", 960, CY + CHT / 2, 1100),
            T("ld", W("IF THIS GAVE YOU SOMETHING TO", "", "lw") + ' <span class="lw bh y" style="display:inline-block;font-size:84px">think</span> ' + W("ABOUT,", "", "lw"),
              0, 244, 1920, 60, "yu w", "center"),
            card,
            T("ms", W("SO YOU DON'T MISS THE NEXT CHAPTER", "", "mw"), 0, CY + CHT + 40, 1920, 26, "mm g", "center", "letter-spacing:.24em"),
            f'<div id="lk"><div id="lkf"></div><div id="lkin">{thumb}<span id="lkt">LIKE</span></div></div>',
            T("hp", W("HELP MORE PEOPLE FIND THIS SERIES", "", "hw"), 0, 874, 1920, 30, "mm w", "center", "letter-spacing:.24em"),
            '<div id="pts"></div>',
            '<div class="a" id="cur" style="left:0;top:0;width:64px;height:64px;opacity:0;filter:drop-shadow(0 6px 8px rgba(0,0,0,.6))">'
            '<svg viewBox="0 0 24 24" style="width:100%;height:100%"><path d="M5 2.5v17l4.6-4.3 3.1 7.1 3.1-1.4-3.1-6.9H19z" fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg></div>',
            '<div class="a" id="cr" style="left:0;top:0;width:24px;height:24px;margin:-12px;border-radius:50%;border:3px solid rgba(255,255,255,.95);opacity:0"></div>',
            ]
    bx, by = CX + BTX + BTW * .55, CY + (CHT - BTH) / 2 + BTH * .6     # click point on button
    lx, ly = 960 + 60, 708 + 66                                        # click point on like chip
    t_card = max(lead[-1] - .55, .3)
    js = [ambient(dur, (1, 1.035)), 'tl.set("#cg",{opacity:0},0);',
          words_on("#ld .lw", lead, .06, .5, 26, 10),
          f'tl.fromTo("#sb",{{opacity:0,y:70,scale:.86,rotationY:-24,rotationX:8,transformPerspective:1500}},{{opacity:1,y:0,scale:1,rotationY:-4,rotationX:0,duration:.8,ease:"back.out(1.5)"}},{t_card:.3f});',
          f'tl.to("#sb",{{rotationY:3,duration:{dur - t_card - .8:.2f},ease:"sine.inOut"}},{t_card + .8:.3f});',
          f'tl.fromTo("#av",{{scale:.5}},{{scale:1,duration:.6,ease:"back.out(2.4)"}},{t_card + .12:.3f});',
          f'tl.fromTo("#ssh",{{x:0}},{{x:1500,duration:.9,ease:"power2.inOut"}},{t_card + .25:.3f});',
          f'tl.fromTo("#cg",{{opacity:0}},{{opacity:.8,duration:.8}},{t_card:.3f});',
          # cursor -> subscribe
          f'tl.set("#cur",{{x:1640,y:820}},0);tl.to("#cur",{{opacity:1,duration:.2}},{sub - .55:.3f});',
          f'tl.to("#cur",{{x:{bx:.0f},y:{by:.0f},duration:.5,ease:"power3.inOut"}},{sub - .55:.3f});',
          f'tl.to("#cur",{{scale:.82,duration:.08}},{sub - .03:.3f});tl.to("#cur",{{scale:1,duration:.2,ease:"back.out(3)"}},{sub + .06:.3f});',
          f'tl.set("#cr",{{x:{bx + 4:.0f},y:{by + 4:.0f}}},0);tl.fromTo("#cr",{{opacity:.95,scale:.4}},{{opacity:0,scale:4.4,duration:.55,ease:"power2.out",immediateRender:false}},{sub:.3f});',
          f'press("#btn",{sub - .03:.3f});',
          f'tl.to("#t1",{{opacity:0,y:-20,duration:.18}},{sub + .04:.3f});tl.fromTo("#t2",{{opacity:0,y:22}},{{opacity:1,y:0,duration:.3,ease:"back.out(2)"}},{sub + .1:.3f});',
          f'tl.to("#bell",{{background:"{Y}",duration:.15}},{sub + .16:.3f});',
          f'tl.to("#bell",{{scale:1.18,duration:.14,ease:"power2.out"}},{sub + .16:.3f});tl.to("#bell",{{scale:1,duration:.45,ease:"elastic.out(1,.45)"}},{sub + .3:.3f});',
          f'tl.to("#cur",{{opacity:0,x:"+=90",y:"+=150",duration:.4,ease:"power2.in"}},{sub + .45:.3f});',
          ]
    tt = sub + .22
    for a, d in [(26, .1), (-22, .14), (17, .14), (-12, .14), (7, .14), (-3, .14), (0, .14)]:
        js.append(f'tl.to("#bsv",{{rotation:{a},transformOrigin:"50% 10%",duration:{d},ease:"sine.inOut"}},{tt:.3f});'); tt += d
    for s in (".arc.l", ".arc.r"):
        for o in (.22, .56):
            js.append(f'tl.fromTo("#bell {s}",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.16,immediateRender:false}},{sub + o:.3f});tl.to("#bell {s}",{{opacity:0,duration:.22}},{sub + o + .18:.3f});')
    js += [words_on("#ms .mw", miss, .06, .5, 14, 8),
           # like
           f'tl.fromTo("#lk",{{opacity:0,y:40,scale:.7,filter:"blur(8px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:.55,ease:"back.out(2.2)"}},{like[0] - .12:.3f});',
           f'draw("#th .d",{like[0] - .08:.3f},.5,"expo.out");',
           f'tl.set("#cur",{{x:1500,y:900,scale:1}},{like[0] - .2:.3f});tl.to("#cur",{{opacity:1,duration:.15}},{like[0] - .1:.3f});',
           f'tl.to("#cur",{{x:{lx},y:{ly},duration:{max(like[2] - like[0] - .05, .3):.2f},ease:"power3.inOut"}},{like[0] - .1:.3f});',
           f'tl.to("#cur",{{scale:.82,duration:.08}},{like[2] - .06:.3f});tl.to("#cur",{{scale:1,duration:.2,ease:"back.out(3)"}},{like[2] + .03:.3f});',
           f'tl.fromTo("#cr",{{x:{lx + 4},y:{ly + 4},opacity:.95,scale:.4}},{{x:{lx + 4},y:{ly + 4},opacity:0,scale:4.4,duration:.55,ease:"power2.out",immediateRender:false}},{like[2]:.3f});',
           f'tl.to("#lkf",{{opacity:1,duration:.18}},{like[2]:.3f});tl.to("#lkin",{{color:"#0B0B0B",duration:.15}},{like[2]:.3f});tl.to("#th",{{stroke:"#0B0B0B",duration:.15}},{like[2]:.3f});',
           f'tl.to("#th",{{rotation:-22,y:-8,scale:1.35,transformOrigin:"50% 80%",duration:.16,ease:"power2.out"}},{like[2]:.3f});tl.to("#th",{{rotation:0,y:0,scale:1,duration:.45,ease:"elastic.out(1.1,.4)"}},{like[2] + .16:.3f});',
           f'press("#lk",{like[2]:.3f});',
           f'tl.to("#cur",{{opacity:0,x:"+=80",y:"+=140",duration:.4,ease:"power2.in"}},{like[2] + .4:.3f});',
           words_on("#hp .hw", help_, .06, .5, 14, 8),
           ]
    # particle burst on like
    js.append(f'(()=>{{const P=document.getElementById("pts");for(let i=0;i<16;i++){{const d=document.createElement("div");d.className="pt";d.style.left="{960 - 100}px";d.style.top="{708 + 55}px";'
              f'd.style.background=i%3?"#FFE300":"#fff";P.appendChild(d);const a=i/16*Math.PI*2+.3,r=110+((i*37)%70);'
              f'tl.fromTo(d,{{opacity:1,x:0,y:0,scale:1}},{{x:Math.cos(a)*r,y:Math.sin(a)*r,opacity:0,scale:.2,duration:.7,ease:"power3.out",immediateRender:false}},{like[2] + .02:.3f});tl.set(d,{{opacity:0}},0);}}}})();')
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("cta"); print(stills("cta"))
