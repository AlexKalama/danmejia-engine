"""N1 graphic: "mental chatter, like noise, like illusions of the mind. This is not reality. This is not reality. It's just illusions in your mind."
Black/yellow print style (book-doc kit), portrait, safe-centred. Times = seconds from the graphic start (out 41.60 in N1)."""
import sys, os, json, random
sys.path.insert(0, "/Users/aktorking/Downloads/danmejia-engine/edits/book-doc/gfx")
import kit; kit.HERE = os.path.dirname(os.path.abspath(__file__))
from gx8 import *
T0, DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 36.80, float(sys.argv[2]) if len(sys.argv) > 2 else 5.80
W_ = json.load(open(os.path.join(kit.HERE, "..", "n1", "words_out.json")))
def at(word, after=0.0):
    for w in W_:
        if w["s"] - T0 >= after - .01 and n_(w["w"]) == word: return w["s"] - T0
    raise KeyError(word)
import re; n_ = lambda x: re.sub(r"[^a-z']", "", x.lower())
SL, SW, SCX = 64, 824, 476
t_mental = at("mental"); t_chat = at("chatter"); t_noise = at("noise"); t_ill = at("illusions"); t_mind = at("mind", t_ill)
t_this = at("this", t_mind); t_not = at("not", t_this); t_real = at("reality", t_not)

random.seed(7)
sq = []
for i in range(46):
    cx, cy = SCX + random.uniform(-400, 400), 860 + random.uniform(-420, 420)
    d = f"M{cx:.0f} {cy:.0f}" + "".join(f" q{random.uniform(-60,60):.0f} {random.uniform(-60,60):.0f} {random.uniform(-90,90):.0f} {random.uniform(-40,40):.0f}" for _ in range(3))
    sq.append(f'<path class="sq" d="{d}" stroke="{"#FFE300" if i % 5 == 0 else "#FFFFFF"}" stroke-width="{random.choice([2,2.5,3])}" fill="none" stroke-linecap="round" opacity="0"/>')
body = [amb_html(SCX, 850, 1200),
        f'<svg class="a" id="noise" style="left:0;top:0;width:1080px;height:1920px" viewBox="0 0 1080 1920">{"".join(sq)}</svg>',
        gl("g1", SCX, 680, 700), gl("g2", SCX, 1170, 900),
        T("l1", W("MENTAL", "", "w1") + "<br>" + W("CHATTER", "", "w1"), SL, 490, SW, 112, "yu w sh", "center"),
        T("l2", "NOISE", SL, 745, SW, 176, "bh y sh", "center"),
        T("l3", "ILLUSIONS", SL, 960, SW, 112, "yu w sh", "center"),
        T("l3b", "OF THE MIND", SL, 1082, SW, 40, "mm g", "center", "padding-left:.24em;box-sizing:border-box"),
        strk("s1", SCX - 230, 538, 460), strk("s1b", SCX - 260, 641, 520), strk("s2", SCX - 270, 832, 540), strk("s3", SCX - 320, 1010, 640),
        T("nr", "NOT<br>REALITY.", SL, 1170, SW, 112, "ar tx", "center", "white-space:nowrap;line-height:.9"),
        ]
js = [ambient(DUR), 'tl.set(["#g1","#g2"],{opacity:0},0);',
      # the noise: squiggles flicker in as the chatter starts and jitter until "not reality"
      f'tl.to(".sq",{{opacity:.38,duration:.5,stagger:{{each:.035,from:"random"}},ease:"power2.out"}},{max(t_mental - .5, 0):.3f});',
      f'tl.fromTo(".sq",{{x:-6,y:4}},{{x:6,y:-4,duration:.16,repeat:{int((t_not - t_mental) / .16)},yoyo:true,ease:"none",stagger:{{each:.01,from:"random"}}}},{t_mental:.3f});',
      f'tl.to(".sq",{{opacity:0,duration:.6,stagger:{{each:.01,from:"random"}},ease:"power2.in"}},{t_not - .1:.3f});',
      words_on("#l1 .w1", [t_mental, t_chat]), f'fadeIn("#g1",{t_mental:.3f},.6);',
      f'popIn("#l2",{t_noise - .06:.3f},.55);',
      f'blurIn("#l3",{t_ill - .06:.3f},.5,26);blurIn("#l3b",{t_mind - .25:.3f},.45,12);',
      # "This is not reality": the three are struck and dimmed, NOT REALITY lands
      strike_js("s1", t_this - .06), strike_js("s1b", t_this + .02), strike_js("s2", t_this + .1), strike_js("s3", t_this + .2),
      f'dim(["#l1","#l2","#l3","#l3b"],{t_not:.3f},.32,.5);',
      f'zoomIn("#nr",{t_not - .05:.3f},.6);fadeIn("#g2",{t_not:.3f},.5);',
      f'press("#nr",{t_real + .25:.3f});flash("#g2",{t_real + .3:.3f});']
write("n1_chatter", "".join(body), "".join(js), DUR)
render("n1_chatter"); print(stills("n1_chatter"))
