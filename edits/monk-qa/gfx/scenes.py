"""scenes.py nN [k] : the Short's animated explainer scenes (Dan 2026-11-23: "not just text but good explainer graphics ... let the graphics
tell a story"). Black / yellow / white print style from the book-doc kit, drawn line icons that animate, diagrams that move on his exact
words. Rendered with ALPHA (gfx/out/<name>.mov) and laid over a darkened, blurred live shot of Dan by build.py (shot kind "gfxo").

plan.GFXS = [dict(kind="chatter"|"suffer"|"simple"|"ident"|"days"|"program"|"critic"|"life", t0=..., t1=..., name="n3_simple", ...), ...]
Every on-screen word is a word he says, landing on its own spoken time (nN/words_out.json). Layout is in the portrait safe box
(x 64-888, centre 476); the kit scales it onto the centred 192-888 column."""
import sys, os, json, re, importlib.util
sys.path.insert(0, "/Users/aktorking/Downloads/danmejia-engine/edits/book-doc/gfx")
import kit; kit.HERE = os.path.dirname(os.path.abspath(__file__))
from gx8 import *
from html import escape
N = sys.argv[1]; ONLY = sys.argv[2] if len(sys.argv) > 2 else None; ROOT = os.path.dirname(kit.HERE)
spec = importlib.util.spec_from_file_location("plan", os.path.join(ROOT, N, "plan.py")); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
WO = json.load(open(os.path.join(ROOT, N, "words_out.json")))
nn = lambda x: re.sub(r"[^a-z0-9']", "", x.lower().replace("’", "'"))
CX = 476
kit.ICONS.update({
    "head": '<path class="ln d" pathLength="1" d="M13.6 22.4v-3.6c-2.2 0-3.6-.7-4-2.2l-1.3-.3.6-1.7-1-.8 1-1.1-.6-1.6C8 6.6 10.8 2.6 15 2.4c3.9-.2 6.6 2.6 6.6 6.4 0 2.8-1.3 4.6-2.9 5.8v7.8"/>',
    "cloud": '<path class="ln d" pathLength="1" d="M7 18.5h10.2a4.1 4.1 0 0 0 .5-8.15A6 6 0 0 0 6.1 9.9 4.3 4.3 0 0 0 7 18.5z"/>',
    "bowl": '<path class="ln d" pathLength="1" d="M3 11.5h18a9 8.5 0 0 1-18 0zM8.5 21h7"/><path class="ln d" pathLength="1" d="M10 8.5c0-1.6.8-2.6 1.6-3.6M13.5 8.5c0-1.6.8-2.6 1.6-3.6"/>',
    "robe": '<path class="ln d" pathLength="1" d="M8.6 3 3 6.2l2.2 5 2.8-1.2V21h8V10l2.8 1.2 2.2-5L15.4 3c-.6 1.8-1.9 2.9-3.4 2.9S9.2 4.8 8.6 3z"/>',
    "moon": '<path class="ln d" pathLength="1" d="M20 14.6A8.5 8.5 0 1 1 9.4 4a7 7 0 0 0 10.6 10.6z"/>',
    "hourglass": '<path class="ln d" pathLength="1" d="M6 3h12M6 21h12M7 3c0 5.2 10 6 10 9s-10 3.8-10 9M17 3c0 5.2-10 6-10 9s10 3.8 10 9"/>',
    "flame": '<path class="ln d" pathLength="1" d="M12 22c-4 0-7-2.8-7-6.6 0-4 3.4-6 3.8-10.4C11.6 7 13 9.2 13 11.6c1-1 1.4-2.4 1.4-3.8C17.2 10 19 12.6 19 15.4 19 19.2 16 22 12 22z"/>',
    "people": '<circle class="ln d" pathLength="1" cx="12" cy="8" r="3.6"/><path class="ln d" pathLength="1" d="M5 20.5c1.2-3.6 3.8-5.4 7-5.4s5.8 1.8 7 5.4"/>',
})


def blurIn(s, t, d=.5, y=22): return f'blurIn("{s}",{max(t, 0):.3f},{d},{y});'
def popIn(s, t, d=.55): return f'popIn("{s}",{max(t, 0):.3f},{d});'
def zoomIn(s, t, d=.7): return f'zoomIn("{s}",{max(t, 0):.3f},{d});'


