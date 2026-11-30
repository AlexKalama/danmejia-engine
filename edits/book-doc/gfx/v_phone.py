"""Vertical (1080x1920) phone: internet / camera / maps / music / messages / videos pop on either side of a tall phone
on each spoken word, ALMOST unlimited / INFORMATION stacked above it, then 'Today?' everything collapses into the phone,
it freezes (spinner + 3 s counter), and on 'pissed off' a hard yellow flash and 3 seconds / pissed / off. stacked.
Same look and cue timing as g_phone.py."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *

CXS, CYS, SX, SW = 476, 719, 64, 824            # safe-box centre (= camera push origin) and column


def build(name="v_phone"):
    c = Cue("phone"); dur = c.dur
    t_had = c.at("had"); t_int = c.at("internet"); t_pocket = c.at("pocket")
    t_cam = c.at("camera"); t_map = c.at("Maps"); t_mus = c.at("Music"); t_msg = c.at("Messages"); t_vid = c.at("Videos")
    t_alm = c.at("Almost"); t_unl = c.at("unlimited"); t_inf = c.at("information"); t_today = c.at("Today")
    t_frz = c.at("freezes"); t_three = c.at("three"); t_pis = c.at("pissed"); t_off = c.at("off")
    PW, PH = 260, 600; PX, PY = CXS - PW // 2, 492; pcx, pcy = PX + PW // 2, PY + PH // 2
    LX, RX = 212, 740                             # icon column centres
    rows = [590, 800, 1010]
    items = [("globe", "INTERNET", t_int, LX, rows[0]), ("camera", "CAMERA", t_cam, RX, rows[0]),
             ("map", "MAPS", t_map, LX, rows[1]), ("music", "MUSIC", t_mus, RX, rows[1]),
             ("msg", "MESSAGES", t_msg, LX, rows[2]), ("video", "VIDEOS", t_vid, RX, rows[2])]
    R = 60
    svg = [f'<svg class="a" style="left:0;top:0;width:1080px;height:1920px" viewBox="0 0 1080 1920">']
    for i, (_, _, _, x, y) in enumerate(items):
        xa, xb = (x + R + 8, PX - 10) if x < pcx else (x - R - 8, PX + PW + 10)
        svg.append(f'<path id="cn{i}" class="ln" pathLength="1" d="M{xa} {y} H{xb}" stroke="rgba(255,227,0,.55)" stroke-width="2" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
                   f'<circle id="pd{i}" cx="{xa}" cy="{y}" r="5" fill="{Y}" opacity="0" style="filter:drop-shadow(0 0 6px {Y})"/>')
    svg.append('</svg>')
    body = [f'<div class="glow" id="gl" style="left:{pcx-560}px;top:{pcy-560}px;width:1120px;height:1120px;opacity:0"></div>', *svg,
            # phone
            f'<div class="a" id="ph" style="left:{PX}px;top:{PY}px;width:{PW}px;height:{PH}px">'
            f'<div class="a" id="scr" style="left:16px;top:16px;width:{PW-32}px;height:{PH-32}px;border-radius:34px;'
            f'background:radial-gradient(ellipse at 50% 40%,rgba(255,227,0,.16),rgba(255,227,0,0) 70%),#0d0d0d;opacity:0"></div>'
            f'<svg class="a" style="left:0;top:0;width:{PW}px;height:{PH}px" viewBox="0 0 {PW} {PH}">'
            f'<rect class="ln d" pathLength="1" x="2" y="2" width="{PW-4}" height="{PH-4}" rx="46" stroke="#fff" stroke-width="3" style="stroke-dasharray:1 1"/>'
            f'<rect class="ln d" pathLength="1" x="16" y="16" width="{PW-32}" height="{PH-32}" rx="34" stroke="rgba(255,255,255,.18)" stroke-width="1.5" style="stroke-dasharray:1 1"/>'
            f'<rect class="ln d" pathLength="1" x="{PW/2-44}" y="34" width="88" height="26" rx="13" stroke="rgba(255,255,255,.55)" stroke-width="2" style="stroke-dasharray:1 1"/>'
            f'<path class="ln d" pathLength="1" d="M{PW+1} 140 v66" stroke="#fff" stroke-width="4" style="stroke-dasharray:1 1"/>'
            f'</svg>'
            # spinner + counter on the screen
            f'<div class="a" id="spw" style="left:{PW/2-80}px;top:{PH/2-150}px;width:160px;height:160px;opacity:0">'
            f'<svg viewBox="0 0 160 160" style="width:160px;height:160px"><circle cx="80" cy="80" r="64" fill="none" stroke="rgba(255,255,255,.12)" stroke-width="8"/>'
            f'<g id="spin" style="transform-origin:80px 80px"><circle cx="80" cy="80" r="64" fill="none" stroke="{Y}" stroke-width="8" stroke-linecap="round" stroke-dasharray="110 400" style="filter:drop-shadow(0 0 8px rgba(255,227,0,.7))"/></g></svg></div>'
            f'<div class="a me w" id="cnt" style="left:0;width:{PW}px;text-align:center;top:{PH/2+36}px;font-size:84px;font-variant-numeric:tabular-nums;opacity:0">0.0</div>'
            f'<div class="a mm g" id="cntl" style="left:0;width:{PW}px;text-align:center;top:{PH/2+134}px;font-size:34px;opacity:0">SECONDS</div>'
            f'</div>']
    for i, (k, lab, t, x, y) in enumerate(items):
        body.append(f'<div class="a" id="ic{i}" style="left:{x-R}px;top:{y-R}px;width:{2*R}px;height:{2*R}px;opacity:0">'
                    f'<div class="a" style="inset:0;border-radius:50%;border:2px solid rgba(255,227,0,.75);box-shadow:0 0 30px rgba(255,227,0,.18),inset 0 0 24px rgba(255,227,0,.08)"></div>'
                    f'{ico(k, f"i{i}", R-32, R-32, 64, WH, 1.3)}'
                    f'<div class="a mm w" style="left:-120px;width:{2*R+240}px;text-align:center;top:{2*R+14}px;font-size:34px">{lab}</div></div>')
    body += [
        f'<div class="a yu w" id="txt" style="left:{SX}px;width:{SW}px;text-align:center;top:300px;font-size:66px;line-height:1.08">'
        f'<span id="tw0" style="display:inline-block">ALMOST</span> <span id="tw1" class="bh y" style="display:inline-block;font-size:84px;padding:0 .08em">unlimited</span><br>'
        f'<span id="tw2" style="display:inline-block">INFORMATION</span></div>',
        f'<div class="a mm y" id="tod" style="left:{SX}px;width:{SW}px;text-align:center;top:360px;font-size:44px;opacity:0">TODAY?</div>',
        f'<div class="fs yb" id="fl" style="opacity:0"></div>',
        f'<div class="a bh w sh" id="b1" style="left:{SX}px;width:{SW}px;text-align:center;top:350px;font-size:136px;opacity:0">3 seconds</div>',
        f'<div class="a bh y sh" id="b2" style="left:{SX}px;width:{SW}px;text-align:center;top:580px;font-size:196px;line-height:.92;opacity:0;'
        f'text-shadow:0 0 40px rgba(255,227,0,.35),0 6px 24px rgba(0,0,0,.6)">pissed<br>off.</div>',
    ]
    js = [f'tl.set("#cam",{{transformOrigin:"{CXS}px {CYS}px"}},0);push("#cam",{dur:.2f},1,1.05);', f'fadeIn("#gl",0,1.5);',
          f'draw("#ph .d",{max(t_had-.3,0):.2f},1.1,"power2.inOut");',
          f'fadeIn("#scr",{t_int-.2:.2f},.6);',
          f'press("#ph",{t_pocket:.2f});']
    for i, (_, _, t, x, y) in enumerate(items):
        js.append(f'tl.fromTo("#ic{i}",{{opacity:0,scale:.6,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.55,ease:"back.out(2)"}},{t-.1:.2f});')
        js.append(f'draw("#i{i} .d",{t-.05:.2f},.8);draw("#cn{i}",{t:.2f},.5,"expo.out");')
        js.append(f'tl.fromTo("#ic{i} > div:first-child",{{boxShadow:"0 0 60px rgba(255,227,0,.6),inset 0 0 24px rgba(255,227,0,.25)"}},{{boxShadow:"0 0 30px rgba(255,227,0,.18),inset 0 0 24px rgba(255,227,0,.08)",duration:.9}},{t+.1:.2f});')
        js.append(f'tl.fromTo("#ic{i}",{{y:0}},{{y:{-8 if i % 2 else 8},duration:{max(t_today-t-.2,.5):.2f},ease:"sine.inOut"}},{t+.5:.2f});')
    js += [f'blurIn("#tw0",{t_alm-.08:.2f});blurIn("#tw1",{t_unl-.08:.2f});blurIn("#tw2",{t_inf-.08:.2f});',
           f'tl.to("#scr",{{opacity:1,background:"radial-gradient(ellipse at 50% 40%,rgba(255,227,0,.34),rgba(255,227,0,0) 75%),#141414",duration:.8}},{t_unl:.2f});']
    # data pulses into the phone while 'unlimited information'
    for i, (_, _, _, x, y) in enumerate(items):
        xa, xb = (x + R + 8, PX - 10) if x < pcx else (x - R - 8, PX + PW + 10)
        st = t_unl + .07 * i
        n = max(1, int((t_today - st) / .55))
        js.append(f'tl.set("#pd{i}",{{opacity:1}},{st:.2f});tl.fromTo("#pd{i}",{{attr:{{cx:{xa}}}}},{{attr:{{cx:{xb}}},duration:.5,ease:"power1.in",repeat:{n-1},repeatDelay:.05}},{st:.2f});'
                  f'tl.set("#pd{i}",{{opacity:0}},{st+n*.55:.2f});')
    # Today? collapse into the phone
    for i, (_, _, _, x, y) in enumerate(items):
        js.append(f'tl.to("#ic{i}",{{x:{pcx-x},y:{pcy-y},scale:.15,opacity:0,filter:"blur(6px)",duration:.6,ease:"expo.in"}},{t_today-.05+.04*i:.2f});')
        js.append(f'tl.to("#cn{i}",{{strokeDashoffset:-1,duration:.45,ease:"power2.in"}},{t_today:.2f});')
    js += [f'out("#txt",{t_today-.15:.2f},.4);blurIn("#tod",{t_today:.2f});out("#tod",{t_frz-.2:.2f},.4);',
           f'tl.to("#ph",{{scale:1.15,y:-60,duration:.9,ease:"expo.inOut"}},{t_today+.45:.2f});',
           f'tl.to("#scr",{{background:"radial-gradient(ellipse at 50% 40%,rgba(255,227,0,.06),rgba(255,227,0,0) 75%),#0d0d0d",duration:.6}},{t_today+.4:.2f});',
           f'press("#ph",{t_today+.55:.2f});',
           f'zoomIn("#spw",{t_frz-.1:.2f},.5);fadeIn("#cnt",{t_frz:.2f},.3);fadeIn("#cntl",{t_frz:.2f},.3);',
           f'tl.fromTo("#spin",{{rotation:0}},{{rotation:{360 * int((dur - t_frz) * 1.3 + 1)},duration:{dur-t_frz+.1:.2f},ease:"none"}},{t_frz-.1:.2f});',
           f'count("#cnt",0,3,{t_frz:.2f},{t_pis-t_frz-.08:.2f},"","",1,false);',
           f'tl.to("#cnt",{{color:"{Y}",duration:.2}},{t_three:.2f});',
           # pissed off
           f'tl.fromTo("#fl",{{opacity:0}},{{opacity:.92,duration:.05}},{t_pis-.04:.2f});tl.to("#fl",{{opacity:0,duration:.5,ease:"power2.out"}},{t_pis+.04:.2f});',
           f'tl.to("#ph",{{opacity:.22,filter:"blur(5px)",scale:1.05,duration:.35,ease:"power2.out"}},{t_pis:.2f});',
           f'tl.fromTo("#b1",{{opacity:0,scale:1.3,filter:"blur(16px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.4,ease:"expo.out"}},{t_pis-.02:.2f});',
           f'tl.fromTo("#b2",{{opacity:0,scale:1.45,filter:"blur(20px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.42,ease:"expo.out"}},{t_off-.12:.2f});',
           f'tl.fromTo("#cam",{{x:0}},{{x:12,duration:.04,repeat:5,yoyo:true,ease:"none"}},{t_pis:.2f});tl.set("#cam",{{x:0}},{t_pis+.26:.2f});',
           f'tl.fromTo("#b2",{{letterSpacing:"-0.02em"}},{{letterSpacing:"0.005em",duration:{max(dur-t_off,.3):.2f},ease:"none"}},{t_off:.2f});',
           ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("v_phone"); print(stills("v_phone"))
