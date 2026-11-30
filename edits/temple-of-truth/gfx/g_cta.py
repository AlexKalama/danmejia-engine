"""r4 (Dan 22:01): subscribe + like motion graphic over the outro, house black/yellow print style (book-doc g_cta family), as an
alpha overlay in the top-left band so Dan and Ash stay clear: one card [avatar | DAN MEJIA | LIKE | SUBSCRIBE | bell].
Card springs in on "if you like this content", the cursor clicks LIKE on "like" (fills yellow, thumb pops, particles),
then SUBSCRIBE on "subscribe" (-> SUBSCRIBED, bell rings), holds through "see you in the next one", blurs out."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

AVATAR = "/Users/aktorking/Downloads/danmejia-engine/tools/cinematic/dyn_cta_print/avatar.png"
CX, CY, CWD, CHT = 48, 40, 992, 136
AV = 100; LKX, LKW = 440, 170; SBX, SBW = 626, 250; BH = 76; BLX = 892; BTOP = (CHT - BH) // 2
CSS2 = f"""<style>
.card{{position:absolute;border:1px solid rgba(255,227,0,.62);border-radius:4px;background:#121211 url(tex/paper_k.jpg) center/1920px 1080px;
  box-shadow:0 26px 60px rgba(0,0,0,.6),0 6px 16px rgba(0,0,0,.45);overflow:hidden}}
.sheen{{position:absolute;top:-30%;bottom:-30%;left:-30%;width:22%;transform:skewX(-20deg);background:linear-gradient(90deg,rgba(255,227,0,0),rgba(255,227,0,.16),rgba(255,227,0,0))}}
.bt{{position:absolute;top:{BTOP}px;height:{BH}px;border-radius:3px;overflow:hidden;box-shadow:0 8px 18px rgba(0,0,0,.5)}}
.bt .f{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:12px;font-family:YU;letter-spacing:.1em}}
#sbt .t1{{background:{Y} url(tex/paper_y.jpg) center/1920px 1080px;color:{K};font-size:28px}}
#sbt .t2{{background:#0E0E0D url(tex/paper_k.jpg) center/1920px 1080px;color:{Y};box-shadow:inset 0 0 0 2px rgba(255,227,0,.75);opacity:0;font-size:25px}}
#lk{{background:#0E0E0D url(tex/paper_k.jpg) center/1920px 1080px;box-shadow:inset 0 0 0 1px rgba(255,227,0,.6),0 8px 18px rgba(0,0,0,.5)}}
#lkf{{position:absolute;inset:0;background:{Y} url(tex/paper_y.jpg) center/1920px 1080px;opacity:0}}
#lkin{{color:#fff;font-size:30px}}
#bell{{position:absolute;left:{BLX}px;top:{BTOP}px;width:{BH}px;height:{BH}px;border-radius:3px;
  background:#F4F1EA url(tex/paper_w.jpg) center/1920px 1080px;display:flex;align-items:center;justify-content:center;box-shadow:0 8px 18px rgba(0,0,0,.5)}}
