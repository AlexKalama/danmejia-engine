"""Render one vertical Short. Stages: mg (print Bodoni + hook graphics), base (4K crops, cards, B-roll), words (BiRefNet cut-outs over big words), final (join, captions, sound, outro)."""
import json, os, re, subprocess, sys, shutil
from pathlib import Path
import numpy as np, cv2
import shorts_slate as SL
import sys as _sys, os as _os; _sys.path.append(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))); from venc import x264  # DAN_VENC encoder switch (tools/venc.py); unset = libx264, args unchanged
sid = sys.argv[1]; stages = sys.argv[2:] or ["mg", "base", "words", "final"]
FF = "/Users/aktorking/.local/bin/ffmpeg"; RAW = "/Users/aktorking/Documents/DAN FREE MIND HUB/CLAUDE EDIT RAW FILES/IMG_5375 ✅.MOV"; ESS = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN ESSENTIALS"; MUS = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SOUNDTRAX"
OUT_DIR = Path("/Users/aktorking/Downloads/danmejia-engine/out/2026-11-09/pending/LUANG-PI-RIVER-SHORTS"); SR = 48000; FPS = 30; W, H = 1080, 1920; WF, HF = 3840, 2160
P_ = json.load(open(f"shorts/{sid}_shots.json")); N = P_["N"]; SH = P_["shots"]; AN = json.load(open(f"shorts/{sid}_analysis.json")); segs, _ = SL.plan(sid); CH = SL.chunks(segs)
D = Path(f"shorts/{sid}"); D.mkdir(exist_ok=True)
HOOK_PARTS = dict(s1=("why do you only see", "CHAOS", "when you meditate?"), s2=("is thinking in meditation", "A BAD SIGN?", None), s3=("which level of meditation", "ARE YOU AT?", None), s4=("why would anyone become", "A MONK?", None), s5=("are you listening to", "THE VOICE", "in your head?"), s6=("is a 5-minute meditation", "ENOUGH?", None))
def sub_window():
    t = next(p["a"] for p in SL.phrases(sid) if p["plain"].lower().startswith("i have all other videos")) - .12; return t, N / FPS - t
