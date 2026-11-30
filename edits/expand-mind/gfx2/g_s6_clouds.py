"""PORTRAIT (9:16) explainer for Short s6 (Luang Pi Peem), cue "s6_clouds":
"because of greedy, because of anger, because of delusion, that"
Continues s6_radiant: the SAME luminous circle (position, size, style and camera scale of its last frame: full rays,
crystal white-gold light, the seated figure with its lit heart) is slowly covered:
  BECAUSE OF (tracked label, top) lands on "because of";
  three dark grey smoke clouds (soft volumes that slowly churn, a faint silver rim from the light behind them) drift in over the circle one by one, each with its label landing on its word, a hairline tying it to the cloud:
  GREED (from the left, on "greedy"), ANGER (from the right, on "anger"), DELUSION (from the lower left, on "delusion");
  with each cloud the light behind dims; by the end only a faint glow and the line-art ring are left.
Layout in the safe box x 64-888 / y 288-1600 (centre x 476); GFX_SAFE_CENTER scales it to x 192-888.
Run: cd gfx2 && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 PATH=$HOME/.local/bin:$PATH /Users/aktorking/.ai-video-editor/venv/bin/python g_s6_clouds.py"""
import sys, json, random, math; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *
from g_s6_radiant import CX, CY, R, L, WD, CAM_END, SH, mind_js, cvs, figure, box, sp, pdust

RAD_DUR = 12.5                                     # s6_radiant length (ray turn continues from its last frame)
# clouds: target centre, size (w, h), start offset, label (text, x, y, align), leader end on the cloud
CLOUDS = [dict(tx=420, ty=664, w=360, h=150, sx=-170, sy=-10, txt="GREED", lx=234, ly=610, al="right", ex=280, ey=640, seed=3),
          dict(tx=528, ty=790, w=360, h=150, sx=170, sy=-10, txt="ANGER", lx=720, ly=756, al="left", ex=684, ey=780, seed=8),
          dict(tx=468, ty=904, w=390, h=150, sx=-150, sy=60, txt="DELUSION", lx=290, ly=992, al="right", ex=322, ey=950, seed=13)]


def puffs(seed, w, h):
    """smoke puffs [dx, dy, r, phase, orbit] about the cloud centre: a dense core of large puffs and an irregular rim of small ones,
    rounder and fuller on top, a flatter base"""
    r = random.Random(seed); out = []
    for _ in range(14):
        out.append([r.uniform(-.3, .3) * w, r.uniform(-.22, .08) * h, r.uniform(40, 60), r.uniform(0, 6.283), r.uniform(3, 7)])
    for _ in range(44):
        th = r.uniform(0, 6.283); top = math.sin(th) < 0
        ex, ey = math.cos(th) * w * .44, math.sin(th) * h * (.5 if top else .28)
        rr = r.uniform(20, 38) * (1.15 if top else .8) * (1 - .35 * abs(math.cos(th)))
        out.append([ex + r.uniform(-14, 14), ey + r.uniform(-10, 10), rr, r.uniform(0, 6.283), r.uniform(3, 8)])
    return [[round(v, 2) for v in q] for q in out]


