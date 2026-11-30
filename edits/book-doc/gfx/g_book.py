"""Next-episode reveal: book cover slides in with a 3D tilt on the right, title stacks in on the left."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

COVER = "/Users/aktorking/Downloads/danmejia-engine/edits/book-doc/cover.png"
BH_, BW_ = 780, round(780 * 683 / 1024)
BX, BY = 1390 - BW_ // 2, 150


def build(name="book"):
    c = Cue(name); dur = c.dur
    intro = times(c, "That's what we're going into in the next video")
    ti = times(c, "Your Perception Is F#cking Up Your Life")
    lay = times(c, "the next layer")
    how = times(c, "how your mind learned to see the world")
    copy_asset(name, COVER, "cover.png")

    body = [amb_html(760, 520, 1300),
            f'<div class="glow" id="bkg" style="left:{BX + BW_ / 2 - 650:.0f}px;top:{BY + BH_ / 2 - 650:.0f}px;width:1300px;height:1300px;'
            f'background:radial-gradient(circle,rgba(255,120,30,.22),rgba(255,120,30,0) 62%);opacity:0"></div>',
            # intro
            T("i1", W("THAT'S WHAT WE'RE GOING INTO", "", "iw"), 0, 380, 1920, 60, "yu w", "center"),
            T("i2", W("next", "", "iw2") + " " + W("video.", "", "iw2"), 0, 470, 1920, 190, "bh y", "center", "line-height:1"),
            # label
            f'<div class="a" id="lab" style="left:96px;top:86px;display:flex;align-items:center;gap:16px">'
            f'<div class="yb" style="width:34px;height:34px;border-radius:4px;display:flex;align-items:center;justify-content:center"><svg viewBox="0 0 24 24" style="width:18px;height:18px"><path d="M7 4.5v15l12-7.5z" fill="#0B0B0B"/></svg></div>'
            f'<div class="mm w" style="font-size:24px">NEXT VIDEO</div></div>',
            # title
            T("tt", W("YOUR", "", "tw") + "<br>" + W("PERCEPTION", "", "tw") + "<br>" + W("IS", "", "tw") +
              ' <span class="tw bh y" style="display:inline-block;font-size:132px;letter-spacing:-.01em">F*CKING</span><br>' +
              W("UP YOUR LIFE.", "", "tw"), 96, 236, 1000, 112, "yu w", "left", "line-height:.94;white-space:nowrap"),
            f'<div class="rule" id="lr" style="left:96px;top:716px;width:120px;transform-origin:left"></div>',
            label("THE NEXT LAYER", 240, 704, "nl", 24, Y),
            T("hw", W("HOW YOUR MIND LEARNED", "", "hw") + "<br>" + W("TO SEE THE", "", "hw") + ' <span class="hw y" style="display:inline-block">WORLD.</span>',
              96, 768, 1000, 58, "yu w", "left", "line-height:1.02"),
            # cover with 3D tilt
            f'<div class="a" id="shad" style="left:{BX - 40}px;top:{BY + BH_ - 20}px;width:{BW_ + 80}px;height:90px;border-radius:50%;'
            f'background:radial-gradient(ellipse,rgba(0,0,0,.85),rgba(0,0,0,0) 70%);filter:blur(10px);opacity:0"></div>',
            f'<div class="a" id="bk" style="left:{BX}px;top:{BY}px;width:{BW_}px;height:{BH_}px;transform-style:preserve-3d">'
            f'<div style="position:absolute;inset:0;border-radius:4px 10px 10px 4px;overflow:hidden;'
            f'box-shadow:0 50px 90px rgba(0,0,0,.75),0 16px 30px rgba(0,0,0,.55),-18px 0 40px rgba(0,0,0,.35)">'
            f'<img src="cover.png" style="width:100%;height:100%;display:block"/>'
            f'<div style="position:absolute;left:0;top:0;bottom:0;width:26px;background:linear-gradient(90deg,rgba(0,0,0,.45),rgba(255,255,255,.18) 40%,rgba(0,0,0,.18) 60%,rgba(0,0,0,0))"></div>'
            f'<div style="position:absolute;inset:0;background:linear-gradient(120deg,rgba(255,255,255,.10),rgba(255,255,255,0) 40%,rgba(0,0,0,.18))"></div>'
            f'<div id="sheen" style="position:absolute;top:-20%;bottom:-20%;left:-40%;width:30%;transform:skewX(-18deg);'
            f'background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.35),rgba(255,255,255,0))"></div></div></div>',
            ]
    t_in = ti[0] - .25
    js = [ambient(dur, (1, 1.04)),
          words_on("#i1 .iw", intro[:5]),
          words_on("#i2 .iw2", intro[7:9], .08, .7, 40, 18),
          f'tl.fromTo("#i2",{{scale:1}},{{scale:1.06,duration:{max(t_in - intro[7], .3):.2f},ease:"none"}},{intro[7]:.3f});',
          f'out(["#i1","#i2"],{t_in - .3:.3f},.3);',
          f'tl.fromTo("#lab",{{opacity:0,x:-20,filter:"blur(8px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:.5,ease:"expo.out"}},{t_in - .1:.3f});',
          # cover slides in and settles in a tilt, then floats
          f'tl.fromTo("#bk",{{opacity:0,x:520,y:40,rotationY:-62,rotationX:10,rotationZ:6,transformPerspective:1700,filter:"blur(10px)"}},'
          f'{{opacity:1,x:0,y:0,rotationY:-16,rotationX:4,rotationZ:0,filter:"blur(0px)",duration:1.2,ease:"expo.out"}},{t_in:.3f});',
          f'tl.fromTo("#shad",{{opacity:0,scaleX:.4}},{{opacity:.9,scaleX:1,duration:1.2,ease:"expo.out"}},{t_in:.3f});',
          f'tl.fromTo("#bkg",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:1.4,ease:"power2.out"}},{t_in:.3f});',
          f'tl.to("#bk",{{rotationY:-9,rotationX:2,y:-16,duration:{dur - t_in - 1.2:.2f},ease:"sine.inOut"}},{t_in + 1.2:.3f});',
          f'tl.to("#shad",{{scaleX:.92,opacity:.7,duration:{dur - t_in - 1.2:.2f},ease:"sine.inOut"}},{t_in + 1.2:.3f});',
          f'tl.fromTo("#sheen",{{x:0}},{{x:{BW_ * 2.2:.0f},duration:1.1,ease:"power2.inOut"}},{ti[-1]:.3f});',
          words_on("#tt .tw", ti, .08, .55, 36, 14),
          f'tl.to("#tt .bh",{{textShadow:"0 0 40px rgba(255,227,0,.5)",duration:.4}},{ti[3]:.3f});',
          f'grow("#lr",{lay[1] - .15:.3f},.6);blurIn("#nl",{lay[1] - .05:.3f},.45,10);',
          words_on("#hw .hw", how),
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("book"); print(stills("book"))
