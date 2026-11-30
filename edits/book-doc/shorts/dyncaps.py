"""dyncaps.py: Dan's approved civilian dynamic text for Shorts (ported from the Shanghai sb.py caps stage, Dan 2026-11-18 night),
re-centred on the social safe column x 540 (2026-11-20). make(words, EMPH, BASE, OUT, UNITS, hide) -> ASS.
words = [{"w","s","e"}] in Short time; hide = [(t0,t1)] where captions stay off (the film's text overlays say the same words)."""
import re, subprocess, json, numpy as np
FF = "/Users/aktorking/.local/bin/ffmpeg"; FONTS = "/Users/aktorking/Downloads/danmejia-engine/library/fonts"; FPS = 30
def ass_time(t): t = max(t, 0); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
def make(words, EMPH, BASE, OUT, UNITS, hide=(), plan=None):
    words = [w for w in words if not any(a - .05 <= (w["s"] + w["e"]) / 2 < b + .05 for a, b in hide)]
    from PIL import ImageFont
    # v4 (Dan 2026-11-18 night): back to the first S1 sample he called "beautiful letters", with only his notes applied:
    # a touch lighter (no synthetic bold) and tighter, smaller than the 106 px try (it spanned edge to edge), Bodoni-H taller,
    # lines squeezed closer, whole short phrases (max 3 words) appearing on their spoken time (not word by word), one fixed position,
    # effects centred on the measured line width (libass renders ~0.95 x the PIL estimate at these settings).
    WS, WSX, WSP = 88, 94, -5
    YS, YSY, YSP = 138, 112, -8          # Dan: every Bodoni-H the SAME size, always (no per-phrase scaling)
    SAFE = 690                           # social-safe centre column (like / comment buttons, other screens): text never wider
    Y1 = 1215; Y2 = Y1 + 49            # Dan: the lines almost touch (yellow ink starts 4 px under the white baseline)
    Y2B = Y1 + 54; YL2 = Y1 + 62; YSTACK = 97     # Bodoni italic second line / second white line / stacked Bodoni-H line step
    fYU = ImageFont.truetype(f"{FONTS}/YUHelveticaBold.ttf", WS); fBH = ImageFont.truetype(f"{FONTS}/BodoniHBoldItalic.ttf", YS); fB72 = ImageFont.truetype(f"{FONTS}/Bodoni72BookItalic.ttf", 110)
    def w_b72(t): return .97 * (fB72.getlength(t) - 3 * (len(t) - 1))
    def w_white(t): return .95 * (fYU.getlength(t) * WSX / 100 + WSP * (len(t) - 1))
    def w_yel(t): return .97 * (fBH.getlength(t) + YSP * (len(t) - 1))
    INLK = {"shanghai", "china", "alipay", "amap", "amaps", "didi", "uber", "pudong", "bund", "yuan", "dallas", "miami", "google", "maps", "meituan", "chinese", "american", "grab", "yuyuan", "garden", "sightseeing", "tunnel", "oriental", "pearl", "tower", "kfc", "wechat"}
    EM = sorted({e.lower() for e in EMPH}, key=lambda s: -len(s.split()))
    core = lambda t: re.sub(r"[^a-z0-9\- ]", "", t.lower())
    U = []; cur = []; i = 0
    while i < len(words):
        w = words[i]; hit = None
        for e_ in EM:
            n_ = len(e_.split()); seq = " ".join(core(x["w"]) for x in words[i:i + n_])
            if seq == e_: hit = n_; break
        if hit:
            if len(cur) > 2 or (cur and w_white(" ".join(x["w"] for x in cur)) > SAFE): U.append(dict(line=cur, em=[])); cur = []
            U.append(dict(line=cur, em=words[i:i + hit])); cur = []; i += hit; continue
        newsent = bool(cur) and w["w"][:1].isupper() and re.sub(r"[^A-Za-z']", "", w["w"]) not in ("I", "I'm", "I'll", "I've", "I'd") \
                  and re.sub(r"[^a-z]", "", w["w"].lower()) not in INLK                  # a capitalised word starts a new sentence: never in the same phrase
        if cur and (newsent or w["s"] - cur[-1]["e"] > .25 or len(cur) >= 4 or w_white(" ".join(x["w"] for x in cur + [w])) > 2 * SAFE - 40): U.append(dict(line=cur, em=[])); cur = []
        cur.append(w); i += 1
        if re.search(r"[.?!…]$", w["w"]) or (re.search(r",$", w["w"]) and len(cur) >= 2): U.append(dict(line=cur, em=[])); cur = []
    if cur: U.append(dict(line=cur, em=[]))
    m_ = []                                  # a lone word joins the unit before only inside the same sentence
    for u in U:
        if m_ and not u["em"] and not m_[-1]["em"] and len(u["line"]) == 1 and len(m_[-1]["line"]) < 3 and not re.search(r"[.?!]$", m_[-1]["line"][-1]["w"]) \
           and u["line"][0]["s"] - m_[-1]["line"][-1]["e"] < .25 and w_white(" ".join(x["w"] for x in m_[-1]["line"] + u["line"])) <= 700: m_[-1]["line"] += u["line"]
        else: m_.append(u)
    FN = {"i", "a", "an", "the", "to", "and", "of", "that", "so", "but", "you", "in", "is", "at", "for", "with", "through", "into", "your", "my", "we", "it"}
    for q in range(len(m_) - 1):          # a phrase never ends on a small connecting word: it moves to the start of the next phrase
        u_, v_ = m_[q], m_[q + 1]
        while (not u_["em"]) and len(u_["line"]) > 1 and re.sub(r"[^a-z]", "", u_["line"][-1]["w"].lower()) in FN and not re.search(r"[.?!,]$", u_["line"][-1]["w"]) \
              and len(v_["line"]) < 4 and (v_["line"] + v_["em"])[0]["s"] - u_["line"][-1]["e"] < .45:
            v_["line"].insert(0, u_["line"].pop())
    m_ = [u_ for u_ in m_ if u_["line"] or u_["em"]]
    U = m_
    if plan:                                   # Dan 2026-11-22: hand-set sense units ("I need more" on one line); text must match the words exactly
        U = []; i = 0
        for ph in plan:
            em_txt = None
            if "*" in ph: pre, em_txt = ph.split("*")[0], ph.split("*")[1]
            else: pre = ph
            cut = None
            if " / " in pre: cut = len(pre.split(" / ")[0].split())
            ln = pre.replace(" / ", " ").split(); ne = len(em_txt.split()) if em_txt else 0
            seg = words[i:i + len(ln) + ne]
            want = [core(x) for x in ln + (em_txt.split() if em_txt else [])]; got = [core(x["w"]) for x in seg]
            if want != got: raise SystemExit(f"caption plan mismatch at {ph!r}: words are {[x['w'] for x in seg]}")
            U.append(dict(line=seg[:len(ln)], em=seg[len(ln):], cut=cut)); i += len(ln) + ne
        if i != len(words): raise SystemExit(f"caption plan covers {i} of {len(words)} words; next: {[x['w'] for x in words[i:i + 6]]}")
    json.dump(U, open(UNITS, "w"), indent=0)
    hdr = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           f"Style: W,YU-Helvetica,{WS},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,{WSX},100,{WSP},0,1,0,0,8,0,0,0,1\n"
           f"Style: Y,BodoniH,{YS},&H0000FCFC,&H0000FCFC,&H00000000,&H2E001C1E,-1,-1,0,0,100,{YSY},{YSP},0,1,0,0,8,0,0,0,1\n"
           "Style: B,Bodoni 72,110,&H0000FCFC,&H0000FCFC,&H00000000,&H00000000,0,-1,0,0,100,108,-3,0,1,0,0,8,0,0,0,1\n"
           "Style: D,Arial,20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    ev = []
    def T(t): return ass_time(t)
    def ms(x): return int(round(x * 1000))
    def dlg(L, a, b, st, tags, text): ev.append(f"Dialogue: {L},{T(a)},{T(b)},{st},,0,0,0,,{{{tags}}}{text}")
    def rect(x, y, w, h): return f"m {x:.0f} {y:.0f} l {x + w:.0f} {y:.0f} l {x + w:.0f} {y + h:.0f} l {x:.0f} {y + h:.0f} "
    def draw(L, a, b, x0, y0, path, tags): dlg(L, a, b, "D", f"\\an7\\pos({x0:.0f},{y0:.0f})\\bord0\\shad0\\p1{tags}", path + "{\\p0}")
    _r = subprocess.run([FF, "-v", "error", "-i", BASE, "-vf", "scale=108:192,format=gray", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    BL = np.frombuffer(_r, np.uint8).reshape(-1, 192, 108)
    def bright(t0_, t1_):
        ks = range(max(int(t0_ * FPS), 0), min(int(t1_ * FPS) + 1, len(BL)), 3)
        vals = [BL[k][119:140, 20:88].astype(np.float32) for k in ks] or [np.zeros((1, 1))]
        return max(float(v.mean()) for v in vals), max(float((v > 190).mean()) for v in vals)
    YEL = "&H00E3FF&"; used = {}; nback = 0
    IN1 = ["rise", "scan", "rise", "blurzoom", "rise", "rise", "scan", "rise", "blurzoom", "rise"]
    IN2 = ["glow", "frame", "typed", "glow", "frame", "glow", "typed"]
    sent_start = True; j = -1
    for k, u in enumerate(U):
        ws = u["line"] + u["em"]; s = ws[0]["s"] - .05; nxt = U[k + 1] if k + 1 < len(U) else None
        e = ((nxt["line"] + nxt["em"])[0]["s"] - .05) if nxt else ws[-1]["e"] + .5
        e = min(e, ws[-1]["e"] + .8); e = max(e, ws[-1]["e"] + .1, s + .3)
        if nxt: e = min(e, (nxt["line"] + nxt["em"])[0]["s"] - .07)      # one phrase at a time: it is gone before the next appears
        D_ = e - s
        l1 = " ".join(x["w"] for x in u["line"]).replace("’", "'"); l2 = " ".join(x["w"] for x in u["em"]).strip(" ,.").replace("’", "'")
        if sent_start: l1 = l1[:1].upper() + l1[1:] if l1 else l1; l2 = l2[:1].upper() + l2[1:] if (l2 and not l1) else l2
        sent_start = bool(re.search(r"[.?!]$", ws[-1]["w"]))
        l1 = re.sub(r"[.,]$", "", l1)
        if u["em"]: j += 1
        out_mark = bool(l2) and j % 4 == 1 and D_ > 1.2
        out_blur = (not out_mark) and k % 3 == 2 and D_ > .8
        bm, bh = bright(s, e)
        if bm > 135 or bh > .22:                 # a soft, low glow behind the words only where the picture is bright
            wmax = min(800, max(w_white(l1) if l1 else 0, w_yel(l2) if l2 else 0))
            dlg(0, s, e, "D", f"\\an7\\pos({540 - wmax / 2 - 20:.0f},{Y1 + 4:.0f})\\bord0\\shad0\\1c&H000000&\\1a&HA8&\\blur40\\fad(160,110)\\p1",
                rect(0, 0, wmax + 40, (150 if l2 else 80)) + "{\\p0}"); nback += 1
        fast = D_ < .7 or (nxt is not None and (nxt["line"] + nxt["em"])[0]["s"] - ws[-1]["e"] < .2)
        if fast: out_mark = out_blur = False                  # fast speech: the phrase just cuts to the next one (no out animation)
        INL = {"shanghai", "china", "alipay", "amap", "didi", "uber", "pudong", "bund", "yuan", "dallas", "miami", "ancestors", "planet", "witchcraft"}
        def inline(t):                                   # Dan's inline keyword: a word in the white line turned yellow
            return " ".join(("{\\c&H00FCFC&}" + x + "{\\c&HFFFFFF&}") if re.sub(r"[^a-z]", "", x.lower()) in INL or re.match(r"^\$?\d", x) else x for x in t.split(" "))
        two = None
        if l1 and not l2 and len(u["line"]) >= 2 and (u.get("cut") or (not plan and (w_white(l1) > SAFE or (len(u["line"]) >= 4 and w_white(l1) > 560)))):     # two tight lines, same size
            cut_ = u.get("cut") or len(u["line"]) // 2; two = (" ".join(x["w"] for x in u["line"][:cut_]), re.sub(r"[.,]$", "", " ".join(x["w"] for x in u["line"][cut_:])))
        if two:
            nt = used.get("two", 0); yel2 = nt % 2 == 1          # Dan: the second line often in yellow Bodoni italic, not white every time
            for li, (txt, yy, mul) in enumerate(((two[0], Y1, 1.0), (two[1], YL2, 1.0))):
                st_ = s if li == 0 else max(s, u["line"][cut_]["s"] - .05)
                if li == 1 and yel2 and w_b72(txt) <= SAFE:
                    tg = "\\an8"
                    yb_ = Y2B
                    dlg(1, st_, e, "B", f"{tg}\\pos(542,{yb_ + 3})\\1c&H001412&\\1a&H62&\\blur5\\fad(120,60)", txt)
                    dlg(2, st_, e, "B", f"{tg}\\move(540,{yb_ + 22},540,{yb_},0,260)\\blur14\\t(0,260,\\blur0)\\fad(100,60)", txt)
                    continue
                tg = "\\an8"
                dlg(2, st_, e, "W", f"{tg}\\move(540,{yy + 12},540,{yy},0,200)\\blur6\\t(0,200,\\blur0)\\fad(90,0)", inline(txt))
            used["two"] = nt + 1; used["two_bodoni"] = used.get("two_bodoni", 0) + int(yel2); l1 = ""
        if l1:
            sc = 1.0; w1 = w_white(l1); tag = "\\an8"
            mode = IN1[k % len(IN1)] if D_ > .7 else "rise"; used[mode] = used.get(mode, 0) + 1
            fo = "\\t({},{},\\blur12\\alpha&HFF&)".format(ms(D_ - .24), ms(D_)) if out_blur else ""
            if mode == "blurzoom": ent = f"\\pos(540,{Y1})\\fscx{WSX * 1.1:.0f}\\fscy110\\blur14\\alpha&HFF&\\t(0,320,0.6,\\fscx{WSX}\\fscy100\\blur0\\alpha&H00&)"
            else: ent = f"\\move(540,{Y1 + 14},540,{Y1},0,220)\\blur6\\t(0,220,\\blur0)\\fad(90,0)"
            clip = ""
            if mode == "scan":                  # sci-fi: smoked box + corner ticks centred on the measured line, wiping in with the words
                x0, x1 = 540 - w1 / 2 - 24, 540 + w1 / 2 + 24; by0, by1 = Y1 - 8, Y1 + 86
                clip = f"\\clip({x0:.0f},0,{x0:.0f},1920)\\t(0,260,\\clip({x0:.0f},0,{x1:.0f},1920))"
                draw(5, s, min(e, s + .5), x0, by0, rect(0, 0, x1 - x0, by1 - by0), f"\\1c&H1A1A1A&\\1a&H5A&{clip}\\t(280,480,\\1a&HFF&)")
                tk = ""; Lk, th, Wb, Hb = 20, 3, x1 - x0, by1 - by0
                for cx, cy, dx, dy in ((0, 0, 1, 1), (Wb, 0, -1, 1), (0, Hb, 1, -1), (Wb, Hb, -1, -1)):
                    tk += rect(cx if dx > 0 else cx - Lk, cy if dy > 0 else cy - th, Lk, th) + rect(cx if dx > 0 else cx - th, cy if dy > 0 else cy - Lk, th, Lk)
                draw(6, s, min(e, s + .95), x0, by0, tk, f"\\1c&HFFFFFF&\\clip({x0 - 4:.0f},0,{x0 - 4:.0f},1920)\\t(0,260,\\clip({x0 - 4:.0f},0,{x1 + 4:.0f},1920))\\t(780,950,\\1a&HFF&)")
                ent = f"\\pos(540,{Y1})"
            fd = "" if mode == "blurzoom" else "\\fad(90,0)" if mode == "scan" else ""
            dlg(2, s, e, "W", f"{tag}{ent}{clip}{fd}{fo}", inline(l1))
        if l2:
            sc = 1.0; tag = "\\an8"; y2 = Y2 if l1 else Y1 - 10
            EMST = "Y"
            if w_yel(l2) > SAFE:
                if w_b72(l2) <= SAFE and len(l2.split(" ")) != 2: EMST = "B"            # thinner Bodoni italic, its own fixed size
                elif " " in l2:                                                          # break into two lines, same size (two-word key phrases keep Bodoni-H)
                    ww_ = l2.split(" "); cut_ = min(range(1, len(ww_)), key=lambda c: abs(w_yel(" ".join(ww_[:c])) - w_yel(" ".join(ww_[c:]))))
                    l2 = " ".join(ww_[:cut_]) + "\\N" + " ".join(ww_[cut_:])
                    if max(w_yel(" ".join(ww_[:cut_])), w_yel(" ".join(ww_[cut_:]))) > SAFE: EMST = "B"
                else: EMST = "B"
            used["em_style_" + EMST] = used.get("em_style_" + EMST, 0) + 1
            w2 = max((w_yel if EMST == "Y" else w_b72)(x_) for x_ in l2.split("\\N"))
            t2 = max(u["em"][0]["s"] - .05, s); D2 = e - t2
            mode2 = IN2[j % len(IN2)] if D2 > .5 else "glow"; used["em_" + mode2] = used.get("em_" + mode2, 0) + 1
            stack = "\\N" in l2
            if stack: mode2 = "glow"; out_mark = False                          # stacked Bodoni-H: two tight lines, simple rise
            if EMST == "B" and l1: y2 = Y2B
            hard = "\\4c&H001C1E&\\4a&H2E&\\xshad3\\yshad4"
            mk = "\\t({},{},\\alpha&HFF&)".format(ms(D2 - .12), ms(D2)) if out_mark else ("\\t({},{},\\blur12\\alpha&HFF&)".format(ms(D2 - .24), ms(D2)) if out_blur and D2 > .7 else "")
            x0, x1 = 540 - w2 / 2 - 22, 540 + w2 / 2 + 22; by0, by1 = y2 + 6, y2 + (YS * YSY / 100 if EMST == "Y" else 120) * (1 + l2.count("\\N")) * 1.0
            if mode2 == "typed":
                td = min(.6, max(.3, .045 * len(l2))); cl = f"\\clip({x0:.0f},0,{x0:.0f},1920)\\t(0,{ms(td)},\\clip({x0:.0f},0,{x1:.0f},1920))"
                dlg(4, t2, e, EMST, f"{tag}\\pos(540,{y2}){hard}{cl}\\fad(0,60){mk}", l2)
                draw(6, t2, t2 + td + .3, x0 + 16, y2 + 18, rect(0, 0, 4, by1 - by0 - 22),
                     f"\\1c&HFFFFFF&\\move({x0 + 16:.0f},{y2 + 18},{x1 - 16:.0f},{y2 + 18},0,{ms(td)})\\t({ms(td + .08)},{ms(td + .12)},\\1a&HFF&)\\t({ms(td + .2)},{ms(td + .24)},\\1a&H00&)")
            else:
                for li_, ln_ in enumerate(l2.split("\\N")):                      # stacked lines sit 6 px apart (measured ink), not the font's loose line gap
                    yy_ = y2 + li_ * YSTACK; tt_ = t2 + li_ * .08
                    dlg(3, tt_, min(e, tt_ + .4), EMST, f"{tag}\\move(540,{yy_ + 30},540,{yy_},0,260)\\1a&H40&\\blur20\\shad0\\t(0,260,\\blur10\\1a&HFF&)", ln_)
                    dlg(4, tt_, e, EMST, f"{tag}\\move(540,{yy_ + 30},540,{yy_},0,260){hard}\\blur16\\t(0,260,\\blur0)\\fad(100,60){mk}", ln_)
            if mode2 == "frame":
                Wb, Hb, th = x1 - x0, by1 - by0, 3; fr = rect(0, 0, Wb, th) + rect(0, Hb - th, Wb, th) + rect(0, 0, th, Hb) + rect(Wb - th, 0, th, Hb); cx = (x0 + x1) / 2
                draw(5, t2 + .12, e, x0, by0, fr, f"\\1c{YEL}\\clip({cx:.0f},0,{cx:.0f},1920)\\t(0,300,\\clip({x0 - 4:.0f},0,{x1 + 4:.0f},1920))\\blur.6\\fad(0,90){mk}")
            if out_mark:
                a_ = e - .32; cl = f"\\clip({x0:.0f},0,{x0:.0f},1920)\\t(0,180,\\clip({x0:.0f},0,{x1:.0f},1920))"
                draw(7, a_, e, x0, by0 + 4, rect(0, 0, x1 - x0, by1 - by0 - 8), f"\\1c{YEL}{cl}\\t(200,320,\\1a&HFF&)")
                dlg(8, a_, e, EMST, f"{tag}\\pos(540,{y2})\\1c&H101010&\\bord0\\shad0{cl}\\t(200,320,\\alpha&HFF&)", l2)
    open(OUT, "w").write(hdr + "\n".join(ev) + "\n")
    print("caption units", len(U), "emphasis", sum(1 for u in U if u["em"]), "effects", used, "backed", nback)

    return len(U)
