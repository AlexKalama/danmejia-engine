"""Small shared helpers for g_missing / g_equation / g_nochange / g_fork / g_calendar / g_book / g_cta / g_bookcta.
Builds on kit.py (never changes it)."""
import sys, os, shutil; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from html import escape


def T(idn, html, x, y, w, size, cls="yu w", align="left", extra=""):
    """absolute text block; html is raw (already escaped / may contain spans)"""
    return (f'<div class="a {cls}" id="{idn}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;'
            f'text-align:{align};{extra}">{html}</div>')


def W(txt, cls="", pre="w"):
    """split into word spans (inline-block) for staggers; returns html.  Words keep a normal space between them."""
    out = []
    for i, wd in enumerate(txt.split(" ")):
        out.append(f'<span class="{pre} {cls}" style="display:inline-block">{escape(wd)}</span>')
    return " ".join(out)


def words_in(sel, t, st=.07, d=.55):
    return (f'tl.fromTo("{sel}",{{opacity:0,y:30,filter:"blur(12px)"}},'
            f'{{opacity:1,y:0,filter:"blur(0px)",duration:{d},ease:"expo.out",stagger:{st}}},{t:.3f});')


def gl(idn, x, y, s, op=0):
    return f'<div class="glow" id="{idn}" style="left:{x - s / 2:.0f}px;top:{y - s / 2:.0f}px;width:{s}px;height:{s}px;opacity:{op}"></div>'


def strk(idn, x, y, w, extra=""):
    """yellow strike bar (scaleX 0 until struck)"""
    return f'<div class="strike" id="{idn}" style="left:{x}px;top:{y}px;width:{w}px;transform:scaleX(0);{extra}"></div>'


def strike_js(idn, t, d=.38):
    return f'tl.fromTo("#{idn}",{{scaleX:0}},{{scaleX:1,duration:{d},ease:"expo.out"}},{t:.3f});'


def copy_asset(name, src, dst):
    p = os.path.join(HERE, name); os.makedirs(p, exist_ok=True)
    shutil.copyfile(src, os.path.join(p, dst))


def ambient(dur, cam=(1, 1.05)):
    """slow camera push + a drifting glow (#amb) behind everything"""
    return f'push("#cam",{dur:.3f},{cam[0]},{cam[1]});tl.fromTo("#amb",{{x:-120,y:40,opacity:.45}},{{x:140,y:-30,opacity:1,duration:{dur:.3f},ease:"sine.inOut"}},0);'


def amb_html(x=960, y=560, s=1300):
    return gl("amb", x, y, s)


def times(c, phrase, end=False):
    """start (or end) times of every word of phrase, found in order like c.at()"""
    import re
    n = len([x for x in phrase.split() if re.sub(r"[^a-z0-9$]", "", x.lower())])
    c.at(phrase); i = c.i - 1
    return [c.W[i + k][2 if end else 1] for k in range(n)]


def words_on(sel, ts, lead=.06, d=.55, y=30, blur=12):
    """each matched element lands on its own time (word i -> ts[i]); extra elements land with the last time"""
    arr = ",".join(f"{t - lead:.3f}" for t in ts)
    return (f'(()=>{{const E=document.querySelectorAll("{sel}"),T=[{arr}];E.forEach((e,i)=>tl.fromTo(e,{{opacity:0,y:{y},filter:"blur({blur}px)"}},'
            f'{{opacity:1,y:0,filter:"blur(0px)",duration:{d},ease:"expo.out"}},T[Math.min(i,T.length-1)]))}})();')
