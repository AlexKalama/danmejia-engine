"""Vertical (1080x1920) book call-to-action for the Shorts endings: the approved g_bookcta.py look re-laid out for a phone.
Same Cue("bookcta") timing, so every element lands on the same spoken word as in the film:
  cover floats in (sheen, warm book-orange glow) -> "go much deeper INTO THESE IDEAS." -> THIS ENTIRE SERIES COMES FROM MY BOOK
  -> YOUR PERCEPTION IS F*CKING UP YOUR LIFE. -> on "find the book" an AVAILABLE ON AMAZON chip (real Amazon mark)
  -> on "link in the description" the yellow LINK IN THE DESCRIPTION chip with a bouncing down arrow.
Captions are hidden while this plays, so it may use y 288-1480; everything centres on the safe column x 476 (x 64-888).
Run:  cd gfx && GFX_PORTRAIT=1 PATH=$HOME/.local/bin:$PATH python3 v_bookcta.py"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

COVER = "/Users/aktorking/Downloads/danmejia-engine/edits/book-doc/cover.png"
AMZ = "/Users/aktorking/Downloads/danmejia-engine/library/brands/amazon.svg"
CX = 476                                   # safe column centre
BH_ = 600; BW_ = round(BH_ * 683 / 1024)   # cover 400 x 600
BX, BY = CX - BW_ // 2, 318
L, WD = 64, 824                            # text column


def build(name="v_bookcta"):
    c = Cue("bookcta"); dur = c.dur
    deep = times(c, "go much deeper into these ideas")
    ser = times(c, "this entire series comes from my book")
    ti = times(c, "Your Perception Is F#cking Up Your Life")
    find = c.at("find the book")
    link = times(c, "link in the description")
    copy_asset(name, COVER, "cover.png"); copy_asset(name, AMZ, "amazon.svg")

    body = [gl("amb", CX, 900, 1300),
            f'<div class="glow" id="bkg" style="left:{CX - 620}px;top:{BY + BH_ / 2 - 620:.0f}px;width:1240px;height:1240px;'
            f'background:radial-gradient(circle,rgba(255,120,30,.24),rgba(255,120,30,0) 62%);opacity:0"></div>',
            f'<div class="a" id="shad" style="left:{BX - 30}px;top:{BY + BH_ - 14}px;width:{BW_ + 60}px;height:64px;border-radius:50%;'
            f'background:radial-gradient(ellipse,rgba(0,0,0,.92),rgba(0,0,0,0) 70%);filter:blur(8px);opacity:0"></div>',
            f'<div class="a" id="bk" style="left:{BX}px;top:{BY}px;width:{BW_}px;height:{BH_}px;border-radius:3px 8px 8px 3px;overflow:hidden;'
            f'box-shadow:0 44px 90px rgba(0,0,0,.78),0 14px 28px rgba(0,0,0,.55)">'
            f'<img src="cover.png" style="width:100%;height:100%;display:block"/>'
            f'<div style="position:absolute;left:0;top:0;bottom:0;width:18px;background:linear-gradient(90deg,rgba(0,0,0,.4),rgba(255,255,255,.16) 40%,rgba(0,0,0,.16) 60%,rgba(0,0,0,0))"></div>'
            f'<div id="sheen" style="position:absolute;top:-20%;bottom:-20%;left:-45%;width:32%;transform:skewX(-18deg);'
            f'background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.34),rgba(255,255,255,0))"></div></div>',
            # opening: go much deeper / INTO THESE IDEAS.  (sits where the title will land)
            T("dp", '<span class="dw bh y" style="display:inline-block;font-size:118px">go</span> ' + W("much", "bh y", "dw") + " " + W("deeper", "bh y", "dw") +
              '<div style="margin-top:22px;font-size:66px">' + W("INTO THESE IDEAS.", "yu w", "dw") + '</div>',
              L, 1010, WD, 118, "", "center", "line-height:1;white-space:nowrap"),
            # series label + title
            f'<div class="rule" id="sr" style="left:{CX - 45}px;top:968px;width:90px;transform-origin:center"></div>',
            T("se", W("THIS ENTIRE SERIES COMES FROM MY BOOK", "", "sw"), L, 988, WD, 25, "mm y", "center", "letter-spacing:.2em;white-space:nowrap"),
            T("tt", W("YOUR PERCEPTION", "", "tw") + "<br>" + W("IS", "", "tw") +
              ' <span class="tw bh y" style="display:inline-block;font-size:100px;letter-spacing:-.01em">F*CKING</span><br>' + W("UP YOUR LIFE.", "", "tw"),
              L, 1040, WD, 82, "yu w", "center", "line-height:.98;white-space:nowrap"),
            # AVAILABLE ON AMAZON (real mark) - white paper chip
            f'<div class="a wb" id="amz" style="left:{CX - 300}px;top:1350px;width:600px;height:92px;border-radius:46px;display:flex;align-items:center;'
            f'justify-content:center;gap:20px;box-shadow:0 18px 40px rgba(0,0,0,.55)">'
            f'<img id="amzl" src="amazon.svg" style="width:62px;height:62px;display:block"/>'
            f'<div class="yu k" style="font-size:38px;letter-spacing:.01em;white-space:nowrap">AVAILABLE ON AMAZON</div>'
            f'<i class="sheen2" id="ash" style="position:absolute;top:-30%;bottom:-30%;left:-30%;width:20%;transform:skewX(-20deg);'
            f'background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,227,0,.45),rgba(255,255,255,0))"></i></div>',
            # LINK IN THE DESCRIPTION chip + arrow
            f'<div class="a yb" id="chip" style="left:{CX - 330}px;top:1462px;width:660px;height:88px;border-radius:4px;display:flex;align-items:center;'
            f'justify-content:center;gap:18px;box-shadow:0 18px 40px rgba(0,0,0,.55),0 0 40px rgba(255,227,0,.2)">'
            f'<div class="yu k" style="font-size:38px;letter-spacing:.02em;white-space:nowrap">LINK IN THE DESCRIPTION</div>'
            f'<svg id="dar" viewBox="0 0 24 24" style="width:48px;height:48px;stroke:{K};stroke-width:2.6"><g style="stroke-dasharray:1 1">'
            f'<path class="ln d" pathLength="1" d="M12 3v17M5.5 13.5l6.5 6.5 6.5-6.5"/></g></svg></div>',
            ]
    rep = lambda p: max(int((dur - 1.2) / p) - 1, 1)
    js = [ambient(dur, (1, 1.035)),
          f'tl.fromTo("#bk",{{opacity:0,y:70,scale:.92,rotationY:-16,transformPerspective:1400,filter:"blur(12px)"}},'
          f'{{opacity:1,y:0,scale:1,rotationY:0,filter:"blur(0px)",duration:1.15,ease:"expo.out"}},.05);',
          f'tl.fromTo("#shad",{{opacity:0}},{{opacity:.85,duration:1}},.3);',
          f'tl.fromTo("#bkg",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:1.6,ease:"power2.out"}},.15);',
          f'tl.to("#bk",{{y:-16,duration:2.2,ease:"sine.inOut",yoyo:true,repeat:{rep(2.2)}}},1.2);',
          f'tl.to("#shad",{{scaleX:.9,opacity:.6,duration:2.2,ease:"sine.inOut",yoyo:true,repeat:{rep(2.2)}}},1.2);',
          f'tl.fromTo("#sheen",{{x:0}},{{x:{BW_ * 2.4:.0f},duration:1.2,ease:"power2.inOut"}},.85);',
          words_on("#dp .dw", deep, .08, .6, 34, 16),
          f'out("#dp",{ser[0] - .45:.3f},.35);',
          f'grow("#sr",{ser[0] - .1:.3f},.6);', words_on("#se .sw", ser, .06, .5, 12, 8),
          words_on("#tt .tw", ti, .08, .55, 34, 14),
          f'tl.to("#tt .bh",{{textShadow:"0 0 40px rgba(255,227,0,.5)",duration:.4}},{ti[3]:.3f});',
          # find the book: sheen + glow lift + Amazon chip springs up
          f'tl.fromTo("#sheen",{{x:0}},{{x:{BW_ * 2.4:.0f},duration:1.1,ease:"power2.inOut",immediateRender:false}},{find:.3f});',
          f'tl.to("#bkg",{{scale:1.15,duration:.8}},{find:.3f});',
          f'tl.fromTo("#amz",{{opacity:0,y:40,scale:.86,filter:"blur(10px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:.6,ease:"back.out(1.8)"}},{find - .1:.3f});',
          f'tl.fromTo("#amzl",{{scale:.4,rotation:-30}},{{scale:1,rotation:0,duration:.6,ease:"back.out(2.6)"}},{find + .05:.3f});',
          f'tl.fromTo("#ash",{{x:0}},{{x:800,duration:.9,ease:"power2.inOut"}},{find + .35:.3f});',
          # link in the description
          f'tl.fromTo("#chip",{{opacity:0,clipPath:"inset(0 100% 0 0 round 4px)",x:-10}},{{opacity:1,clipPath:"inset(0 0% 0 0 round 4px)",x:0,duration:.6,ease:"expo.out"}},{link[0] - .1:.3f});',
          f'draw("#dar .d",{link[0] + .15:.3f},.5,"expo.out");',
          f'tl.to("#dar",{{y:9,duration:.42,ease:"sine.inOut",yoyo:true,repeat:{max(int((dur - link[0] - .6) / .42), 1)}}},{link[0] + .6:.3f});',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("v_bookcta"); print(stills("v_bookcta"))
