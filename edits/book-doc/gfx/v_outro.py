"""Shorts outro, three variations in the book-doc print style (black paper, #FFE300, YU-Helvetica / Bodoni-H / Archivo / Metropolis),
1080x1920, 4.0 s, replacing the old black SHORTS OUTRO FOOTAGE. Same message as the old one (WATCH THE FULL EPISODE ON YOUTUBE + channel
card + SUBSCRIBE), rebuilt as premium motion: Dan's real avatar, the real YouTube mark (Simple Icons, brand red), cursor press
SUBSCRIBE -> SUBSCRIBED, bell ring, LIKE fill with particles. Everything inside the safe column x 64-888, y 288-1480.
  v_outro_a  CARD     logo + ring pulse, WATCH THE FULL EPISODE / on YouTube, channel card, SUBSCRIBE + bell + LIKE row
  v_outro_b  HERO     big avatar in a drawn yellow ring with a YouTube badge, DAN FREE MIND, LIKE then SUBSCRIBE
  v_outro_c  KINETIC  giant Archivo WATCH / THE FULL / EPISODE slam, YouTube strip, white channel pill with SUBSCRIBE, LIKE
The OUTRO_SFX dict gives the sound hits (s from the outro start) that shorts/build.py lays under each.
Run:  cd gfx && GFX_PORTRAIT=1 PATH=$HOME/.local/bin:$PATH python3 v_outro.py [a b c]"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

AVATAR = "/Users/aktorking/Downloads/danmejia-engine/tools/cinematic/dyn_cta_print/avatar.png"
YT = "/Users/aktorking/Downloads/danmejia-engine/library/brands/youtube.svg"
DUR = 4.0; CX = 476; RED = "#FF0000"
NAME, TAG, HANDLE = "DAN FREE MIND", "MASTER YOUR MIND. LIVE FREE.", "@DANFREEMIND"
OUTRO_SFX = {"a": [(0.05, "whoosh 4 Low.mp3", -14), (1.75, "HUD Screen - 01.wav", -12), (2.55, "Flare two.wav", -16)],
             "b": [(0.05, "whoosh 4 Low.mp3", -14), (1.70, "Flare two.wav", -16), (2.35, "HUD Screen - 01.wav", -12)],
             "c": [(0.05, "Cinematic Sub Drop - 02.wav", -14), (2.10, "HUD Screen - 01.wav", -12), (2.60, "Flare two.wav", -16)]}

CSS2 = f"""<style>
.card{{position:absolute;border:1px solid rgba(255,227,0,.62);border-radius:6px;background:#121211 url(tex/paper_k.jpg) center/1080px 1920px;
  box-shadow:0 34px 80px rgba(0,0,0,.7),0 8px 20px rgba(0,0,0,.5);overflow:hidden}}