.arc{{position:absolute;top:50%;width:16px;height:38px;margin-top:-19px;border:3px solid {Y};border-radius:50%;opacity:0}}
.arc.l{{left:-22px;border-right:none;border-top-color:transparent;border-bottom-color:transparent}}
.arc.r{{right:-22px;border-left:none;border-top-color:transparent;border-bottom-color:transparent}}
.pt{{position:absolute;width:12px;height:12px;margin:-6px;border-radius:50%;opacity:0}}
</style>"""


def build(name="cta"):
    c = Cue(name); dur = c.dur
    t_in = max(c.at("if") - .45, .05)
    like = c.at("like"); sub = c.at("subscribe"); bye = c.at("next one", end=True) if hasattr(c, "at") else dur - 1
    copy_asset(name, AVATAR, "avatar.png")
    bell_svg = (f'<svg id="bsv" viewBox="0 0 24 24" style="width:44px;height:44px;stroke:{K};stroke-width:1.8;overflow:visible">'
                f'<path class="ln" d="M6 16.5V11a6 6 0 0 1 12 0v5.5l1.6 2H4.4z"/><path class="ln" d="M10 21a2.1 2.1 0 0 0 4 0"/><path class="ln" d="M12 3v2"/></svg>')
    thumb = (f'<svg id="th" viewBox="0 0 24 24" style="width:38px;height:38px;stroke:#fff;stroke-width:1.7;overflow:visible"><g style="stroke-dasharray:1 1">'
             f'<path class="ln d" pathLength="1" d="M7.5 10.5V20.5H3.5V10.5z"/>'
             f'<path class="ln d" pathLength="1" d="M7.5 10.5l3.6-7c1.5 0 2.5 1.2 2.2 2.7L12.7 9.5H19a2 2 0 0 1 2 2.4l-1.4 6.9a2.1 2.1 0 0 1-2 1.7H7.5"/></g></svg>')
    card = (f'<div class="card" id="sb" style="left:{CX}px;top:{CY}px;width:{CWD}px;height:{CHT}px">'
            f'<div id="av" style="position:absolute;left:22px;top:{(CHT - AV) // 2}px;width:{AV}px;height:{AV}px;border-radius:50%;'
            f'box-shadow:0 0 0 3px {Y},0 8px 20px rgba(0,0,0,.6)"><img src="avatar.png" style="width:100%;height:100%;border-radius:50%;display:block"/></div>'
            f'<div class="yu w" id="nm" style="position:absolute;left:142px;top:{CHT // 2 - 24}px;font-size:46px;white-space:nowrap">DAN MEJIA</div>'
            f'<div class="bt" id="lk" style="left:{LKX}px;width:{LKW}px"><div id="lkf"></div><div class="f" id="lkin">{thumb}<span>LIKE</span></div></div>'
            f'<div class="bt" id="sbt" style="left:{SBX}px;width:{SBW}px"><div class="f t1" id="t1">SUBSCRIBE</div><div class="f t2" id="t2">'
            f'<svg viewBox="0 0 24 24" style="width:28px;height:28px;stroke:{Y};stroke-width:2.6"><path class="ln" d="M4 12.5l5 5L20 6.5"/></svg>SUBSCRIBED</div></div>'
            f'<div id="bell"><span class="arc l"></span><span class="arc r"></span>{bell_svg}</div>'
            f'<i class="sheen" id="ssh"></i></div>')
    body = [CSS2, card, '<div id="pts"></div>',
            '<div class="a" id="cur" style="left:0;top:0;width:52px;height:52px;opacity:0;filter:drop-shadow(0 5px 7px rgba(0,0,0,.6))">'
            '<svg viewBox="0 0 24 24" style="width:100%;height:100%"><path d="M5 2.5v17l4.6-4.3 3.1 7.1 3.1-1.4-3.1-6.9H19z" fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg></div>',
            '<div class="a" id="cr" style="left:0;top:0;width:22px;height:22px;margin:-11px;border-radius:50%;border:3px solid rgba(255,255,255,.95);opacity:0"></div>']
    lx, ly = CX + LKX + LKW * .55, CY + BTOP + BH * .62
    bx, by = CX + SBX + SBW * .55, CY + BTOP + BH * .62
    t_out = min(max(bye + .5, sub + 1.6), dur - .55)
    js = [f'tl.fromTo("#sb",{{opacity:0,y:-50,scale:.88,rotationX:-18,transformPerspective:1400,filter:"blur(10px)"}},{{opacity:1,y:0,scale:1,rotationX:0,filter:"blur(0px)",duration:.75,ease:"back.out(1.5)"}},{t_in:.3f});',
          f'tl.fromTo("#av",{{scale:.5}},{{scale:1,duration:.6,ease:"back.out(2.4)"}},{t_in + .12:.3f});',
          f'tl.fromTo("#nm",{{opacity:0,x:-16,letterSpacing:".3em"}},{{opacity:1,x:0,letterSpacing:".02em",duration:.7,ease:"expo.out"}},{t_in + .18:.3f});',
          f'tl.fromTo("#ssh",{{x:0}},{{x:1400,duration:.9,ease:"power2.inOut"}},{t_in + .3:.3f});',
          f'draw("#th .d",{t_in + .25:.3f},.5,"expo.out");',
          # cursor -> LIKE on "like"
          f'tl.set("#cur",{{x:{lx + 120:.0f},y:{ly + 220:.0f}}},0);tl.to("#cur",{{opacity:1,duration:.15}},{like - .5:.3f});',
          f'tl.to("#cur",{{x:{lx:.0f},y:{ly:.0f},duration:.45,ease:"power3.inOut"}},{like - .5:.3f});',
          f'tl.to("#cur",{{scale:.82,duration:.08}},{like - .03:.3f});tl.to("#cur",{{scale:1,duration:.2,ease:"back.out(3)"}},{like + .06:.3f});',
          f'tl.fromTo("#cr",{{x:{lx + 4:.0f},y:{ly + 4:.0f},opacity:.95,scale:.4}},{{x:{lx + 4:.0f},y:{ly + 4:.0f},opacity:0,scale:4,duration:.5,ease:"power2.out",immediateRender:false}},{like:.3f});',
          f'tl.to("#lkf",{{opacity:1,duration:.16}},{like:.3f});tl.to("#lkin",{{color:"#0B0B0B",duration:.14}},{like:.3f});tl.to("#th",{{stroke:"#0B0B0B",duration:.14}},{like:.3f});',
          f'tl.to("#th",{{rotation:-22,y:-6,scale:1.35,transformOrigin:"50% 80%",duration:.16,ease:"power2.out"}},{like:.3f});tl.to("#th",{{rotation:0,y:0,scale:1,duration:.45,ease:"elastic.out(1.1,.4)"}},{like + .16:.3f});',
          f'press("#lk",{like:.3f});',
          # cursor glides on to SUBSCRIBE on "subscribe"
          f'tl.to("#cur",{{x:{bx:.0f},y:{by:.0f},duration:{max(min(sub - like - .3, .8), .35):.2f},ease:"power3.inOut"}},{max(sub - .7, like + .3):.3f});',
          f'tl.to("#cur",{{scale:.82,duration:.08}},{sub - .03:.3f});tl.to("#cur",{{scale:1,duration:.2,ease:"back.out(3)"}},{sub + .06:.3f});',
          f'tl.fromTo("#cr",{{x:{bx + 4:.0f},y:{by + 4:.0f},opacity:.95,scale:.4}},{{x:{bx + 4:.0f},y:{by + 4:.0f},opacity:0,scale:4,duration:.5,ease:"power2.out",immediateRender:false}},{sub:.3f});',
          f'press("#sbt",{sub - .03:.3f});',
          f'tl.to("#t1",{{opacity:0,y:-18,duration:.18}},{sub + .04:.3f});tl.fromTo("#t2",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.3,ease:"back.out(2)"}},{sub + .1:.3f});',
          f'tl.to("#bell",{{background:"{Y}",duration:.15}},{sub + .16:.3f});',
          f'tl.to("#bell",{{scale:1.18,duration:.14,ease:"power2.out"}},{sub + .16:.3f});tl.to("#bell",{{scale:1,duration:.45,ease:"elastic.out(1,.45)"}},{sub + .3:.3f});',
          f'tl.to("#cur",{{opacity:0,x:"+=80",y:"+=130",duration:.4,ease:"power2.in"}},{sub + .45:.3f});',
          f'tl.to("#sb",{{opacity:0,y:-30,filter:"blur(12px)",duration:.45,ease:"power2.in"}},{t_out:.3f});']
    tt = sub + .22
    for a, d in [(26, .1), (-22, .14), (17, .14), (-12, .14), (7, .14), (-3, .14), (0, .14)]:
        js.append(f'tl.to("#bsv",{{rotation:{a},transformOrigin:"50% 10%",duration:{d},ease:"sine.inOut"}},{tt:.3f});'); tt += d
    for s in (".arc.l", ".arc.r"):
        for o in (.22, .56):
            js.append(f'tl.fromTo("#bell {s}",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.16,immediateRender:false}},{sub + o:.3f});tl.to("#bell {s}",{{opacity:0,duration:.22}},{sub + o + .18:.3f});')
    js.append(f'(()=>{{const P=document.getElementById("pts");for(let i=0;i<14;i++){{const d=document.createElement("div");d.className="pt";d.style.left="{CX + LKX + 50}px";d.style.top="{CY + BTOP + BH // 2}px";'
              f'd.style.background=i%3?"#FFE300":"#fff";P.appendChild(d);const a=i/14*Math.PI*2+.3,r=80+((i*37)%60);'
              f'tl.fromTo(d,{{opacity:1,x:0,y:0,scale:1}},{{x:Math.cos(a)*r,y:Math.sin(a)*r,opacity:0,scale:.2,duration:.7,ease:"power3.out",immediateRender:false}},{like + .02:.3f});tl.set(d,{{opacity:0}},0);}}}})();')
    write(name, "".join(body), "\n".join(js), dur, alpha=True)


if __name__ == "__main__":
    build(); render("cta"); print(stills("cta"))