def at(phrase, T0, after=-1e9, end=False):
    toks = [nn(x) for x in phrase.split() if nn(x)]
    for i in range(len(WO) - len(toks) + 1):
        if WO[i]["s"] - T0 < after - .05: continue
        if all(nn(WO[i + j]["w"]) == toks[j] for j in range(len(toks))):
            return round((WO[i + len(toks) - 1]["e"] if end else WO[i]["s"]) - T0, 3)
    raise SystemExit(f"{N}: phrase not found after {after:.2f}: {phrase!r}")


def backing(dur):
    """a soft dark pool behind the graphic so it reads over the blurred shot (alpha render)"""
    return ('<div class="a" id="pool" style="left:-200px;top:180px;width:1352px;height:1500px;'
            'background:radial-gradient(ellipse at 50% 46%,rgba(0,0,0,.62),rgba(0,0,0,.35) 55%,rgba(0,0,0,0) 78%)"></div>'), \
           f'fadeIn("#pool",0,.35);'


def shake(sel, t, d, amp=4):
    return f'tl.to("{sel}",{{x:"+={amp}",duration:.05,repeat:{int(d / .05)},yoyo:true,ease:"none"}},{t:.3f});'


def ICO(kind, idn, x, y, s, col=None, sw=1.5, extra=""):
    return ico(kind, idn, x, y, s, col or "#FFFFFF", sw, extra)


# ---------------------------------------------------------------- scenes
def chatter(G, Tz):
    """N1: the head fills with scribbled chatter and the words it shouts; NOT REALITY wipes it clean"""
    a = lambda p, **k: at(p, Tz, **k)
    t1, t2, t3, tn = a("mental chatter"), a("noise"), a("illusions of the mind"), a("not reality")
    sq = "M300 760 C 380 640, 520 900, 600 720 S 380 560, 470 860 S 640 640, 360 700 S 560 920, 420 640 S 620 820, 330 860 S 520 600, 590 880"
    body = [ICO("head", "hd", CX - 300, 560, 600, "#FFFFFF", .9),
            f'<svg class="a" id="sq" viewBox="0 0 1080 1920" style="left:0;top:0;width:1080px;height:1920px;stroke:#FFE300;stroke-width:6;opacity:.9">'
            f'<path class="ln d" pathLength="1" style="stroke-dasharray:1 1" d="{sq}"/></svg>',
            gl("g1", CX, 900, 900),
            T("w1", "MENTAL CHATTER,", 64, 400, 824, 84, "yu w sh", "center"),
            T("w2", "NOISE,", 64, 1150, 824, fbh("NOISE,", 130, 700), "bh y sh", "center", "white-space:nowrap"),
            T("w3", "ILLUSIONS OF THE MIND.", 64, 1310, 824, fit_("ILLUSIONS OF THE MIND.", 62, 780), "yu w sh", "center", "white-space:nowrap"),
            T("nr", "NOT REALITY.", 64, 1420, 824, far("NOT REALITY.", 120, 780), "ar tx", "center", "white-space:nowrap")]
    js = [ico_in("hd", max(t1 - .5, 0), 1.0), 'tl.set("#g1",{opacity:0},0);',
          blurIn("#w1", t1 - .06, .45), f'draw("#sq .d",{t1:.3f},{tn - t1:.3f},"none");', shake("#w1", t1 + .4, tn - t1 - .4, 3),
          popIn("#w2", t2 - .06, .5), shake("#w2", t2 + .4, max(tn - t2 - .4, .1), 4),
          blurIn("#w3", t3 - .06, .5), shake("#hd", t2, tn - t2, 2),
          f'tl.to(["#sq","#w1","#w2","#w3"],{{opacity:0,filter:"blur(16px)",scale:.9,duration:.4,ease:"power2.in"}},{tn - .05:.3f});',
          f'tl.to("#hd",{{stroke:"#FFE300",duration:.3}},{tn:.3f});', f'fadeIn("#g1",{tn:.3f},.4);', zoomIn("#nr", tn - .05, .55), f'press("#nr",{tn + .5:.3f});']
    return body, js