.sheen{{position:absolute;top:-30%;bottom:-30%;left:-30%;width:22%;transform:skewX(-20deg);background:linear-gradient(90deg,rgba(255,227,0,0),rgba(255,227,0,.18),rgba(255,227,0,0))}}
.btn{{position:absolute;border-radius:4px;overflow:hidden;box-shadow:0 10px 24px rgba(0,0,0,.55)}}
.btn .t1,.btn .t2{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:14px;font-family:YU;letter-spacing:.1em}}
.btn .t1{{background:{Y} url(tex/paper_y.jpg) center/1080px 1920px;color:{K}}}
.btn .t2{{background:#0E0E0D url(tex/paper_k.jpg) center/1080px 1920px;color:{Y};box-shadow:inset 0 0 0 2px rgba(255,227,0,.8);opacity:0}}
.bell{{position:absolute;border-radius:4px;background:#F4F1EA url(tex/paper_w.jpg) center/1080px 1920px;display:flex;align-items:center;justify-content:center;
  box-shadow:0 10px 24px rgba(0,0,0,.55)}}
.lk{{position:absolute;border:1px solid rgba(255,227,0,.6);border-radius:4px;overflow:hidden;background:#121211 url(tex/paper_k.jpg) center/1080px 1920px;
  box-shadow:0 18px 40px rgba(0,0,0,.6)}}
.lkf{{position:absolute;inset:0;background:{Y} url(tex/paper_y.jpg) center/1080px 1920px;opacity:0}}
.lkin{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:16px;font-family:YU;letter-spacing:.12em;color:#fff}}
.pt{{position:absolute;width:12px;height:12px;margin:-6px;border-radius:50%;background:{Y};opacity:0}}
.av{{position:absolute;border-radius:50%;overflow:hidden;box-shadow:0 0 0 4px {Y},0 12px 30px rgba(0,0,0,.6)}}
.av img{{width:100%;height:100%;display:block}}
.ytl{{position:absolute;filter:drop-shadow(0 10px 24px rgba(0,0,0,.6)) drop-shadow(0 0 22px rgba(255,0,0,.25))}}
.ring{{position:absolute;border-radius:50%;border:3px solid {Y};opacity:0}}
</style>"""


def yt(idn, x, y, w, extra=""):
    d = open(YT).read().split('d="')[1].split('"')[0]
    return (f'<svg class="ytl" id="{idn}" viewBox="0 0 24 24" style="left:{x}px;top:{y}px;width:{w}px;height:{w}px;{extra}">'
            f'<rect x="7" y="7" width="10" height="10" fill="#fff"/><path d="{d}" fill="{RED}"/></svg>')


def bell_svg(s=52):
    return (f'<svg class="bsv" viewBox="0 0 24 24" style="width:{s}px;height:{s}px;stroke:{K};stroke-width:1.9;overflow:visible">'
            f'<path class="ln" d="M6 16.5V11a6 6 0 0 1 12 0v5.5l1.6 2H4.4z"/><path class="ln" d="M10 21a2.1 2.1 0 0 0 4 0"/><path class="ln" d="M12 3v2"/></svg>')


def thumb(s=44, col="#fff"):
    return (f'<svg class="th" viewBox="0 0 24 24" style="width:{s}px;height:{s}px;stroke:{col};stroke-width:1.8;overflow:visible"><g style="stroke-dasharray:1 1">'
            f'<path class="ln d" pathLength="1" d="M7.5 10.5V20.5H3.5V10.5z"/>'
            f'<path class="ln d" pathLength="1" d="M7.5 10.5l3.6-7c1.5 0 2.5 1.2 2.2 2.7L12.7 9.5H19a2 2 0 0 1 2 2.4l-1.4 6.9a2.1 2.1 0 0 1-2 1.7H7.5"/></g></svg>')


def subbtn(idn, x, y, w, h, fs):
    return (f'<div class="btn" id="{idn}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
            f'<div class="t1" style="font-size:{fs}px">SUBSCRIBE</div><div class="t2" style="font-size:{fs * .9:.0f}px">'
            f'<svg viewBox="0 0 24 24" style="width:{fs}px;height:{fs}px;stroke:{Y};stroke-width:2.6"><path class="ln" d="M4 12.5l5 5L20 6.5"/></svg>SUBSCRIBED</div></div>')


def likechip(idn, x, y, w, h, fs):
    return (f'<div class="lk" id="{idn}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="lkf"></div>'
            f'<div class="lkin">{thumb(fs + 8)}<span class="lkt" style="font-size:{fs}px">LIKE</span></div></div>')


CURSOR = ('<div class="a" id="cur" style="left:0;top:0;width:60px;height:60px;opacity:0;filter:drop-shadow(0 6px 8px rgba(0,0,0,.6))">'
          '<svg viewBox="0 0 24 24" style="width:100%;height:100%"><path d="M5 2.5v17l4.6-4.3 3.1 7.1 3.1-1.4-3.1-6.9H19z" fill="#fff" stroke="#111" '
          'stroke-width="1.4" stroke-linejoin="round"/></svg></div>'
          '<div class="a" id="cr" style="left:0;top:0;width:24px;height:24px;margin:-12px;border-radius:50%;border:3px solid rgba(255,255,255,.95);opacity:0"></div>'
          + "".join(f'<i class="pt" id="p{i}"></i>' for i in range(10)))


def cursor_js(pts):
    """pts: [(t_press, x, y)] in order; cursor flies in from the lower right, presses each, leaves"""
    js = ['tl.set("#cur",{x:900,y:1560},0);']
    t0 = pts[0][0] - .5
    js.append(f'tl.to("#cur",{{opacity:1,duration:.2}},{t0:.3f});')
    for t, x, y in pts:
        js += [f'tl.to("#cur",{{x:{x:.0f},y:{y:.0f},duration:.45,ease:"power3.inOut"}},{t - .48:.3f});',
               f'tl.to("#cur",{{scale:.82,duration:.07}},{t - .03:.3f});tl.to("#cur",{{scale:1,duration:.2,ease:"back.out(3)"}},{t + .05:.3f});',
               f'tl.set("#cr",{{x:{x + 4:.0f},y:{y + 4:.0f}}},{t - .01:.3f});'
               f'tl.fromTo("#cr",{{opacity:.95,scale:.4}},{{opacity:0,scale:4.2,duration:.5,ease:"power2.out",immediateRender:false}},{t:.3f});']
    js.append(f'tl.to("#cur",{{x:980,y:1700,opacity:0,duration:.5,ease:"power2.in"}},{pts[-1][0] + .45:.3f});')
    return "".join(js)


def sub_js(idn, t):
    return (f'press("#{idn}",{t:.3f});tl.to("#{idn} .t2",{{opacity:1,duration:.18}},{t + .05:.3f});'
            f'tl.to("#{idn} .t1",{{opacity:0,duration:.18}},{t + .05:.3f});')


def bell_js(idn, t):
    return (f'tl.fromTo("#{idn} .bsv",{{rotation:0}},{{keyframes:[{{rotation:-22,duration:.07}},{{rotation:18,duration:.08}},{{rotation:-12,duration:.08}},'
            f'{{rotation:8,duration:.08}},{{rotation:0,duration:.1}}],transformOrigin:"50% 8%"}},{t:.3f});'
            f'tl.fromTo("#{idn}",{{boxShadow:"0 0 0 0 rgba(255,227,0,.0)"}},{{boxShadow:"0 0 0 6px rgba(255,227,0,.55)",duration:.15,yoyo:true,repeat:1}},{t:.3f});')


def like_js(idn, t, cx, cy):
    js = [f'press("#{idn}",{t:.3f});tl.to("#{idn} .lkf",{{opacity:1,duration:.15}},{t + .04:.3f});',
          f'tl.to(["#{idn} .lkt"],{{color:"{K}",duration:.15}},{t + .04:.3f});tl.to("#{idn} .th",{{stroke:"{K}",duration:.15}},{t + .04:.3f});',
          f'tl.fromTo("#{idn} .th",{{rotation:0,scale:1}},{{keyframes:[{{rotation:-18,scale:1.3,duration:.14}},{{rotation:0,scale:1,duration:.3,ease:"back.out(3)"}}]}},{t + .04:.3f});']
    import math
    for i in range(10):
        a = i / 10 * 2 * math.pi; r = 110 + (i % 3) * 22
        js.append(f'tl.set("#p{i}",{{x:{cx:.0f},y:{cy:.0f}}},{t:.3f});tl.fromTo("#p{i}",{{opacity:1,scale:1}},{{x:{cx + math.cos(a) * r:.0f},'
                  f'y:{cy + math.sin(a) * r:.0f},opacity:0,scale:.3,duration:.6,ease:"power3.out",immediateRender:false}},{t + .03:.3f});')
    return "".join(js)


def exit_js(t=3.5):
    return f'tl.to("#cam",{{opacity:0,filter:"blur(16px)",scale:1.06,duration:{DUR - t:.2f},ease:"power2.in"}},{t:.3f});'


# ------------------------------------------------------------------ A: CARD
def build_a():
    name = "v_outro_a"
    cy0, ch = 880, 190; cl, cw = 76, 800
    ry = 1120; bh = 104
    body = [CSS2, gl("amb", CX, 820, 1400), gl("lg", CX, 500, 700),
            f'<div class="ring" id="rg" style="left:{CX - 140}px;top:{500 - 140}px;width:280px;height:280px"></div>',
            yt("yt", CX - 95, 405, 190),
            T("wt", W("WATCH THE FULL EPISODE", "", "ww"), 64, 640, 824, 60, "yu w", "center", "white-space:nowrap"),
            T("oy", W("on YouTube", "", "ow"), 64, 718, 824, 118, "bh y", "center", "white-space:nowrap"),
            f'<div class="card" id="cd" style="left:{cl}px;top:{cy0}px;width:{cw}px;height:{ch}px">'
            f'<div class="av" id="av" style="left:34px;top:{(ch - 128) // 2}px;width:128px;height:128px"><img src="avatar.png"/></div>'
            f'<div class="yu w" id="nm" style="position:absolute;left:196px;top:50px;font-size:58px;white-space:nowrap">{NAME}</div>'
            f'<div class="mm g" id="tg" style="position:absolute;left:198px;top:122px;font-size:21px;white-space:nowrap">{TAG}</div>'
            f'<i class="sheen" id="csh"></i></div>',
            subbtn("sb", cl, ry, 470, bh, 38),
            f'<div class="bell" id="bl" style="left:{cl + 490}px;top:{ry}px;width:{bh}px;height:{bh}px">{bell_svg()}</div>',
            likechip("lk", cl + 614, ry, 186, bh, 32),
            CURSOR]
    sx, sy = cl + 300, ry + 64; lx, ly = cl + 614 + 120, ry + 64
    js = [ambient(DUR, (1, 1.04)),
          f'tl.fromTo("#yt",{{opacity:0,scale:.3,rotation:-14}},{{opacity:1,scale:1,rotation:0,duration:.6,ease:"back.out(2.4)"}},.08);',
          f'tl.fromTo("#lg",{{opacity:0}},{{opacity:1,duration:.6}},.08);',
          f'tl.fromTo("#rg",{{opacity:.9,scale:.6}},{{opacity:0,scale:1.7,duration:.9,ease:"power2.out"}},.3);',
          f'tl.fromTo("#rg",{{opacity:.6,scale:.6}},{{opacity:0,scale:1.7,duration:.9,ease:"power2.out",immediateRender:false}},.62);',
          f'tl.to("#yt",{{y:-8,duration:1.1,ease:"sine.inOut",yoyo:true,repeat:2}},.75);',
          words_in("#wt .ww", .28, .06, .5),
          f'tl.fromTo("#oy .ow",{{opacity:0,y:40,scale:1.2,filter:"blur(14px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:.6,ease:"expo.out",stagger:.08}},.55);',
          f'tl.fromTo("#cd",{{opacity:0,y:80,rotationX:22,transformPerspective:1400}},{{opacity:1,y:0,rotationX:0,duration:.7,ease:"back.out(1.5)"}},.72);',
          f'tl.fromTo("#av",{{scale:.4}},{{scale:1,duration:.55,ease:"back.out(2.4)"}},.85);',
          'letters("#nm",.9,.03,.45);' if False else 'tl.fromTo("#nm",{opacity:0,x:-24,filter:"blur(10px)"},{opacity:1,x:0,filter:"blur(0px)",duration:.5,ease:"expo.out"},.92);',
          'tl.fromTo("#tg",{opacity:0},{opacity:1,duration:.4},1.05);',
          'tl.fromTo("#csh",{x:0},{x:1100,duration:.9,ease:"power2.inOut"},1.0);',
          'tl.fromTo("#sb",{opacity:0,clipPath:"inset(0 100% 0 0 round 4px)"},{opacity:1,clipPath:"inset(0 0% 0 0 round 4px)",duration:.5,ease:"expo.out"},1.02);',
          'popIn("#bl",1.12);popIn("#lk",1.2);',
          cursor_js([(1.75, sx, sy), (2.55, lx, ly)]),
          sub_js("sb", 1.75), bell_js("bl", 1.9), like_js("lk", 2.55, lx, ly),
          exit_js()]
    finish(name, body, js)


# ------------------------------------------------------------------ B: HERO
def build_b():
    name = "v_outro_b"
    ay, ar = 640, 175
    ry, bh = 1110, 108
    ticks_ = "".join(f'<line x1="{200 + 188 * __import__("math").cos(i * 0.2618):.1f}" y1="{200 + 188 * __import__("math").sin(i * 0.2618):.1f}" '
                     f'x2="{200 + 198 * __import__("math").cos(i * 0.2618):.1f}" y2="{200 + 198 * __import__("math").sin(i * 0.2618):.1f}"/>' for i in range(24))
    body = [CSS2, gl("amb", CX, 760, 1500), gl("ag", CX, ay, 900),
            T("kk", W("WATCH THE FULL EPISODE ON YOUTUBE", "", "kw"), 64, 330, 824, 25, "mm y", "center", "letter-spacing:.24em;white-space:nowrap"),
            f'<div class="rule" id="kr" style="left:{CX - 50}px;top:376px;width:100px;transform-origin:center"></div>',
            f'<svg class="a" id="rs" viewBox="0 0 400 400" style="left:{CX - 200}px;top:{ay - 200}px;width:400px;height:400px">'
            f'<circle class="ln d" pathLength="1" cx="200" cy="200" r="182" style="stroke:{Y};stroke-width:3;stroke-dasharray:1 1"/>'
            f'<g id="tk" style="stroke:rgba(255,227,0,.55);stroke-width:2">{ticks_}</g></svg>',
            f'<div class="av" id="av" style="left:{CX - ar}px;top:{ay - ar}px;width:{ar * 2}px;height:{ar * 2}px;box-shadow:0 0 0 3px rgba(0,0,0,.6),0 20px 50px rgba(0,0,0,.7)"><img src="avatar.png"/></div>',
            yt("yt", CX + 92, ay + 78, 118),
            T("nm", W(NAME, "", "nw"), 64, 862, 824, 92, "yu w", "center", "white-space:nowrap"),
            T("hd", W(HANDLE, "", "hw"), 64, 968, 824, 26, "mm g", "center", "letter-spacing:.26em;white-space:nowrap"),
            likechip("lk", 96, ry, 250, bh, 36),
            subbtn("sb", 366, ry, 510, bh, 40),
            CURSOR]
    lx, ly = 96 + 170, ry + 66; sx, sy = 366 + 330, ry + 66
    js = [ambient(DUR, (1, 1.04)),
          words_in("#kk .kw", .05, .05, .45), 'grow("#kr",.3,.5);',
          'draw("#rs .d",.1,.9,"power3.inOut");',
          'tl.fromTo("#tk",{rotation:0,opacity:0,transformOrigin:"200px 200px"},{rotation:60,opacity:1,duration:3.9,ease:"none"},.1);',
          'tl.fromTo("#av",{opacity:0,scale:.5,filter:"blur(16px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:.8,ease:"expo.out"},.12);',
          'tl.fromTo("#ag",{opacity:0,scale:.6},{opacity:1,scale:1,duration:1},.12);',
          'tl.to("#av",{scale:1.03,duration:1.4,ease:"sine.inOut",yoyo:true,repeat:1},.95);',
          'tl.fromTo("#yt",{opacity:0,scale:0,rotation:-40},{opacity:1,scale:1,rotation:0,duration:.55,ease:"back.out(2.8)"},.62);',
          'tl.fromTo("#nm .nw",{opacity:0,y:50,filter:"blur(14px)"},{opacity:1,y:0,filter:"blur(0px)",duration:.55,ease:"expo.out",stagger:.09},.55);',
          words_in("#hd .hw", .85, .05, .45),
          'popIn("#lk",1.0);',
          'tl.fromTo("#sb",{opacity:0,clipPath:"inset(0 100% 0 0 round 4px)"},{opacity:1,clipPath:"inset(0 0% 0 0 round 4px)",duration:.5,ease:"expo.out"},1.08);',
          cursor_js([(1.70, lx, ly), (2.35, sx, sy)]),
          like_js("lk", 1.70, lx, ly), sub_js("sb", 2.35),
          'tl.fromTo("#ag",{scale:1},{scale:1.25,duration:.5,yoyo:true,repeat:1,ease:"sine.inOut"},2.35);',
          exit_js()]
    finish(name, body, js)


# ------------------------------------------------------------------ C: KINETIC
def build_c():
    name = "v_outro_c"
    py, ph = 1020, 140; pl, pw = 76, 800
    body = [CSS2, gl("amb", CX, 700, 1400),
            T("g1", "WATCH", 64, 340, 824, 150, "ar w", "center", "white-space:nowrap"),
            T("g2", "THE FULL", 64, 482, 824, 104, "ar w", "center", "white-space:nowrap"),
            T("g3", '<span class="tx">EPISODE</span>', 64, 580, 824, 138, "ar", "center", "white-space:nowrap"),
            f'<div class="a" id="ys" style="left:{CX - 380}px;top:800px;width:760px;height:110px;display:flex;align-items:center;justify-content:center;gap:22px">'
            f'{yt("yt", 0, 0, 104, "position:relative;left:auto;top:auto")}'
            f'<div class="yu w" style="font-size:66px;white-space:nowrap">ON YOUTUBE</div></div>',
            f'<div class="a wb" id="pl" style="left:{pl}px;top:{py}px;width:{pw}px;height:{ph}px;border-radius:{ph // 2}px;'
            f'box-shadow:0 26px 60px rgba(0,0,0,.65)">'
            f'<div class="av" id="av" style="left:18px;top:18px;width:{ph - 36}px;height:{ph - 36}px;box-shadow:0 0 0 3px {K}"><img src="avatar.png"/></div>'
            f'<div class="yu k" id="nm" style="position:absolute;left:{ph + 6}px;top:34px;font-size:44px;white-space:nowrap">{NAME}</div>'
            f'<div class="mm" id="tg" style="position:absolute;left:{ph + 8}px;top:90px;font-size:17px;color:#555;white-space:nowrap">{HANDLE}</div>'
            f'</div>',
            subbtn("sb", pl + pw - 30 - 250, py + 30, 250, 80, 28),
            likechip("lk", CX - 150, 1210, 300, 100, 36),
            CURSOR]
    sx, sy = pl + pw - 30 - 120, py + 78; lx, ly = CX + 30, 1270
    js = [ambient(DUR, (1, 1.035)),
          'tl.fromTo("#g1",{opacity:0,scale:1.5,filter:"blur(20px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:.42,ease:"expo.out"},.05);',
          'tl.fromTo("#g2",{opacity:0,scale:1.5,filter:"blur(20px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:.42,ease:"expo.out"},.22);',
          'tl.fromTo("#g3",{opacity:0,scale:1.6,filter:"blur(22px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:.5,ease:"expo.out"},.4);',
          'tl.fromTo("#g3 .tx",{textShadow:"0 0 0 rgba(255,227,0,0)"},{textShadow:"0 0 50px rgba(255,227,0,.45)",duration:.5},.6);',
          'tl.fromTo(["#g1","#g2","#g3"],{y:0},{y:-12,duration:3,ease:"sine.inOut"},.9);',
          'tl.fromTo("#ys",{opacity:0,clipPath:"inset(0 100% 0 0)"},{opacity:1,clipPath:"inset(0 0% 0 0)",duration:.55,ease:"expo.out"},.78);',
          'tl.fromTo("#yt",{scale:.3,rotation:-20},{scale:1,rotation:0,duration:.55,ease:"back.out(2.6)"},.8);',
          'tl.fromTo("#pl",{opacity:0,y:120,scale:.9},{opacity:1,y:0,scale:1,duration:.7,ease:"back.out(1.4)"},1.05);',
          'tl.fromTo("#av",{scale:.4,rotation:-90},{scale:1,rotation:0,duration:.6,ease:"back.out(2)"},1.18);',
          'tl.fromTo("#nm",{opacity:0,x:-20},{opacity:1,x:0,duration:.45,ease:"expo.out"},1.25);tl.fromTo("#tg",{opacity:0},{opacity:1,duration:.4},1.35);',
          'tl.fromTo("#sb",{opacity:0,scale:.7},{opacity:1,scale:1,duration:.45,ease:"back.out(2.2)"},1.32);',
          'popIn("#lk",1.5);',
          cursor_js([(2.10, sx, sy), (2.60, lx, ly)]),
          sub_js("sb", 2.10), like_js("lk", 2.60, lx, ly),
          exit_js()]
    finish(name, body, js)


def finish(name, body, js):
    copy_asset(name, AVATAR, "avatar.png")
    write(name, "".join(body), "\n".join(js), DUR)
    render(name); print(stills(name))


if __name__ == "__main__":
    want = sys.argv[1:] or ["a", "b", "c"]
    for k in want: {"a": build_a, "b": build_b, "c": build_c}[k]()
