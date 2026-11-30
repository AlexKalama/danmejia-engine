"""Book call-to-action: cover straight-on (slow float) on the left; THIS ENTIRE SERIES COMES FROM MY BOOK, the title,
and a yellow LINK IN THE DESCRIPTION chip with a down arrow."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

COVER = "/Users/aktorking/Downloads/danmejia-engine/edits/book-doc/cover.png"
BH_, BW_ = 760, round(760 * 683 / 1024)
BX, BY = 250, 150
RX, RW = 900, 924


def build(name="bookcta"):
    c = Cue(name); dur = c.dur
    deep = times(c, "go much deeper into these ideas")
    ser = times(c, "this entire series comes from my book")
    ti = times(c, "Your Perception Is F#cking Up Your Life")
    find = c.at("find the book")
    link = times(c, "link in the description")
    pay = None
    try:
        pay = c.at("pay attention to your mind")
    except KeyError:
        pass
    copy_asset(name, COVER, "cover.png")

    body = [amb_html(900, 520, 1400),
            f'<div class="glow" id="bkg" style="left:{BX + BW_ / 2 - 640:.0f}px;top:{BY + BH_ / 2 - 640:.0f}px;width:1280px;height:1280px;'
            f'background:radial-gradient(circle,rgba(255,120,30,.20),rgba(255,120,30,0) 62%);opacity:0"></div>',
            f'<div class="a" id="shad" style="left:{BX - 30}px;top:{BY + BH_ - 10}px;width:{BW_ + 60}px;height:70px;border-radius:50%;'
            f'background:radial-gradient(ellipse,rgba(0,0,0,.9),rgba(0,0,0,0) 70%);filter:blur(8px);opacity:0"></div>',
            f'<div class="a" id="bk" style="left:{BX}px;top:{BY}px;width:{BW_}px;height:{BH_}px;border-radius:3px 8px 8px 3px;overflow:hidden;'
            f'box-shadow:0 44px 90px rgba(0,0,0,.75),0 14px 28px rgba(0,0,0,.55)">'
            f'<img src="cover.png" style="width:100%;height:100%;display:block"/>'
            f'<div style="position:absolute;left:0;top:0;bottom:0;width:22px;background:linear-gradient(90deg,rgba(0,0,0,.4),rgba(255,255,255,.16) 40%,rgba(0,0,0,.16) 60%,rgba(0,0,0,0))"></div>'
            f'<div id="sheen" style="position:absolute;top:-20%;bottom:-20%;left:-40%;width:30%;transform:skewX(-18deg);'
            f'background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.32),rgba(255,255,255,0))"></div></div>',
            # opening: go much deeper
            T("dp", '<span class="dw bh y" style="display:inline-block;font-size:100px">go</span> ' + W("much", "bh y", "dw") + " " + W("deeper", "bh y", "dw") +
              '<div style="margin-top:26px;font-size:64px">' + W("INTO THESE IDEAS.", "yu w", "dw") + '</div>', RX, 400, RW, 100, "", "left", "line-height:1;white-space:nowrap"),
            # series label + title
            f'<div class="rule" id="sr" style="left:{RX}px;top:222px;width:90px;transform-origin:left"></div>',
            T("se", W("THIS ENTIRE SERIES COMES FROM MY BOOK", "", "sw"), RX, 244, RW, 24, "mm y", "left", "letter-spacing:.22em;white-space:nowrap"),
            T("tt", W("YOUR", "", "tw") + "<br>" + W("PERCEPTION", "", "tw") + "<br>" + W("IS", "", "tw") +
              ' <span class="tw bh y" style="display:inline-block;font-size:120px;letter-spacing:-.01em">F*CKING</span><br>' + W("UP YOUR LIFE.", "", "tw"),
              RX, 304, RW, 102, "yu w", "left", "line-height:.94;white-space:nowrap"),
            # chip
            f'<div class="a yb" id="chip" style="left:{RX}px;top:742px;height:96px;padding:0 30px 0 34px;border-radius:4px;display:flex;align-items:center;gap:22px;'
            f'box-shadow:0 18px 40px rgba(0,0,0,.55),0 0 40px rgba(255,227,0,.18)">'
            f'<div class="yu k" id="chipt" style="font-size:42px;letter-spacing:.02em;white-space:nowrap">LINK IN THE DESCRIPTION</div>'
            f'<svg id="dar" viewBox="0 0 24 24" style="width:54px;height:54px;stroke:{K};stroke-width:2.6"><g style="stroke-dasharray:1 1">'
            f'<path class="ln d" pathLength="1" d="M12 3v17M5.5 13.5l6.5 6.5 6.5-6.5"/></g></svg></div>',
            ]
    js = [ambient(dur, (1, 1.035)),
          f'tl.fromTo("#bk",{{opacity:0,y:60,scale:.94,filter:"blur(12px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:1.1,ease:"expo.out"}},.1);',
          f'tl.fromTo("#shad",{{opacity:0}},{{opacity:.85,duration:1}},.3);',
          f'tl.fromTo("#bkg",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:1.6,ease:"power2.out"}},.2);',
          # slow float (yoyo), shadow breathes with it
          f'tl.to("#bk",{{y:-18,duration:2.2,ease:"sine.inOut",yoyo:true,repeat:{max(int((dur - 1.2) / 2.2) - 1, 1)}}},1.2);',
          f'tl.to("#shad",{{scaleX:.9,opacity:.6,duration:2.2,ease:"sine.inOut",yoyo:true,repeat:{max(int((dur - 1.2) / 2.2) - 1, 1)}}},1.2);',
          f'tl.fromTo("#sheen",{{x:0}},{{x:{BW_ * 2.2:.0f},duration:1.2,ease:"power2.inOut"}},.9);',
          words_on("#dp .dw", deep, .08, .6, 34, 16),
          f'out("#dp",{ser[0] - .4:.3f},.35);',
          f'grow("#sr",{ser[0] - .1:.3f},.6);', words_on("#se .sw", ser, .06, .5, 12, 8),
          words_on("#tt .tw", ti, .08, .55, 34, 14),
          f'tl.to("#tt .bh",{{textShadow:"0 0 40px rgba(255,227,0,.5)",duration:.4}},{ti[3]:.3f});',
          f'tl.fromTo("#sheen",{{x:0}},{{x:{BW_ * 2.2:.0f},duration:1.1,ease:"power2.inOut",immediateRender:false}},{find:.3f});',
          f'tl.to("#bkg",{{scale:1.15,duration:.8}},{find:.3f});',
          f'tl.fromTo("#chip",{{opacity:0,clipPath:"inset(0 100% 0 0 round 4px)",x:-10}},{{opacity:1,clipPath:"inset(0 0% 0 0 round 4px)",x:0,duration:.6,ease:"expo.out"}},{link[0] - .1:.3f});',
          f'draw("#dar .d",{link[0] + .15:.3f},.5,"expo.out");',
          f'tl.to("#dar",{{y:10,duration:.45,ease:"sine.inOut",yoyo:true,repeat:{max(int((dur - link[0] - .6) / .45), 1)}}},{link[0] + .6:.3f});',
          ]
    if pay is not None:
        js.append(f'tl.to(["#tt","#se","#chip"],{{opacity:.5,filter:"blur(1.5px)",duration:.8}},{pay:.3f});')
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("bookcta"); print(stills("bookcta"))