def suffer(G, Tz):
    """N2: LIFE IS SUFFERING over a pulsing core; DESIRE and GREED each fire an arrow into it on 'is making you suffer'"""
    a = lambda p, **k: at(p, Tz, **k)
    tl_, td = a("life is suffering"), a("desire")
    tm1 = a("is making you suffer", after=td); tg = a("greed", after=tm1); tm2 = a("is making you suffer", after=tg)
    cy = 880
    body = [gl("g1", CX, cy, 760),
            T("hd", "LIFE IS SUFFERING.", 64, 380, 824, 92, "yu w sh", "center", "white-space:nowrap"),
            f'<svg class="a" id="ring" viewBox="0 0 400 400" style="left:{CX - 170}px;top:{cy - 170}px;width:340px;height:340px;stroke:#FFE300;stroke-width:3">'
            f'<circle class="ln d" pathLength="1" style="stroke-dasharray:1 1" cx="200" cy="200" r="190"/></svg>',
            T("core", "SUFFER", CX - 170, cy - 32, 340, far("SUFFER", 74, 280), "ar tx", "center", "white-space:nowrap"),
            ICO("heart", "i1", 120, 1110, 110, "#FFE300", 1.4), T("dz", "DESIRE", 30, 1240, 300, 92, "bh y sh", "center"),
            ICO("dollar", "i2", 722, 1110, 110, "#FFE300", 1.4), T("gr", "GREED", 622, 1240, 310, 92, "bh y sh", "center"),
            f'<svg class="a" id="ar1" viewBox="0 0 1080 1920" style="left:0;top:0;width:1080px;height:1920px;stroke:#FFFFFF;stroke-width:5">'
            f'<path class="ln d" pathLength="1" style="stroke-dasharray:1 1" d="M200 1100 C 220 980, 280 950, {CX - 150} {cy + 80} M{CX - 150} {cy + 80} l -46 4 M{CX - 150} {cy + 80} l -18 -42"/></svg>',
            f'<svg class="a" id="ar2" viewBox="0 0 1080 1920" style="left:0;top:0;width:1080px;height:1920px;stroke:#FFFFFF;stroke-width:5">'
            f'<path class="ln d" pathLength="1" style="stroke-dasharray:1 1" d="M776 1100 C 756 980, 690 950, {CX + 150} {cy + 80} M{CX + 150} {cy + 80} l 46 4 M{CX + 150} {cy + 80} l 18 -42"/></svg>',
            T("ms", "IS MAKING YOU SUFFER.", 64, 1400, 824, 40, "mm g", "center")]
    js = ['tl.set("#g1",{opacity:0},0);', blurIn("#hd", tl_ - .06, .5), f'draw("#ring .d",{tl_ + .1:.3f},.9);', zoomIn("#core", tl_ + .35, .6), f'fadeIn("#g1",{tl_ + .4:.3f},.5);',
          ico_in("i1", td - .1, .6), popIn("#dz", td - .06, .5), f'draw("#ar1 .d",{tm1:.3f},.7,"expo.out");', f'press("#core",{tm1 + .6:.3f});flash("#g1",{tm1 + .6:.3f});',
          blurIn("#ms", tm1 - .02, .5),
          ico_in("i2", tg - .1, .6), popIn("#gr", tg - .06, .5), f'draw("#ar2 .d",{tm2:.3f},.7,"expo.out");', f'press("#core",{tm2 + .6:.3f});flash("#g1",{tm2 + .6:.3f});',
          f'tl.to("#ring",{{scale:1.08,duration:.5,yoyo:true,repeat:5,ease:"sine.inOut",transformOrigin:"50% 50%"}},{tm1 + .7:.3f});']
    return body, js