JSR = r"""
const DUR=__DUR__,RD=__RD__,CL=__CL__,TB=__TB__,TB2=__TB2__,TB3=__TB3__;
const cC=cv("cC");
const arrive=(t,k)=>{const c=CL[k];return io(cl((t-c.t0)/c.td,0,1))};
function render(t){
  const cov=CL.map((c,k)=>ss(c.t0+.25,c.t0+c.td+.15,t));
  const lum=1-.27*cov[0]-.27*cov[1]-.28*cov[2];
  const S={a:1,dr:1,bl:1-.35*(1-lum),cry:1,lum:lum,k:.25*kick(t,0,1.8)+.12*kick(t,TB,2.4),hz:0,hp:1,rt:(RD+t)*.07,rip:[]};
  mind(t,S);
  // ---- the clouds (soft layer)
  wipeC(cC);
  CL.forEach((c,k)=>{const p=arrive(t,k),al=ss(c.t0-.05,c.t0+.75,t);if(al<.005)return;
    const dx=c.sx*(1-p)+7*Math.sin(t*.55+k*2),dy=c.sy*(1-p)+4*Math.sin(t*.7+k),X=c.tx+dx,Yc=c.ty+dy;
    const P=c.P.map(q=>[X+q[0]+q[4]*Math.cos(t*.6+q[3]),Yc+q[1]+q[4]*Math.sin(t*.5+q[3]),q[2]*(1+.04*Math.sin(t*.8+q[3]))]);
    // body: dark grey smoke volume (soft edges, dense core)
    for(const q of P){const g=cC.createRadialGradient(q[0],q[1],0,q[0],q[1],q[2]*1.2);g.addColorStop(0,`rgba(38,40,45,${.9*al})`);
      g.addColorStop(.55,`rgba(40,42,47,${.62*al})`);g.addColorStop(1,"rgba(40,42,47,0)");cC.fillStyle=g;cC.beginPath();cC.arc(q[0],q[1],q[2]*1.2,0,6.2832);cC.fill()}
    // volume: lighter grey crowns on the upper puffs, a darker base; slow eddies churn inside
    for(const q of P){if(q[1]>Yc-c.h*.05)continue;const hx=q[0]-q[2]*.15,hy=q[1]-q[2]*.35;glow(cC,hx,hy,q[2]*.8,"112,116,126",.10*al)}
    for(let e=0;e<3;e++){const ex=X+c.w*.28*Math.sin(t*.45+e*2.1+k),ey=Yc-c.h*.1+c.h*.12*Math.cos(t*.38+e*1.7);glow(cC,ex,ey,c.h*.5,"86,90,98",.10*al)}
    glow(cC,X,Yc+c.h*.2,c.w*.42,"10,10,12",.45*al);
    // faint silver edge where the smoke faces the light behind it
    cC.save();cC.globalCompositeOperation="lighter";
    for(const q of P){const vx=CX-q[0],vy=CY-q[1],d=Math.hypot(vx,vy)||1,rx=q[0]+vx/d*q[2]*.7,ry=q[1]+vy/d*q[2]*.7;
      glow(cC,rx,ry,q[2]*.55,"214,206,180",.035*al*(.35+.65*lum))}
    cC.restore();
    });
}
const st={t:0};tl.to(st,{t:DUR,duration:DUR,ease:"none",onUpdate:()=>render(st.t)},0);render(0);
"""


