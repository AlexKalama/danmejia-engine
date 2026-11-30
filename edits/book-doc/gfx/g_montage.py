"""Hook montage text (alpha overlay, 1080p, scaled to 4K in the intro build). Dan's montage rules: every spoken word captioned,
centred lower-middle, YU-Helvetica white with BodoniH yellow emphasis, very tight tracking; plus one giant Archivo print word
per line landing on its spoken word. Word times come from the edited VO (timeline.json) shifted to montage time."""
import sys, json, re, os
sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *
from html import escape
from g_text import JS_TX
HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "..", "timeline.json")))["words"]
n = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
# (snippet start in VO, montage start, chunks [(words, emphasis words)], giant (text, sync word))
SEG = [
    (643.31, 0.30, ["you are basically asking", "three months", "of your life", "to disappear faster."], {"three", "months", "disappear", "faster"}, ("THREE MONTHS", "three")),
    (593.00, 5.30, ["Maybe there was a time", "you prayed", "for the relationship", "you now barely notice."], {"prayed", "barely", "notice"}, ("BARELY NOTICE", "barely")),
    (109.59, 10.40, ["could we spend", "our entire lives", "chasing something", "that our minds", "are simply going to", "normalize", "anyway?"], {"entire", "lives", "chasing", "normalize"}, ("NORMALIZE", "normalize")),
]
DUR = 17.0
ENDS = [5.0, 10.1, DUR]          # segment cuts (sunset flashes at 5.0 / 10.1, welcome clip at 17.0)


def words_from(t0):
    i = next(k for k, w in enumerate(W) if abs(w["s"] - t0) < .02)
    return W[i:]


def build(name="montage"):
    body, js = [], []
    wi = 0
    for si, (v0, m0, chunks, emph, giant) in enumerate(SEG):
        ws = words_from(v0); k = 0; seg_end = ENDS[si]
        times = []
        for ci, ch in enumerate(chunks):
            toks = ch.split(); row = []
            for t in toks:
                w = ws[k]; assert n(w["w"]) == n(t), (w["w"], t); k += 1
                row.append((t, w["s"] - v0 + m0, w["e"] - v0 + m0))
            times.append(row)
        # giant print word: lands on its spoken word, holds to the segment cut
        gw = next(t for row in times for t in row if n(t[0]) == giant[1])
        gid = f"g{si}"
        body.append(f'<div class="a cx" id="{gid}" style="top:300px;opacity:0;filter:drop-shadow(0 12px 30px rgba(0,0,0,.55))">'
                    f'<span class="ar tx" style="font-size:{200 if len(giant[0]) <= 11 else 150}px;white-space:nowrap">{escape(giant[0])}</span></div>')
        js.append(f'land("#{gid}",{gw[1] - .04:.3f},.55);')
        js.append(f'tl.to("#{gid}",{{opacity:0,filter:"blur(18px)",scale:1.06,duration:.22,ease:"power2.in"}},{seg_end - .24:.3f});')
        # captions: one chunk on screen at a time, each word rising in on its own spoken word
        for ci, row in enumerate(times):
            cid = f"c{wi}"; wi += 1
            spans_ = []
            for j, (t, s, e) in enumerate(row):
                em = n(t) in emph
                cls = "bh y" if em else "yu w"
                fs = 92 if em else 74
                spans_.append(f'<span id="{cid}_{j}" class="{cls}" style="display:inline-block;font-size:{fs}px;margin:0 .14em;opacity:0;'
                              f'text-shadow:0 6px 22px rgba(0,0,0,.6)">{escape(t)}</span>')
            body.append(f'<div class="a cx" id="{cid}" style="top:770px;white-space:nowrap">{"".join(spans_)}</div>')
            for j, (t, s, e) in enumerate(row):
                js.append(f'tl.fromTo("#{cid}_{j}",{{opacity:0,y:26,filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.32,ease:"expo.out"}},{max(s - .03, 0):.3f});')
            nxt = times[ci + 1][0][1] if ci + 1 < len(times) else seg_end
            js.append(f'tl.to("#{cid}",{{opacity:0,y:-14,filter:"blur(10px)",duration:.16,ease:"power2.in"}},{nxt - .17:.3f});')
    write(name, "".join(body), JS_TX + "\n".join(js), DUR, alpha=True)


if __name__ == "__main__":
    build(); render("montage"); print(stills("montage"))