def simple(G, Tz):
    """N3: SIMPLE LIFE; food and clothing draw on as tiles with checks; then the 15 people pop in one by one"""
    a = lambda p, **k: at(p, Tz, **k)
    ts, te, tf, tc, tp = a("simple life"), a("everything is provided"), a("my food"), a("clothing"), a("15 amazing people")
    tile = lambda idn, x, icon, lab: (f'<div class="pn top" id="{idn}" style="left:{x}px;top:620px;width:360px;height:360px">{ticks()}</div>'
                                      + ICO(icon, idn + "i", x + 95, 655, 170, "#FFFFFF", 1.3) + T(idn + "t", lab, x, 860, 360, 54, "yu w", "center")
                                      + ICO("check", idn + "k", x + 282, 636, 60, "#FFE300", 2.4))
    ppl = "".join(ICO("people", f"p{i}", 150 + (i % 5) * 136, 1060 + (i // 5) * 120, 100, "#FFE300", 1.6) for i in range(15))
    body = [gl("g1", CX, 820, 900), T("hd", "SIMPLE LIFE,", 64, 330, 824, 120, "yu w sh", "center", "white-space:nowrap"),
            T("sb", "EVERYTHING IS PROVIDED,", 64, 480, 824, 36, "mm y", "center"),
            tile("t1", 86, "bowl", "MY FOOD,"), tile("t2", 506, "robe", "MY CLOTHING."), ppl,
            T("pp", "15 AMAZING PEOPLE", 64, 1440, 824, far("15 AMAZING PEOPLE", 74), "ar tx", "center", "white-space:nowrap")]
    js = ['tl.set("#g1",{opacity:0},0);', blurIn("#hd", 0.0, .5), f'fadeIn("#g1",.1,.6);', blurIn("#sb", te - .06, .5),
          panel_in("t1", tf - .15), ico_in("t1i", tf - .05, .8), blurIn("#t1t", tf - .04, .45), ico_in("t1k", tf + .35, .45),
          panel_in("t2", tc - .25), ico_in("t2i", tc - .15, .8), blurIn("#t2t", tc - .12, .45), ico_in("t2k", tc + .3, .45),
          f'tl.to(["#t1","#t1i","#t1t","#t1k","#t2","#t2i","#t2t","#t2k"],{{y:-60,scale:.86,opacity:.55,duration:.6,ease:"expo.inOut"}},{tp - .45:.3f});',
          f'tl.fromTo("[id^=p]:not(#pool):not(#pp)",{{opacity:0,scale:.3,y:24}},{{opacity:1,scale:1,y:0,duration:.4,ease:"back.out(2.4)",stagger:.055}},{tp - .1:.3f});',
          f'draw("[id^=p]:not(#pool):not(#pp) .d",{tp - .1:.3f},.6);', zoomIn("#pp", tp + .25, .55), f'flash("#g1",{tp + .3:.3f});']
    return body, js


def ident(G, Tz):
    """N4: OVERTHINKING PROBLEM is struck, IDENTIFICATION PROBLEM lands; a thought cloud turns into a stamped FACT"""
    a = lambda p, **k: at(p, Tz, **k)
    to, ti, tt, tf = a("overthinking problem"), a("identification problem"), a("taking their thoughts"), a("as facts")
    body = [gl("g1", CX, 900, 900),
            T("ov", "OVERTHINKING<br>PROBLEM", 64, 300, 824, 92, "yu w sh", "center"), strk("s1", CX - 330, 380, 660),
            T("id", "IDENTIFICATION<br>PROBLEM.", 64, 560, 824, far("IDENTIFICATION", 92, 780), "ar tx", "center"),
            ICO("cloud", "cl", 80, 840, 330, "#FFFFFF", 1.1), T("th", "THOUGHTS", 60, 1150, 370, 52, "yu w", "center"),
            ICO("arrow", "ar", 410, 930, 140, "#FFE300", 1.8),
            f'<div class="a yb" id="fc" style="left:560px;top:900px;width:310px;height:210px;border-radius:14px;display:flex;align-items:center;justify-content:center;'
            f'box-shadow:0 0 40px rgba(255,227,0,.45)"><span class="ar k" style="font-size:{far("FACTS", 80, 260)}px">FACTS</span></div>',
            T("tk", "THEY'RE TAKING THEIR THOUGHTS AS FACTS.", 64, 1300, 824, 40, "mm w", "center")]
    js = ['tl.set("#g1",{opacity:0},0);', blurIn("#ov", to - .06, .5), strike_js("s1", ti - .02), f'dim("#ov",{ti + .05:.3f},.3,.45);',
          zoomIn("#id", ti - .06, .6), f'fadeIn("#g1",{ti:.3f},.5);',
          ico_in("cl", tt - .15, .9), blurIn("#th", tt - .05, .5), f'draw("#ar .d",{tf - .35:.3f},.5,"expo.out");tl.fromTo("#ar",{{opacity:0}},{{opacity:1,duration:.2}},{tf - .35:.3f});',
          f'tl.fromTo("#fc",{{opacity:0,scale:1.8,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.28,ease:"power4.in"}},{tf - .1:.3f});',
          f'press("#fc",{tf + .18:.3f});flash("#g1",{tf + .18:.3f});', shake("#fc", tf + .18, .25, 5), blurIn("#tk", tt - .1, .5),
          f'tl.to("#cl",{{opacity:.35,duration:.4}},{tf + .2:.3f});']
    return body, js


def days(G, Tz):
    """N5: a 45-day counter fills a calendar of 45 cells; change, meditation, dhamma and wisdom land with their icons"""
    a = lambda p, **k: at(p, Tz, **k)
    t45 = a("45 days of change"); tc = a("change", after=t45); tm = a("meditation", after=tc); td = a("dhamma", after=tm); tw = a("wisdom", after=td)
    cells = "".join(f'<div class="a" id="dc{i}" style="left:{124 + (i % 9) * 80}px;top:{560 + (i // 9) * 66}px;width:64px;height:50px;border-radius:8px;'
                    f'border:2px solid rgba(255,227,0,.55);background:rgba(255,227,0,0)"></div>' for i in range(45))
    rows = [("CHANGE", "spark", tc), ("MEDITATION", "lotus", tm), ("DHAMMA", "book", td), ("WISDOM", "eye", tw)]
    rh = "".join(ICO(ic, f"ri{k}", 170, 930 + k * 104, 78, "#FFE300", 1.5) + T(f"rt{k}", "OF " + w, 270, 948 + k * 104, 560, 64, "yu w sh", "left")
                 for k, (w, ic, _) in enumerate(rows))
    body = [gl("g1", CX, 700, 900), f'<div class="a me y" id="num" style="left:64px;top:300px;width:540px;font-size:220px;text-align:right;line-height:1">0</div>',
            T("dl", "DAYS", 620, 400, 300, 96, "yu w sh", "left"), cells, rh]
    js = ['tl.set("#g1",{opacity:0},0);', blurIn("#num", t45 - .3, .4), blurIn("#dl", t45 - .1, .4), f'count("#num",0,45,{t45 - .1:.3f},.9,"","",0,false);',
          f'fadeIn("#g1",{t45:.3f},.5);',
          f'tl.fromTo("[id^=dc]",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.25,ease:"back.out(2)",stagger:.012}},{t45 - .25:.3f});',
          f'tl.to("[id^=dc]",{{background:"rgba(255,227,0,.95)",borderColor:"rgba(255,227,0,1)",duration:.12,stagger:.019}},{t45 - .1:.3f});']
    for k, (_, _, t) in enumerate(rows):
        js += [ico_in(f"ri{k}", t - .12, .7), blurIn(f"#rt{k}", t - .06, .45)]
    return body, js


def program(G, Tz):
    """N6: EVIL THOUGHT CAME - a dark thought drifts into the head; THIS IS NOT ME pushes it out and the head lights up;
    then the mental program types its lines in a terminal panel"""
    a = lambda p, **k: at(p, Tz, **k)
    te, tn = a("evil thought came"), a("this is not me")
    tt = a("these thoughts are not me"); tp = a("mental program"); tr = a("running your life")
    lines = [("> THESE THOUGHTS ARE NOT ME", tt), ("> A MENTAL PROGRAM", tp - .1), ("> RUNNING YOUR LIFE", tr)]
    term = "".join(f'<div class="a mm" id="l{k}" style="left:104px;top:{1190 + k * 70}px;width:760px;font-size:38px;color:{"#FFE300" if k == 1 else "#EDEDED"};'
                   f'white-space:nowrap;overflow:hidden;letter-spacing:.1em">{escape(s)}</div>' for k, (s, _) in enumerate(lines))
    body = [gl("g1", CX, 640, 760),
            T("evt", "EVIL THOUGHT CAME.", 64, 250, 824, fit_("EVIL THOUGHT CAME.", 80), "yu w sh", "center", "white-space:nowrap"),
            strk("s1", CX - 330, 290, 660), ICO("head", "hd", CX - 210, 380, 420, "#FFFFFF", .9),
            ICO("cloud", "ev", 700, 430, 200, "#9A9A94", 1.5),
            T("nm", "THIS IS NOT ME.", 64, 860, 824, fbh("THIS IS NOT ME.", 110), "bh y sh", "center", "white-space:nowrap"),
            f'<div class="pn top" id="tm" style="left:74px;top:1150px;width:812px;height:290px">{ticks()}</div>', term]
    js = ['tl.set("#g1",{opacity:0},0);', ico_in("hd", max(te - .7, 0), 1.0), blurIn("#evt", te - .06, .45),
          f'tl.fromTo("#ev",{{x:200,opacity:0}},{{x:-300,opacity:1,duration:1.2,ease:"power2.out"}},{te - .05:.3f});', f'draw("#ev .d",{te - .05:.3f},.8);',
          shake("#ev", te + 1.15, max(tn - te - 1.15, .1), 3), strike_js("s1", tn - .02), f'dim("#evt",{tn + .05:.3f},.3,.45);',
          f'tl.to("#ev",{{x:260,opacity:0,filter:"blur(10px)",duration:.55,ease:"power3.in"}},{tn + .15:.3f});',
          f'tl.to("#hd",{{stroke:"#FFE300",duration:.3}},{tn + .3:.3f});', f'fadeIn("#g1",{tn + .3:.3f},.4);', popIn("#nm", tn - .06, .55),
          panel_in("tm", tt - .4)]
    for k, (_, t) in enumerate(lines):
        js.append(f'tl.fromTo("#l{k}",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:.9,ease:"steps(22)"}},{t - .05:.3f});')
    return body, js


def critic(G, Tz):
    """N7: the inner critic as an enemy every day - its three lines pop as speech bubbles around a small head"""
    a = lambda p, **k: at(p, Tz, **k)
    te, t1, t2, t3, ti = a("enemy every day"), a("why are you doing this"), a("you shouldn't do that"), a("you should do this"), a("it's impossible")
    bub = lambda idn, x, y, w, txt: (f'<div class="a" id="{idn}" style="left:{x}px;top:{y}px;width:{w}px;padding:26px 30px;border-radius:26px;background:#F4F1EA;'
                                     f'box-shadow:0 18px 44px rgba(0,0,0,.55)"><div class="yu k" style="font-size:60px;line-height:1">{txt}</div></div>')
    body = [gl("g1", CX, 860, 800), T("hd", "AN ENEMY EVERY DAY", 64, 330, 824, far("AN ENEMY EVERY DAY", 76), "ar tx", "center", "white-space:nowrap"),
            ICO("head", "h", CX - 190, 700, 380, "#FFFFFF", 1.0),
            bub("b1", 70, 470, 600, "WHY ARE YOU<br>DOING THIS?"), bub("b2", 400, 1080, 500, "YOU SHOULDN'T<br>DO THAT."),
            bub("b3", 60, 1290, 500, "YOU SHOULD<br>DO THIS."),
            T("im", "IT'S IMPOSSIBLE", 64, 1500, 824, 96, "yu y sh", "center", "white-space:nowrap")]
    js = ['tl.set("#g1",{opacity:0},0);', zoomIn("#hd", te - .06, .55), ico_in("h", te, .9), f'fadeIn("#g1",{te:.3f},.5);']
    for b, t in (("b1", t1), ("b2", t2), ("b3", t3)):
        js += [f'tl.fromTo("#{b}",{{opacity:0,scale:.4,transformOrigin:"50% 100%"}},{{opacity:1,scale:1,duration:.4,ease:"back.out(2.6)"}},{t - .08:.3f});', shake(f"#{b}", t + .35, .3, 4)]
    js += [shake("#h", t1, ti - t1, 2), f'tl.to(["#b1","#b2","#b3"],{{opacity:.3,filter:"blur(3px)",duration:.4}},{ti - .05:.3f});', zoomIn("#im", ti - .06, .55)]
    return body, js


def life(G, Tz):
    """N7: one life on a bar - 25 years asleep (moon), the end at 75-80 (flag), a marker at 35, the rest is a couple of years (hourglass)"""
    a = lambda p, **k: at(p, Tz, **k)
    t_sl, t_die, t_35, t_cp = a(G["at_sleep"]), a(G["at_die"]), a(G["at_35"]), a(G["at_couple"])
    X0, X1, Y = 112, 840, 1000; sc = lambda yr: X0 + (X1 - X0) * yr / 80
    ticks_ = "".join(f'<div class="a" id="tk{i}" style="left:{sc(i * 10) - 1}px;top:{Y + 34}px;width:2px;height:14px;background:rgba(255,255,255,.4)"></div>' for i in range(9))
    body = [amb_html(CX, 860, 1200), gl("g1", CX, Y, 900),
            T("hd", "WE SLEEP FOR 25 YEARS", 64, 560, 824, fit_("WE SLEEP FOR 25 YEARS", 92), "yu w sh", "center", "white-space:nowrap"),
            ICO("moon", "mn", sc(12.5) - 55, Y - 150, 110, "#B9B9B4", 1.6),
            f'<div class="a" id="bar" style="left:{X0}px;top:{Y}px;width:{X1 - X0}px;height:28px;border-radius:14px;background:rgba(255,255,255,.14);overflow:hidden">'
            f'<div id="sl" style="position:absolute;left:0;top:0;height:28px;width:{sc(25) - X0}px;background:#6E6E69;transform-origin:left center"></div>'
            f'<div id="lv" style="position:absolute;left:{sc(25) - X0}px;top:0;height:28px;width:{sc(35) - sc(25)}px;background:#FFFFFF;transform-origin:left center"></div>'
            f'<div id="rm" style="position:absolute;left:{sc(35) - X0}px;top:0;height:28px;width:{sc(77) - sc(35)}px;background:#FFE300;transform-origin:left center"></div></div>',
            ticks_, T("l25", "25 YEARS", sc(0), Y + 60, 360, 46, "mm g", "left"),
            ICO("flag", "fl", sc(77) - 20, Y - 110, 90, "#FFFFFF", 1.6), T("l80", "75 OR 80", sc(77) - 220, Y - 210, 330, 66, "me w", "center"),
            f'<div class="a" id="mk" style="left:{sc(35) - 3}px;top:{Y - 70}px;width:6px;height:170px;background:#FFE300;box-shadow:0 0 18px rgba(255,227,0,.7)"></div>',
            T("l35", "I'M 35", sc(35) - 160, Y + 110, 320, far("I'M 35", 86), "ar tx", "center", "white-space:nowrap"),
            ICO("hourglass", "hg", CX - 60, 1270, 120, "#FFE300", 1.6),
            T("lc", "A COUPLE YEARS<br>TO LIVE", 64, 1410, 824, 84, "yu y sh", "center")]
    js = [ambient(G["t1"] - G["t0"]), 'tl.set("#g1",{opacity:0},0);', blurIn("#hd", max(t_sl - .5, 0), .5), blurIn("#bar", max(t_sl - .3, 0), .45, 10),
          f'tl.fromTo("[id^=tk]",{{opacity:0}},{{opacity:1,duration:.3,stagger:.03}},{max(t_sl - .2, 0):.3f});',
          f'tl.fromTo("#sl",{{scaleX:0}},{{scaleX:1,duration:1.0,ease:"expo.out"}},{t_sl:.3f});', ico_in("mn", t_sl + .1, .8), blurIn("#l25", t_sl + .2, .45, 12),
          f'tl.to("#mn",{{y:-10,duration:1.2,yoyo:true,repeat:3,ease:"sine.inOut"}},{t_sl + .9:.3f});',
          f'tl.fromTo(["#lv","#rm"],{{scaleX:0}},{{scaleX:1,duration:1.0,ease:"expo.out",stagger:.12}},{t_die - .1:.3f});', ico_in("fl", t_die - .05, .7), popIn("#l80", t_die, .5),
          f'tl.fromTo("#mk",{{scaleY:0,transformOrigin:"50% 0%"}},{{scaleY:1,duration:.4,ease:"expo.out"}},{t_35 - .05:.3f});', zoomIn("#l35", t_35 - .05, .5), f'fadeIn("#g1",{t_35:.3f},.5);',
          f'tl.to(["#sl","#lv"],{{opacity:.3,duration:.4}},{t_cp:.3f});', ico_in("hg", t_cp - .1, .8),
          f'tl.to("#hg",{{rotation:180,duration:.8,ease:"expo.inOut",transformOrigin:"50% 50%"}},{t_cp + .9:.3f});', zoomIn("#lc", t_cp - .05, .55), f'press("#rm",{t_cp + .2:.3f});']
    return body, js


def far(text, size, maxw=790):
    """largest Archivo Expanded Black size <= size whose line fits maxw (kit letter-spacing -.02em)"""
    from PIL import ImageFont
    while size > 24:
        f = ImageFont.truetype("/Users/aktorking/Downloads/danmejia-engine/library/fonts/Archivo.ttf", size); f.set_variation_by_axes([900, 125])
        if f.getlength(text) - .02 * size * len(text) <= maxw: break
        size -= 2
    return size


def fbh(text, size, maxw=760):
    from PIL import ImageFont
    while size > 30 and ImageFont.truetype("/Users/aktorking/Downloads/danmejia-engine/library/fonts/BodoniHBoldItalic.ttf", size).getlength(text) * .98 > maxw: size -= 2
    return size


def fit_(text, size, maxw=780):
    from PIL import ImageFont
    f = ImageFont.truetype("/Users/aktorking/Downloads/danmejia-engine/library/fonts/YUHelveticaBold.ttf", size)
    while size > 30 and f.getlength(text) * .97 > maxw: size -= 2; f = ImageFont.truetype("/Users/aktorking/Downloads/danmejia-engine/library/fonts/YUHelveticaBold.ttf", size)
    return size


def kinetic(G, Tz):
    """dynamic words over the live shot (Dan stays sharp): each word of his line lands on its own spoken time in the top band -
    words before the key word in white YU-Helvetica, the key word big in yellow BodoniH, words after it in white below; press on the key."""
    words = G["words"].split(); key = G["key"].lower()
    t0 = at(" ".join(words), Tz); i0 = next(i for i in range(len(WO)) if abs(WO[i]["s"] - Tz - t0) < 1e-3)
    ts = [WO[i0 + k]["s"] - Tz for k in range(len(words))]
    ki = [w.lower().strip("?,.") for w in words].index(key)
    pre, post = words[:ki], words[ki + 1:]
    up = lambda ws: " ".join(w.upper() for w in ws)
    body = [gl("g1", CX, 430, 700)]
    js = ['tl.set("#g1",{opacity:0},0);']
    y = 300
    if pre:
        body.append(T("k1", " ".join(f'<span class="kw1" style="display:inline-block">{escape(w.upper())}</span>' for w in pre), 64, y, 824,
                      fit_(up(pre), 70, 800), "yu w sh", "center", "white-space:nowrap")); js.append(words_on("#k1 .kw1", ts[:ki], .05, .45, 26, 12)); y += 80
    kt = words[ki].upper()
    body.append(T("k2", escape(kt), 64, y, 824, fbh(kt, 170, 790), "bh y sh", "center", "white-space:nowrap")); y += 175
    js += [zoomIn("#k2", ts[ki] - .06, .5), f'fadeIn("#g1",{ts[ki]:.3f},.4);', f'press("#k2",{ts[ki] + .45:.3f});']
    if post:
        body.append(T("k3", " ".join(f'<span class="kw3" style="display:inline-block">{escape(w.upper())}</span>' for w in post), 64, y, 824,
                      fit_(up(post), 70, 800), "yu w sh", "center", "white-space:nowrap")); js.append(words_on("#k3 .kw3", ts[ki + 1:], .05, .45, 26, 12))
    return body, js


def backing_top(dur):
    return ('<div class="a" id="pool" style="left:-600px;top:-420px;width:2300px;height:1450px;'
            'background:linear-gradient(180deg,rgba(0,0,0,.55),rgba(0,0,0,.25) 55%,rgba(0,0,0,0))"></div>'), 'fadeIn("#pool",0,.35);'


KINDS = dict(chatter=chatter, suffer=suffer, simple=simple, ident=ident, days=days, program=program, critic=critic, life=life, kinetic=kinetic)
for G in P.GFXS:
    if ONLY and G["name"] != ONLY: continue
    T0 = G["t0"]; dur = round(G["t1"] - T0, 3)
    b0, j0 = backing_top(dur) if G["kind"] == "kinetic" else backing(dur); body, js = KINDS[G["kind"]](G, T0)
    js.append(f'out("#cam",{dur - .32:.3f},.3);')
    body = [f'<div class="a" style="left:0;top:0;width:1080px;height:1920px;transform:translateY({G.get("dy", 0 if G["kind"] == "kinetic" else 170)}px)">'] + body + ['</div>']   # centre the scene in the frame
    write(G["name"], b0 + "".join(body), j0 + "".join(js), dur, alpha=True)
    render(G["name"]); print(stills(G["name"]))