def build(name="s6_clouds", cue="s6_clouds"):
    c = Cue(cue); dur = c.dur
    b1 = times(c, "because of")                                # BECAUSE OF (label)
    t_gr = c.at("greedy")
    b2 = times(c, "because of"); t_an = c.at("anger")
    b3 = times(c, "because of"); t_de = c.at("delusion")
    words = [t_gr, t_an, t_de]
    # each cloud starts drifting in ~0.85 s before its word and settles ~0.15 s after it
    starts = [0.0, b2[0] - .45, b3[0] - .05]
    cl = []
    for k, cd in enumerate(CLOUDS):
        t0 = starts[k]; td = words[k] + .15 - t0
        cl.append(dict(tx=cd["tx"], ty=cd["ty"], w=cd["w"], h=cd["h"], sx=cd["sx"], sy=cd["sy"], t0=round(t0, 3), td=round(td, 3),
                       P=puffs(cd["seed"], cd["w"], cd["h"])))
    js = mind_js() + JSR
    for k, v in dict(DUR=f"{dur:.3f}", RD=RAD_DUR, CL=json.dumps(cl), TB=f"{b1[0]:.3f}", TB2=f"{b2[0]:.3f}", TB3=f"{b3[0]:.3f}").items():
        js = js.replace(f"__{k}__", str(v))

    labs = []
    for k, cd in enumerate(CLOUDS):
        w = 300
        left = cd["lx"] - w if cd["al"] == "right" else cd["lx"]
        labs.append(f'<div class="a yu w" id="t{k}" style="left:{left}px;top:{cd["ly"]}px;width:{w}px;font-size:42px;line-height:1;'
                    f'text-align:{cd["al"]};white-space:nowrap;{SH}">{escape(cd["txt"])}</div>')
        # hairline leader from the label to the cloud edge, a small dot on the cloud
        x0 = cd["lx"] + (-12 if cd["al"] == "left" else 12)
        y0 = cd["ly"] + (8 if cd["ly"] > cd["ey"] + 20 else 21)
        labs.append(f'<svg class="a" id="ld{k}" viewBox="0 0 1080 1920" style="left:0;top:0;width:1080px;height:1920px">'
                    f'<path class="ln d" pathLength="1" d="M{x0} {y0} L{cd["ex"]} {cd["ey"]}" stroke="rgba(236,234,226,.7)" stroke-width="1.6" '
                    f'style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
                    f'<circle class="dt" cx="{cd["ex"]}" cy="{cd["ey"]}" r="4" fill="{Y}" style="filter:drop-shadow(0 0 5px rgba(255,227,0,.8))"/></svg>')

    body = [amb_html(CX, CY + 60, 1500),
            pdust("far", 11, 150, 2.6, .32, .8, 2.2),
            cvs("cS"), cvs("cN"), figure(drawn=True), cvs("cP"),
            f'<div class="fs" id="soft" style="filter:blur(3.5px)">{cvs("cC")}</div>',
            box("lab", 318, W("BECAUSE OF", "", "lw"), f"font-size:30px;line-height:1;color:{Y};{SH}", "mm"),
            f'<div class="rule" id="lr" style="left:{CX - 60}px;top:364px;width:120px;transform-origin:50% 50%"></div>',
            *labs,
            pdust("near", 37, 16, 3.5, .45, 2.5, 4.5)]
    body = f'<div class="fs" id="pcam" style="transform-origin:{CX}px {CY}px">{"".join(body)}</div>'

    jsl = [js, f'tl.fromTo("#pcam",{{scale:{CAM_END}}},{{scale:{CAM_END + .02:.3f},duration:{dur:.2f},ease:"sine.inOut"}},0);', ambient(dur, (1, 1)),
           f'tl.fromTo("#far",{{x:-30,y:-16}},{{x:-42,y:-22,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#near",{{x:-120,y:-40}},{{x:-160,y:-52,duration:{dur:.2f},ease:"none"}},0);',
           # the figure keeps its warm white glow from s6_radiant, then fades behind the clouds
           'tl.set("#fig",{filter:"drop-shadow(0 0 9px rgba(255,214,90,.7))"},0);tl.set("#fig .wl",{stroke:"#FFFFFF"},0);',
           f'tl.to("#fig",{{opacity:.45,duration:{dur - .6:.2f},ease:"sine.in"}},.3);',
           words_on("#lab .lw", b1, .05, .5, 18, 10),
           f'tl.fromTo("#lr",{{scaleX:0}},{{scaleX:1,duration:.6,ease:"expo.out"}},{b1[1]:.3f});',
           ]
    for k, tw in enumerate(words):
        jsl += [words_on(f"#t{k}", [tw], .06, .55, 22, 12),
                f'draw("#ld{k} .d",{tw - .02:.3f},.45,"expo.out");',
                f'tl.fromTo("#ld{k} .dt",{{opacity:0,scale:0,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,duration:.4,ease:"back.out(2)"}},{tw + .2:.3f});']
        if k > 0:   # the top label re-lights on each "because of"
            bb = (b2, b3)[k - 1]
            jsl.append(f'tl.to("#lab",{{scale:1.06,duration:.15,ease:"power2.out",transformOrigin:"50% 50%"}},{bb[0]:.3f});'
                       f'tl.to("#lab",{{scale:1,duration:.45,ease:"expo.out"}},{bb[0] + .15:.3f});')
    write(name, body, "\n".join(x for x in jsl if x), dur)
    print("clouds", [(d["t0"], d["td"]) for d in cl], "words", words, "dur", dur)


if __name__ == "__main__":
    assert PORTRAIT and SAFE_CENTER, "run with GFX_PORTRAIT=1 GFX_SAFE_CENTER=1"
    build(); render("s6_clouds"); print(stills("s6_clouds", 8))