MUSIC = dict(s1="DARKEST HOUR.mp3", s2="Organlight Silences.mp3", s3="SKY DADDY.mp3", s4="SOL CHILD.mp3", s5="Warm Circuit.mp3", s6="KISS OF HEALTH.mp3")
ENC = ["-an", *x264("-c:v", "libx264", "-crf", "13", "-preset", "veryfast", "-pix_fmt", "yuv420p"), "-r", str(FPS)]
TONE = "fps=30,zscale=t=linear:npl=600,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,hue=h=8:s=0.88,eq=gamma=0.98"
CARD_W, CARD_H, CARD_X, CARD_Y, CARD_R = 1037, 998, 21, 403, 48
_m = np.zeros((CARD_H * 4, CARD_W * 4), np.uint8); cv2.rectangle(_m, (CARD_R * 4, 0), (CARD_W * 4 - CARD_R * 4, CARD_H * 4), 255, -1); cv2.rectangle(_m, (0, CARD_R * 4), (CARD_W * 4, CARD_H * 4 - CARD_R * 4), 255, -1)
for c_ in ((CARD_R * 4, CARD_R * 4), (CARD_W * 4 - CARD_R * 4, CARD_R * 4), (CARD_R * 4, CARD_H * 4 - CARD_R * 4), (CARD_W * 4 - CARD_R * 4, CARD_H * 4 - CARD_R * 4)): cv2.circle(_m, c_, CARD_R * 4, 255, -1)
MASK = cv2.resize(_m, (CARD_W, CARD_H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
def card(content):
    c = np.zeros((H, W, 3), np.uint8); roi = content.astype(np.float32) * MASK; c[CARD_Y:CARD_Y + CARD_H, CARD_X:CARD_X + CARD_W] = roi.astype(np.uint8); return c
def head(view, f0, f1):
    all_ = AN["heads"]["L" if view == "dan" else "R"]; a = [h for h in all_ if f0 <= h[0] < f1] or all_; h = np.median(np.array(a), axis=0); return h[1] * WF, (h[2] - .35 * h[4]) * HF
def rect_full(s, u):
    e = u * u * (3 - 2 * u); z = s["z0"] + (s["z1"] - s["z0"]) * e; hc = HF / z; wc = hc * 9 / 16; px, top = s["_px"], s["_top"]; lk = .47 if s["view"] == "dan" else .53
    x0 = px - lk * wc; y0 = top - (.30 if s["kind"] in ("hook", "word") else .235) * hc; return min(max(x0, 0), WF - wc), min(max(y0, 0), HF - hc), wc, hc
def rect_two(s, u):
    e = u * u * (3 - 2 * u); z = s["z0"] + (s["z1"] - s["z0"]) * e; hc = HF / z; wc = hc * CARD_W / CARD_H; x0 = .515 * WF - wc / 2; y0 = HF - hc; return min(max(x0, 0), WF - wc), y0, wc, hc
def warp(img, r, tw, th):
    x0, y0, w, h = r; sc = tw / w; return cv2.warpAffine(img, np.array([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]], np.float32), (tw, th), flags=cv2.INTER_AREA if sc < .75 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def piece(i): return D / f"p{i:03d}.mp4"
def base_piece(i): return D / f"p{i:03d}_b.mp4" if SH[i]["kind"] == "word" else piece(i)
def writer(path): return subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *ENC, str(path)], stdin=subprocess.PIPE)
def stage_base():
    for s in SH:
        if s["view"] in ("dan", "lp"): s["_px"], s["_top"] = head(s["view"], s["f0"], s["f1"])
    si = 0; wr = None; ci = 0; rd = None; last = None; rem = 0; sz = WF * HF * 3
    for f in range(N):
        while ci < len(CH) and f >= CH[ci][0] + CH[ci][1]: ci += 1
        inside = ci < len(CH) and CH[ci][0] <= f < CH[ci][0] + CH[ci][1]
        if inside and (rd is None or f == CH[ci][0]):
            if rd: rd.kill()
            rd = subprocess.Popen([FF, "-v", "error", "-ss", f"{CH[ci][3]:.4f}", "-i", RAW, "-map", "0:v:0", "-vf", TONE + ",format=bgr24", "-frames:v", str(CH[ci][1]), "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=sz * 2)
        if inside:
            b = rd.stdout.read(sz)
            if len(b) == sz: last = np.frombuffer(b, np.uint8).reshape(HF, WF, 3)
        while si < len(SH) and f >= SH[si]["f1"]:
            if wr: wr.stdin.close(); wr.wait(); wr = None
            si += 1
        s = SH[si]; u = (f - s["f0"]) / max(s["f1"] - s["f0"] - 1, 1)
        if s["view"] == "broll": continue
        if wr is None: wr = writer(base_piece(si))
        im = card(warp(last, rect_two(s, u), CARD_W, CARD_H)) if s["view"] == "two" else warp(last, rect_full(s, u), W, H)
        wr.stdin.write(im.tobytes())
    if wr: wr.stdin.close(); wr.wait()
    if rd: rd.kill()
    import render2 as R2
    for i, s in enumerate(SH):
        if s["view"] != "broll": continue
        n = s["f1"] - s["f0"]; m = R2.MAN[s["key"]]; uw = m.get("usable_window_s"); off = uw[0] if uw else (.3 if m["duration"] >= n / FPS + .8 else 0.0); fr_ = m.get("fps", 30.0); opt = R2.OPT.get(s["key"], {}); BW, BH = 1560, 1502
        conv = f"fps={FPS}" if abs(fr_ - 30) < .1 or fr_ > 45 else f"framerate=fps={FPS}:interp_start=0:interp_end=255:scene=100"
        vf = f"{conv},scale={BW}:{BH}:force_original_aspect_ratio=increase:flags=lanczos,crop={BW}:{BH},setsar=1,trim=duration={n/FPS+.2:.3f},setpts=PTS-STARTPTS" + (",reverse,setpts=PTS-STARTPTS" if opt.get("reverse") else ",tpad=stop_mode=clone:stop_duration=2")
        rd = subprocess.Popen([FF, "-v", "error", "-ss", f"{off}", "-i", m["file"], "-vf", vf, "-frames:v", str(n), "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE); wr = writer(piece(i)); last = None; sx = m.get("subject_x", .5); z0, z1 = (1.03, 1.1) if i % 2 else (1.1, 1.03)
        for k in range(n):
            b = rd.stdout.read(BW * BH * 3)
            if len(b) == BW * BH * 3: last = np.frombuffer(b, np.uint8).reshape(BH, BW, 3)
            e = k / max(n - 1, 1); e = e * e * (3 - 2 * e); z = z0 + (z1 - z0) * e; w_ = BW / z; h_ = BH / z; x0 = min(max(sx * BW - w_ / 2, 0), BW - w_); y0 = (BH - h_) / 2; sc = CARD_W / w_
            wr.stdin.write(card(cv2.warpAffine(last, np.array([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]], np.float32), (CARD_W, CARD_H), flags=cv2.INTER_AREA)).tobytes())
        wr.stdin.close(); wr.wait(); rd.kill()
def stage_mg():
    import mg_build as MB
    from html import escape
    Y, W_ = MB.Y, MB.W_
    def vpage(body, js, dur):
        h = MB.page("@@B@@", "@@J@@", dur).replace("1920", "@@").replace("1080", "1920").replace("@@", "1080") if False else MB.page("@@B@@", "@@J@@", dur)
        h = h.replace("1920", "<<W>>").replace("1080", "1920").replace("<<W>>", "1080"); return h.replace("@@B@@", body).replace("@@J@@", js)
    def vgiant(word, base, width, height, fill, idp):
        F, sy, a = MB.fit(word, width, height); top = base - a
        return (f'<div class="a" id="{idp}w" style="left:0;top:0;width:1080px;height:1920px;transform-origin:540px {base}px">'
                f'<div class="a g" id="{idp}g1" style="top:{top+14}px;font-size:{F:.1f}px;color:{fill};transform:scaleY({sy:.3f});transform-origin:50% {a}px;filter:blur(12px);opacity:.28">{escape(word)}</div>'
                f'<div class="a g ink" id="{idp}g" style="top:{top}px;font-size:{F:.1f}px;color:{W_};transform:scaleY({sy:.3f});transform-origin:50% {a}px">{escape(word)}</div>'
                f'<div class="a g ink" id="{idp}gy" style="--p:0%;clip-path:polygon(0 100%,{MB.WAVE_CLIP},100% 100%);top:{top}px;font-size:{F:.1f}px;color:{fill};transform:scaleY({sy:.3f});transform-origin:50% {a}px">{escape(word)}</div></div>')
    def vposter(s):
        d, at = s["dur"], s["at"]; bg = '<div class="fs" id="dim" style="background:url(tex/paper_k.jpg) center/cover;opacity:0"></div>'
        strips = '<div class="a" id="e1" style="left:0;top:0;width:1080px;height:70px;background:url(tex/filmedge.png) 0 0/1920px 1080px;opacity:0"></div><div class="a" id="e2" style="left:0;top:1850px;width:1080px;height:70px;background:url(tex/filmedge.png) 0 100%/1920px 1080px;opacity:0"></div>'
        g = vgiant(s["word"], 650, 780, 410, Y, "p"); tx = ""; t_d = max(at - .3, 0)
        js = f'tl.to("#dim",{{opacity:.92,duration:.26,ease:"power2.out"}},{t_d:.3f});tl.to(["#e1","#e2"],{{opacity:.75,duration:.3}},{t_d:.3f});' + MB.giant_js("p", at, d)
        if s.get("kicker"):
            tx += f'<div class="a bh sh" id="kk" style="left:58px;top:128px;font-size:64px;color:{W_}">{escape(s["kicker"])}</div>'; js += f'blurIn("#kk",{max(at-.2,0):.3f});'
        if s.get("sub"):
            tx += f'<div class="a me sh" id="sb" style="right:58px;top:150px;font-size:34px;color:{Y};text-align:right;width:470px">{escape(s["sub"])}</div>'; js += f'blurIn("#sb",{at+.16:.3f});'
        js += f'out("#pw",{d-.34:.3f});' + "".join(f'out("#{x}",{d-.34:.3f});' for x in (["kk"] if s.get("kicker") else []) + (["sb"] if s.get("sub") else [])) + f'tl.to("#dim",{{opacity:0,duration:.3}},{d-.3:.3f});tl.to(["#e1","#e2"],{{opacity:0,duration:.3}},{d-.3:.3f});'
        return vpage(bg + strips + g + tx, js, d)
    def vhook2(s):
        """Opening question in the print style: Bodoni-H set-up line, one giant print word that slams in with a light streak and a white-to-yellow ink wipe, held long enough to read."""
        from PIL import ImageFont
        d = s["dur"]; bot = s.get("bot"); base, height = (470, 205) if bot else (500, 225); F = 100 * 880 / ImageFont.truetype(MB.BH, 100).getlength(s["top"]); size = min(86, F); y_t = base - height - size - 36; at = .2 + .1 * len(s["top"].split()) + .3
        tw = s["top"].split(); top = " ".join(f'<span id="t{i}" style="display:inline-block">{escape(w)}</span>' for i, w in enumerate(tw))
        Fp, sy, a = MB.fit(s["punch"], 760, height); ttop = base - a
        shine = f'<div class="a g ink" id="pshine" style="top:{ttop}px;font-size:{Fp:.1f}px;transform:scaleY({sy:.3f});transform-origin:50% {a}px;color:transparent;background:linear-gradient(105deg,rgba(255,255,255,0) 44%,rgba(255,255,255,.95) 50%,rgba(255,255,255,0) 56%);background-size:300% 100%;background-position:130% 0;-webkit-background-clip:text;background-clip:text">{escape(s["punch"])}</div>'
        g = vgiant(s["punch"], base, 760, height, Y, "p"); g = g[:-len("</div>")] + shine + "</div>"
        body = (f'<div class="a" id="scr" style="left:0;top:0;width:1080px;height:800px;opacity:0;background:linear-gradient(180deg,rgba(6,6,5,.86) 0%,rgba(6,6,5,.72) 55%,rgba(6,6,5,0) 100%)"></div>'
                f'<div class="a" id="e1" style="left:0;top:0;width:1080px;height:70px;background:url(tex/filmedge.png) 0 0/1920px 1080px;opacity:0"></div><div id="hk" class="a" style="left:0;top:0;width:1080px;height:800px;transform-origin:540px 340px">'
                f'<div class="a bh sh" id="tl_" style="left:60px;width:960px;text-align:center;top:{y_t:.0f}px;font-size:{size:.1f}px;line-height:1.1;color:{W_};white-space:nowrap">{top}</div>'
                f'<div class="a" id="rl" style="left:150px;width:780px;top:{base-height-18}px;height:2px;background:{Y};transform:scaleX(0);box-shadow:0 0 12px rgba(255,227,0,.6)"></div>' + g +
                f'<div class="a" id="st" style="left:-100px;width:1280px;top:{base-height/2-5:.0f}px;height:10px;background:linear-gradient(90deg,rgba(255,240,160,0),rgba(255,240,160,.95) 44%,#fff 50%,rgba(255,240,160,.95) 56%,rgba(255,240,160,0));filter:blur(7px);opacity:0;mix-blend-mode:screen"></div>'
                + (f'<div class="a bh sh" id="bl" style="left:60px;width:960px;text-align:center;top:{base+24}px;font-size:66px;line-height:1.1;color:{W_};white-space:nowrap">{escape(bot)}</div>' if bot else "") + "</div>")
        js = (f'tl.to("#scr",{{opacity:1,duration:.5,ease:"sine.out"}},0);tl.to("#e1",{{opacity:.75,duration:.4}},.1);tl.fromTo("#hk",{{scale:1}},{{scale:1.03,duration:{d:.3f},ease:"none"}},0);'
              + "".join(f'tl.fromTo("#t{i}",{{opacity:0,y:20,scale:1.28,filter:"blur(16px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:.55,ease:"expo.out"}},{.15+i*.1:.3f});' for i in range(len(tw)))
              + f'tl.to("#rl",{{scaleX:1,duration:.6,ease:"expo.out"}},{at-.2:.3f});'
              + f'tl.fromTo("#pw",{{scale:1.55,opacity:0,filter:"blur(24px)"}},{{scale:1,opacity:1,filter:"blur(0px)",duration:.42,ease:"expo.out"}},{at:.3f});tl.to("#pw",{{scale:1.035,duration:{d-at-.45:.2f},ease:"none"}},{at+.42:.3f});'
              + f'tl.fromTo("#pgy",{{"--p":"-6%"}},{{"--p":"112%",duration:.8,ease:"power2.inOut"}},{at+.16:.3f});'
              + f'tl.fromTo("#st",{{opacity:1,scaleX:.08}},{{opacity:0,scaleX:1.15,duration:.62,ease:"power2.out"}},{at+.03:.3f});tl.fromTo("#pg1",{{opacity:.75}},{{opacity:.28,duration:.8,ease:"power2.out"}},{at+.05:.3f});'
              + f'tl.fromTo("#pshine",{{backgroundPosition:"130% 0"}},{{backgroundPosition:"-30% 0",duration:1.0,ease:"power1.inOut"}},{at+.85:.3f});tl.to("#pshine",{{backgroundPosition:"130% 0",duration:0}},{d-2.6:.3f});tl.to("#pshine",{{backgroundPosition:"-30% 0",duration:1.0,ease:"power1.inOut"}},{d-2.55:.3f});'
              + (f'blurIn("#bl",{at+.5:.3f},.5);out("#bl",{d-.42:.3f});' if bot else "")
              + f'out("#tl_",{d-.42:.3f});out("#pw",{d-.42:.3f});tl.to("#rl",{{opacity:0,duration:.3}},{d-.42:.3f});tl.to("#scr",{{opacity:0,duration:.42,ease:"sine.in"}},{d-.42:.3f});tl.to("#e1",{{opacity:0,duration:.3}},{d-.42:.3f});')
        return vpage(body, js, d)
    def vsub(s):
        """The long-form subscribe card, same print look and motion, sitting on Dan's chest as he says YouTube channel."""
        d = s["dur"]; css = re.search(r"<style>(.*?)</style>", open("dyn_cta/index.html", encoding="utf8").read(), re.S).group(1); TOP, CX = 1051, 540
        css += f"""#root{{width:1080px;height:1920px}}.nm .a{{position:static}}#ui{{transform:scale(1.22);transform-origin:{CX}px {TOP+79}px}}#glow{{left:{CX}px;top:{TOP+79}px;width:1000px;height:640px;margin:-320px 0 0 -500px}}.card{{left:170px}}#sb{{top:{TOP}px}}
#yt{{position:absolute;left:186px;top:{TOP-62}px;height:50px;padding:0 18px 0 12px;display:flex;align-items:center;gap:10px;background:url(tex/paper_k.jpg) center/1920px 1080px;border:1px solid rgba(255,227,0,.62);rotate:-2deg;opacity:0;font-family:"YU";font-weight:700;font-size:22px;letter-spacing:.08em;text-transform:uppercase;color:#fff;box-shadow:0 12px 26px rgba(0,0,0,.55)}}#yt svg{{width:42px;height:30px}}"""
        body = (f'<style>{css}</style><div id="dim"></div><div id="glow"></div><div id="ui">'
                '<div id="yt"><svg viewBox="0 0 42 30"><rect width="42" height="30" rx="7" fill="#FFE300"/><path d="M17 8.5v13l11-6.5z" fill="#0B0B0A"/></svg>YouTube</div>'
                '<div class="card" id="sb"><div class="av" id="av"><img src="avatar.png"/></div><div class="nm"><div class="a">Dan Free Mind</div><div class="b">Master your mind. Live free.</div></div>'
                '<div class="sub" id="subbtn"><span class="t1">Subscribe</span><span class="t2"><svg viewBox="0 0 24 24"><path d="M9 16.2 4.8 12l-1.4 1.4L9 19 21 7l-1.4-1.4z"/></svg>Subscribed</span></div>'
                '<div class="bell" id="bellc"><span class="arc l"></span><span class="arc r"></span><svg id="bellsvg" viewBox="0 0 24 24"><path d="M12 2a1.5 1.5 0 0 1 1.5 1.5v.7A6.5 6.5 0 0 1 18.5 10.5v3.8l1.6 2.2c.4.6 0 1.5-.8 1.5H4.7c-.8 0-1.2-.9-.8-1.5l1.6-2.2v-3.8A6.5 6.5 0 0 1 10.5 4.2v-.7A1.5 1.5 0 0 1 12 2Zm0 20a2.6 2.6 0 0 0 2.5-2h-5A2.6 2.6 0 0 0 12 22Z"/></svg><span class="dot" id="dot"></span></div><div class="sheen"><i id="ssh"></i></div></div>'
                '<div id="cur"><svg viewBox="0 0 24 24"><path d="M5 2.5v17l4.6-4.3 3.1 7.1 3.1-1.4-3.1-6.9H19z" fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg></div><div class="cr" id="cr"></div></div>')
        C = 2.2; bx, by = 705, TOP + 79
        js = (f'const P=1500;tl.to("#dim",{{opacity:1,duration:.5,ease:"sine.inOut"}},0);tl.to("#glow",{{opacity:1,duration:.8,ease:"sine.out"}},.1);'
              'tl.fromTo("#sb",{opacity:0,y:70,scale:.86,rotationY:-26,rotationX:8,transformPerspective:P,transformOrigin:"50% 50%"},{opacity:1,y:0,scale:1,rotationY:-5,rotationX:0,duration:.8,ease:"back.out(1.5)"},.06);'
              'tl.fromTo("#av",{scale:.6},{scale:1,duration:.6,ease:"back.out(2.4)"},.22);tl.fromTo("#ssh",{x:0},{x:1100,duration:.9,ease:"power2.inOut"},.5);'
              'tl.fromTo("#yt",{opacity:0,y:26,scale:.8},{opacity:1,y:0,scale:1,duration:.5,ease:"back.out(2)"},.42);'
              f'tl.set("#cur",{{x:{bx+130},y:{by+230},opacity:0}},0);tl.to("#cur",{{opacity:1,duration:.2}},{C-.62:.3f}).to("#cur",{{x:{bx-10},y:{by-6},duration:.6,ease:"power3.inOut"}},{C-.62:.3f});'
              f'tl.to("#cur",{{scale:.86,duration:.08}},{C:.3f}).to("#cur",{{scale:1,duration:.18,ease:"back.out(3)"}},{C+.08:.3f});tl.set("#cr",{{x:{bx},y:{by},opacity:0}},0).fromTo("#cr",{{opacity:.95,scale:.4}},{{opacity:0,scale:4.2,duration:.55,ease:"power2.out",immediateRender:false}},{C+.02:.3f});'
              f'tl.to("#subbtn",{{scale:.94,duration:.08}},{C:.3f}).to("#subbtn",{{scale:1,duration:.3,ease:"back.out(3)"}},{C+.08:.3f});tl.set("#subbtn",{{backgroundImage:"url(tex/paper_k.jpg)",color:"#FFE300",outline:"1px solid rgba(255,227,0,.7)"}},{C+.03:.3f});'
              f'tl.to("#subbtn .t1",{{opacity:0,y:-14,duration:.18}},{C+.03:.3f}).fromTo("#subbtn .t2",{{opacity:0,y:16}},{{opacity:1,y:0,duration:.28,ease:"back.out(2)"}},{C+.11:.3f});tl.set("#bellc",{{backgroundImage:"url(tex/paper_y.jpg)"}},{C+.13:.3f});'
              f'tl.to("#bellc",{{scale:1.2,duration:.14,ease:"power2.out"}},{C+.13:.3f}).to("#bellc",{{scale:1,duration:.4,ease:"elastic.out(1,.45)"}},{C+.27:.3f});'
              f'[[26,.1],[-22,.15],[17,.15],[-12,.15],[7,.15],[-3,.15],[0,.15]].reduce((t,[a,d])=>{{tl.to("#bellsvg",{{rotation:a,duration:d,ease:"sine.inOut"}},t);return t+d;}},{C+.21:.3f});'
              f'[".arc.l",".arc.r"].forEach(s=>{{tl.fromTo("#bellc "+s,{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.18,ease:"power2.out"}},{C+.21:.3f}).to("#bellc "+s,{{opacity:0,duration:.25}},{C+.45:.3f}).fromTo("#bellc "+s,{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.18,ease:"power2.out"}},{C+.55:.3f}).to("#bellc "+s,{{opacity:0,duration:.25}},{C+.81:.3f});}});'
              f'tl.to("#dot",{{opacity:1,scale:1,duration:.3,ease:"back.out(3)"}},{C+.28:.3f});tl.to("#cur",{{opacity:0,x:{bx+60},y:{by+58},duration:.35,ease:"power2.in"}},{C+.58:.3f});'
              f'tl.to(["#sb","#yt"],{{opacity:0,y:"-=30",filter:"blur(10px)",duration:.42,ease:"power2.in"}},{d-.45:.3f});tl.to("#dim",{{opacity:0,duration:.45,ease:"sine.inOut"}},{d-.45:.3f});tl.to("#glow",{{opacity:0,duration:.45}},{d-.45:.3f});')
        return vpage(body, js, d)
    MB.TPL["vposter"] = vposter; MB.TPL["vhook2"] = vhook2; MB.TPL["vsub"] = vsub
    top_, punch_, bot_ = HOOK_PARTS[sid]; sub_t, sub_d = sub_window()
    spec = [dict(id=f"v{sid}h2", type="vhook2", dur=round(P_["hook_end"], 3), top=top_, punch=punch_, bot=bot_), dict(id=f"v{sid}sub", type="vsub", dur=round(sub_d, 3))]
    for i, s in enumerate(SH):
        if s["kind"] == "word": w = P_["words"][s["word"]]; spec.append(dict(id=f"v{sid}w{s['word']}", type="vposter", dur=round((s["f1"] - s["f0"]) / FPS, 3), at=round(w["at"] - s["f0"] / FPS, 3), word=w["word"], kicker=w.get("kicker"), sub=w.get("sub")))
    MB.build(spec); shutil.copy("dyn_cta/avatar.png", f"mg/v{sid}sub/avatar.png")
    for x in spec:
        if not os.path.exists(f"mg/{x['id']}.mov"): assert MB.render(x["id"]), x["id"]
def stage_words():
    import matte_tools as MT
    MT.W, MT.H = W, H
    for i, s in enumerate(SH):
        if s["kind"] != "word": continue
        n = s["f1"] - s["f0"]; base = base_piece(i); mg = f"mg/v{sid}w{s['word']}.mov"
        TG_ = json.load(open(D / "word_tags.json")) if (D / "word_tags.json").exists() else {}; al = MT.biref_alphas(str(base), n, 0, step=3, region=None, tag=TG_.get(f"{s['f0']}_{s['f1']}")); MT.composite(base, piece(i), n, back=mg, alphas=al, enc=(*x264("-c:v", "libx264", "-crf", "13", "-preset", "veryfast", "-pix_fmt", "yuv420p"),)); print("word", s["word"] if "word" in s else i, flush=True)
def wrap(t):
    toks = t.split(" "); plain = [re.sub(r"\{[^}]*\}", "", x) for x in toks]; total = len(" ".join(plain))
    if total <= 26 or len(toks) < 2: return t
    best, bd = 1, 99
    for k in range(1, len(toks)):
        a, b = len(" ".join(plain[:k])), len(" ".join(plain[k:])); d = abs(a - b) + (0 if a <= b + 6 else 3)
        if d < bd: bd, best = d, k
    return " ".join(toks[:best]) + "\\N" + " ".join(toks[best:])
def clean_cap(t): return re.sub(r' -(?=[a-z])', '-', t).lstrip('-').replace('seven-to', 'seven-to-')
def tc(t):
    cs = max(round(t * 100), 0); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100); return f"{h}:{m:02d}:{s:02d}.{cs:02d}"
def write_ass():
    head_ = "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: S,Public Sans,56,&H00E6FBFF,&H00E6FBFF,&H00000000,&H50000000,0,-1,0,0,100,100,1,0,1,0.8,2.8,8,0,0,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    L = []
    for p in SL.phrases(sid): L.append(f"Dialogue: 0,{tc(p['a'])},{tc(p['b'])},S,,0,0,0,,{{\\an8\\pos(540,1478)\\blur1.2\\alpha&HFF&\\t(0,90,\\blur0\\alpha&H00&)\\fad(0,80)}}{wrap(clean_cap(p['t']))}")
    open(D / "subs.ass", "w", encoding="utf8").write(head_ + "\n".join(L) + "\n")
def stage_final():
    write_ass(); T = N / FPS; OD = 4.0; TOT = T + OD   # Shorts outro v_outro_a is 4.0 s (Dan 2026-12-02)
    lst = D / "list.txt"; lst.write_text("".join(f"file '{os.path.abspath(piece(i))}'\n" for i in range(len(SH))))
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(D / "body.mp4")], check=True)
    # sound
    from shorts_sound import build
    build(sid, P_, T, TOT, D, MUSIC[sid])
    FD = "mg/fonts"; FILM = "noise=alls=5:allf=t,vignette=PI/7"
    out = D / "final.mp4"; hook = f"mg/v{sid}h2.mov"; sub_mov = f"mg/v{sid}sub.mov"; sub_t, _ = sub_window(); OUTRO = "/Users/aktorking/Downloads/danmejia-engine/edits/book-doc/gfx/out/v_outro_a.mp4"
    fc = f"[4:v]setpts=PTS-STARTPTS+{sub_t:.3f}/TB[su];[0:v][1:v]overlay=0:0:format=auto:eof_action=pass[h];[h][su]overlay=0:0:format=auto:eof_action=pass,{FILM},ass={D}/subs.ass:fontsdir={FD},fps=30,format=yuv420p,setsar=1,trim=end_frame={N},setpts=PTS-STARTPTS[b];[2:v]scale=1080:1920,fps=30,format=yuv420p,setsar=1[o];[b][o]concat=n=2:v=1:a=0[v]"
    subprocess.run([FF, "-v", "error", "-y", "-i", str(D / "body.mp4"), "-i", hook, "-i", OUTRO, "-i", str(D / "mix.wav"), "-i", sub_mov, "-filter_complex", fc, "-map", "[v]", "-map", "3:a", *x264("-c:v", "libx264", "-crf", "17", "-preset", "medium", short_final=True), "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(out)], check=True)
    print(sid, "final ok", flush=True)
if "base" in stages: stage_base(); print("base ok", flush=True)
if "mg" in stages: stage_mg(); print("mg ok", flush=True)
if "words" in stages: stage_words(); print("words ok", flush=True)
if "final" in stages: stage_final()
