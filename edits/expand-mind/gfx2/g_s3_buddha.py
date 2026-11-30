"""PORTRAIT (9:16) explainer for Short s3 (Luang Pi Peem), cue "s3_buddha":
"In our Buddhism, we believe that everyone has a Buddha inside, okay. Everyone has your own Buddha inside,
 your own superpower, your own pure energy inside."
A calm, respectful abstract figure (no face, no statue):
  IN OUR BUDDHISM (small tracked label) + a faint dotted halo and a plinth line set the stage;
  on "everyone" a fine-line seated meditating figure (front view) draws stroke by stroke, both halves at once;
  on "a Buddha inside" a warm golden point ignites in the chest, A BUDDHA (YU white) / inside. (BH yellow) land;
  on "everyone has your own Buddha inside" the light unfolds into a soft lotus inside the chest, the headline
  becomes YOUR OWN BUDDHA, a warm glow fills the figure;
  on "your own superpower" concentric rings radiate out from the chest, YOUR OWN SUPERPOWER lands;
  on "your own pure energy inside" the whole figure fills with light particles from the heart outward and
  YOUR OWN PURE ENERGY joins; the outline warms. Everything keeps breathing to the end.
Layout in the safe box x 64-888 / y 288-1600 (centre x 476); GFX_SAFE_CENTER scales it to x 192-888.
Run: cd gfx2 && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 PATH=$HOME/.local/bin:$PATH /Users/aktorking/.ai-video-editor/venv/bin/python g_s3_buddha.py"""
import sys, json, random; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

CX, HY = 476, 712                                  # centre column, heart point
HALO = 320                                         # dotted halo radius about the heart (its bottom is the plinth)
PLY = HY + HALO                                    # plinth line y
OX, OY, CVW, CVH = 220, 100, 1400, 2400            # canvases cover the full frame after the safe-centre scale
L, WD = 64, 824

# ---- the figure (left half in layout px; the right half is its mirror about CX)
HEAD = (476, 496, 42, 52)                          # cx, cy, rx, ry
ARM = [("M", (462, 550)), ("L", (462, 574)), ("C", (440, 588), (394, 594), (374, 620)), ("C", (354, 648), (345, 716), (346, 786)),
       ("C", (347, 830), (370, 868), (416, 888)), ("C", (436, 897), (456, 902), (476, 903))]
INNER = [("M", (400, 664)), ("C", (403, 730), (405, 800), (414, 862))]
LEG = [("M", (370, 868)), ("C", (320, 884), (272, 910), (246, 940)), ("C", (222, 968), (226, 1000), (262, 1006)),
       ("C", (338, 1016), (420, 1016), (476, 1015))]
SHIN = [("M", (272, 992)), ("C", (350, 966), (436, 954), (512, 956)), ("C", (552, 957), (584, 964), (604, 974))]
SIL = [("M", (462, 540)), ("L", (462, 574)), ("C", (440, 588), (394, 594), (374, 620)), ("C", (354, 648), (345, 716), (346, 786)),
       ("C", (347, 822), (352, 848), (366, 866)), ("C", (320, 884), (272, 910), (246, 940)), ("C", (222, 968), (226, 1000), (262, 1006)),
       ("C", (338, 1016), (420, 1016), (476, 1015)), ("L", (476, 540)), ("Z",)]


def d(path, mir=False):
    out = []
    for seg in path:
        out.append(seg[0] + " ".join(f"{(2 * CX - x) if mir else x} {y}" for x, y in seg[1:]))
    return " ".join(out)


def head_d():
    cx, cy, rx, ry = HEAD
    return f"M{cx} {cy - ry} A{rx} {ry} 0 1 1 {cx} {cy + ry} A{rx} {ry} 0 1 1 {cx} {cy - ry}"


def pdust(idn, seed, n, blur, op, rmin, rmax):
    r = random.Random(seed)
    c = "".join(f'<circle cx="{r.uniform(-180, 1130):.0f}" cy="{r.uniform(-80, 2240):.0f}" r="{r.uniform(rmin, rmax):.1f}" '
                f'fill="{"#FFFFFF" if r.random() > .3 else Y}" opacity="{r.uniform(.25, 1) * op:.2f}"/>' for _ in range(n))
    return (f'<div class="fs" id="{idn}" style="filter:blur({blur}px)"><svg class="a" style="left:-180px;top:-80px;width:1310px;height:2320px" '
            f'viewBox="-180 -80 1310 2320">{c}</svg></div>')


JSR = r"""
const CX=__CX__,HY=__HY__,OX=__OX__,OY=__OY__,CVW=__CVW__,CVH=__CVH__,DUR=__DUR__,SILS=__SILS__,HEADP=__HEADP__;
const TH=__TH__,TIN1=__TIN1__,TL0=__TL0__,TL1=__TL1__,TIN2=__TIN2__,TS=__TS__,TE=__TE__,TIN3=__TIN3__;
const cv=id=>document.getElementById(id).getContext("2d");
const cS=cv("cS"),cI=cv("cI"),cN=cv("cN");
const wipeC=c=>{c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,CVW,CVH);c.setTransform(1,0,0,1,OX,OY)};
const cl=(x,a,b)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)};
const kick=(t,t0,k)=>t<t0?0:Math.exp(-(t-t0)*k);
function glow(c,x,y,r,col,a){if(a<=0.003||r<=0)return;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(1,`rgba(${col},0)`);
  c.fillStyle=g;c.beginPath();c.arc(x,y,r,0,6.2832);c.fill()}
function ring(c,x,y,r,col,a,w){if(a<=0.003||r<=0)return;c.strokeStyle=`rgba(${col},${a})`;c.lineWidth=w;c.beginPath();c.arc(x,y,r,0,6.2832);c.stroke()}
// ---- the figure's silhouette mask (soft edge) + particles sampled inside it (seeded, so every worker draws the same frame)
const mk=document.createElement("canvas");mk.width=CVW;mk.height=CVH;const m=mk.getContext("2d");m.setTransform(1,0,0,1,OX,OY);
m.filter="blur(5px)";m.fillStyle="#fff";for(const s of SILS)m.fill(new Path2D(s));m.fill(new Path2D(HEADP));m.filter="none";
const MD=m.getImageData(0,0,CVW,CVH).data,inside=(x,y)=>MD[((Math.round(y)+OY)*CVW+Math.round(x)+OX)*4+3]>200;
let sd=11;const rnd=()=>{sd|=0;sd=sd+0x6D2B79F5|0;let q=Math.imul(sd^sd>>>15,1|sd);q=q+Math.imul(q^q>>>7,61|q)^q;return((q^q>>>14)>>>0)/4294967296};
const PS=[];let tries=0;while(PS.length<340&&tries<20000){tries++;const x=226+rnd()*500,y=446+rnd()*574;if(!inside(x,y))continue;
  const dd=Math.hypot(x-CX,(y-HY)*1.1);PS.push({x,y,dd,r:.9+rnd()*2.1,ph:rnd()*6.28,sp:.5+rnd()*1.3,vy:6+rnd()*16,w:rnd()>.35})}
const DMAX=Math.max(...PS.map(p=>p.dd));
// lotus petals [angle deg from vertical, length]
const PET=[[0,124],[-24,110],[24,110],[-49,90],[49,90],[-72,60],[72,60]],LB=HY+56;
function petal(c,ang,len,w,a,fill){const an=ang*Math.PI/180,sx=Math.sin(an),cy=-Math.cos(an),px=Math.cos(an),py=Math.sin(an);
  const tx=CX+sx*len,ty=LB+cy*len,mx=CX+sx*len*.5,my=LB+cy*len*.5;
  c.beginPath();c.moveTo(CX,LB);c.quadraticCurveTo(mx+px*w,my+py*w,tx,ty);c.quadraticCurveTo(mx-px*w,my-py*w,CX,LB);
  if(fill){const g=c.createLinearGradient(CX,LB,tx,ty);g.addColorStop(0,`rgba(255,214,80,${.30*a})`);g.addColorStop(1,`rgba(255,236,150,${.04*a})`);c.fillStyle=g;c.fill()}
  c.strokeStyle=`rgba(255,227,0,${.9*a})`;c.lineWidth=2;c.stroke()}
function render(t){
  const br=1+.035*Math.sin(t*1.7),ign=ss(TH-.05,TH+.5,t),lo=ss(TL0,TL1,t),en=ss(TE,TE+1.4,t),fin=ss(TIN3-.1,TIN3+.7,t),sp=ss(TS-.1,TS+.5,t);
  const p1=kick(t,TH,2.2),p2=kick(t,TIN2,2.4),p3=kick(t,TIN3,2.0),pk=kick(t,TS,2.6);
  // ---- warm wash behind the figure
  wipeC(cS);
  glow(cS,CX,HY,560*br,"255,206,60",(.05*ign+.07*lo+.05*sp+.08*en)+.06*(p1+p2+p3));
  {const pre=ss(.02,1.4,t)*(1-.5*ign);glow(cS,CX+60*Math.sin(t*.9),HY-20+40*Math.cos(t*.7),(260+90*ss(0,3.2,t))*br,"255,214,90",.17*pre);}
  glow(cS,CX,HY+40,330*br,"255,232,140",.08*ign+.08*lo+.10*en);
  // ---- inner light, clipped to the figure: glow from the heart, a soft fill, the particles
  wipeC(cI);
  if(ign>.005){glow(cI,CX,HY,(150+170*lo+260*en)*br,"255,214,90",(.16*ign+.20*lo+.22*en+.10*fin)+.12*(p2+p3));
    if(en>.005){const g=cI.createLinearGradient(0,440,0,1020);g.addColorStop(0,`rgba(255,236,160,${.10*en+.06*fin})`);g.addColorStop(1,`rgba(255,206,60,${.16*en+.08*fin})`);
      cI.fillStyle=g;cI.fillRect(200,430,560,600)}
    if(t>TE-.2){cI.save();cI.globalCompositeOperation="lighter";
      for(const p of PS){const t0=TE-.1+1.15*p.dd/DMAX,a=ss(t0,t0+.5,t)*(.55+.45*Math.sin(t*p.sp*2.2+p.ph));if(a<.02)continue;
        const y=p.y-(t-t0)*p.vy,x=p.x+3*Math.sin(t*p.sp+p.ph);
        glow(cI,x,y,p.r*5,p.w?"255,236,170":"255,255,245",.30*a);cI.fillStyle=`rgba(255,${p.w?240:255},${p.w?190:250},${.95*a})`;cI.beginPath();cI.arc(x,y,p.r,0,6.2832);cI.fill()}
      cI.restore()}
    cI.save();cI.setTransform(1,0,0,1,0,0);cI.globalCompositeOperation="destination-in";cI.drawImage(mk,0,0);cI.restore()}
  // ---- crisp layer: lotus, heart point, radiating rings
  wipeC(cN);
  if(lo>.005){cN.save();cN.shadowColor="rgba(255,227,0,.7)";cN.shadowBlur=12;
    PET.forEach((q,i)=>{const g=ss(TL0+i*.22,TL0+i*.22+1.1,t);if(g<.005)return;const b=1+.03*Math.sin(t*1.6+i*.4);
      petal(cN,q[0]*(.55+.45*g),q[1]*(.35+.65*g)*b,q[1]*.27*g,g*(1-.25*en),true)});
    cN.restore()}
  if(t>TS-.05){for(let k=0;k<24;k++){const t0=TS+k*.82;if(t0>DUR-.5||t<t0)continue;const d=t-t0,r=26+d*230;
      ring(cN,CX,HY,r,"255,227,0",(k?.42:.62)*Math.exp(-d*1.15)*(1-ss(300,420,r)),k?1.6:2.2)}}
  if(ign>.005){const b=1+.09*Math.sin(t*2.2);
    glow(cN,CX,HY,(60+30*lo+30*en)*b,"255,227,0",(.45+.15*lo+.2*en)*ign+.3*(p1+p2+p3)+.25*pk);
    glow(cN,CX,HY,22*b,"255,250,225",.95*ign);
    cN.fillStyle=`rgba(255,255,255,${ign})`;cN.beginPath();cN.arc(CX,HY,6.5*(.5+.5*ign),0,6.2832);cN.fill();
    ring(cN,CX,HY,18*b,"255,240,190",.4*ign,1.3)}
  for(const [t0,a] of [[TH,.6],[TIN1,.35],[TIN2,.45],[TIN3,.5]]){if(t>t0-.03){const d=t-t0+.03;ring(cN,CX,HY,24+d*300,"255,227,0",a*Math.exp(-d*2.4),1.6)}}
}
const st={t:0};tl.to(st,{t:DUR,duration:DUR,ease:"none",onUpdate:()=>render(st.t)},0);render(0);
"""


def build(name="s3_buddha", cue="s3_buddha"):
    c = Cue(cue); dur = c.dur
    c0 = times(c, "in our buddhism")                         # IN OUR BUDDHISM
    t_ev1 = c.at("everyone")
    h1 = times(c, "a buddha inside")                         # A BUDDHA / inside.
    t_ev2 = c.at("everyone")
    h2 = times(c, "your own buddha inside")                  # YOUR OWN BUDDHA
    s1 = times(c, "your own superpower")                     # YOUR OWN SUPERPOWER
    e1 = times(c, "your own pure energy inside")             # YOUR OWN PURE ENERGY
    T = dict(TH=h1[1], TIN1=h1[2], TL0=t_ev2, TL1=h2[3], TIN2=h2[3], TS=s1[2], TE=e1[2], TIN3=e1[4])

    js = JSR
    sils = [d(SIL), d(SIL, True)]
    for k, v in dict(CX=CX, HY=HY, OX=OX, OY=OY, CVW=CVW, CVH=CVH, DUR=f"{dur:.3f}", SILS=json.dumps(sils), HEADP=json.dumps(head_d()),
                     **{k: f"{v:.3f}" for k, v in T.items()}).items():
        js = js.replace(f"__{k}__", str(v))

    cvs = lambda idn, extra="": (f'<canvas id="{idn}" width="{CVW}" height="{CVH}" class="a" '
                                 f'style="left:{-OX}px;top:{-OY}px;width:{CVW}px;height:{CVH}px;{extra}"></canvas>')
    sh = "text-shadow:0 4px 22px rgba(0,0,0,.65),0 1px 3px rgba(0,0,0,.6);"
    box = lambda idn, top, inner, extra="", cls="": (f'<div class="a {cls}" id="{idn}" style="left:{L}px;top:{top}px;width:{WD}px;'
                                                     f'text-align:center;white-space:nowrap;{extra}">{inner}</div>')
    sp = lambda t, cls, extra="": f'<span class="{cls}" style="display:inline-block;{extra}">{escape(t)}</span>'
    dash = "stroke-dasharray:1 1;stroke-dashoffset:1"
    pth = lambda cls, dd, col, sw, op=1: (f'<path class="ln {cls}" pathLength="1" d="{dd}" stroke="{col}" stroke-width="{sw}" opacity="{op}" style="{dash}"/>')
    WL, GL = "#F4F2EA", "#A9A69C"
    fig = ('<svg class="a" id="fig" viewBox="0 0 1080 1920" style="left:0;top:0;width:1080px;height:1920px;'
           'filter:drop-shadow(0 0 5px rgba(255,255,255,.28))">'
           + pth("fh wl", head_d(), WL, 2.6)
           + pth("fa wl", d(ARM), WL, 2.6) + pth("fa wl", d(ARM, True), WL, 2.6)
           + pth("fl wl", d(LEG), WL, 2.6) + pth("fl wl", d(LEG, True), WL, 2.6)
           + pth("fi gl", d(INNER), GL, 2, .8) + pth("fi gl", d(INNER, True), GL, 2, .8)
           + pth("fs gl", d(SHIN), GL, 2, .8) + pth("fs gl", d(SHIN, True), GL, 2, .8)
           + pth("fd gl", "M436 898 C446 926 506 926 516 898", GL, 2, .9)
           + pth("fd gl", "M456 894 C466 884 486 884 496 894", GL, 1.8, .8)
           + '</svg>')
    # dotted halo about the heart (rotates slowly) + a hairline plinth tangent to it
    R = HALO + 12
    halo = (f'<svg class="a" id="halo" viewBox="{-R} {-R} {2 * R} {2 * R}" style="left:{CX - R}px;top:{HY - R}px;width:{2 * R}px;height:{2 * R}px">'
            f'<circle class="hg" r="{HALO - 16}" fill="none" stroke="{Y}" stroke-width="2" opacity=".7" pathLength="1" style="stroke-dasharray:1 1;stroke-dashoffset:1" transform="rotate(-90)"/>'
            f'<circle r="{HALO}" fill="none" stroke="#CFCABB" stroke-width="2" stroke-linecap="round" stroke-dasharray="1.5 14" opacity=".55"/>'
            + "".join(f'<path d="M0 {-HALO - 9}V{-HALO + 3}" stroke="{Y}" stroke-width="2" opacity=".8" transform="rotate({a})"/>' for a in (45, 135, 225, 315))
            + '</svg>')
    plinth = (f'<div class="a" id="pl" style="left:{CX - 300}px;top:{PLY}px;width:600px;height:2px;'
              f'background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.45) 30%,rgba(255,255,255,.45) 70%,rgba(255,255,255,0));transform-origin:50% 50%"></div>'
              f'<div class="a" id="plt" style="left:{CX - 1}px;top:{PLY - 8}px;width:2px;height:18px;background:{Y}"></div>')
    lab_row = lambda idn, top, a, b: box(idn, top, sp(a, f"{idn}w", "color:#D8D6CC") + " " + sp(b, f"{idn}w", f"color:{Y}"),
                                          f"font-size:36px;line-height:1;{sh}", "mm")

    body = [amb_html(CX, 820, 1500),
            pdust("far", 11, 150, 2.6, .32, .8, 2.2),
            cvs("cS"), halo, plinth, cvs("cI"), fig, cvs("cN"),
            label("IN OUR BUDDHISM", L + 24, 318, "lab", 30, Y),
            f'<div class="rule" id="lr" style="left:{L + 24}px;top:364px;width:150px;transform-origin:left"></div>',
            # headline under the figure
            box("h1a", PLY + 42, sp("A", "h1aw yu w") + " " + sp("BUDDHA", "h1aw yu w"), f"font-size:96px;line-height:1;{sh}"),
            box("h1b", PLY + 52, sp("YOUR", "h1bw yu w") + " " + sp("OWN", "h1bw yu w") + " " + sp("BUDDHA", "h1bw yu w"), f"font-size:80px;line-height:1;{sh}"),
            box("h2", PLY + 136, sp("inside.", "bh y"), f"font-size:128px;line-height:1;{sh}"),
            f'<div class="rule" id="dv" style="left:{CX - 60}px;top:{PLY + 300}px;width:120px;transform-origin:50% 50%"></div>',
            lab_row("s1", PLY + 336, "YOUR OWN", "SUPERPOWER"),
            lab_row("e1", PLY + 400, "YOUR OWN", "PURE ENERGY"),
            '<div class="a" id="sweep" style="left:0;top:-300px;width:420px;height:2600px;opacity:0;mix-blend-mode:screen;filter:blur(36px);'
            'transform:rotate(14deg);background:linear-gradient(90deg,rgba(255,236,150,0),rgba(255,236,150,.12) 50%,rgba(255,236,150,0))"></div>',
            pdust("near", 37, 16, 3.5, .45, 2.5, 4.5)]
    body = f'<div class="fs" id="pcam" style="transform-origin:{CX}px {HY}px">{"".join(body)}</div>'

    te = t_ev1
    jsl = [js, f'tl.fromTo("#pcam",{{scale:.97}},{{scale:1.03,duration:{dur:.2f},ease:"power1.out"}},0);', ambient(dur, (1, 1)),
           f'tl.fromTo("#far",{{x:20,y:12}},{{x:-30,y:-16,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#near",{{x:80,y:30}},{{x:-120,y:-40,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#halo",{{rotation:-25}},{{rotation:45,duration:{dur:.2f},ease:"power1.out"}},0);',
           # breathing figure (a very slow inhale / exhale about the plinth)
           f'tl.fromTo("#fig",{{scale:1,transformOrigin:"{CX}px {PLY}px"}},{{scale:1.012,duration:2.4,ease:"sine.inOut",repeat:{int(dur / 2.4) + 1},yoyo:true}},0);',
           # label: IN OUR BUDDHISM (word by word is too fast at .1 s apart, so it lands as one on "in" and the rule grows to "Buddhism")
           words_on("#lab", [c0[0]], .05, .6), f'grow("#lr",{c0[2]:.3f},.8);',
           # the stage: halo and plinth
           f'tl.fromTo("#halo",{{opacity:0,scale:.86}},{{opacity:1,scale:1,duration:1.8,ease:"sine.out"}},0.02);draw("#halo .hg",0.02,2.6,"sine.out");',
           f'tl.fromTo("#pl",{{scaleX:0,opacity:0}},{{scaleX:1,opacity:1,duration:2.0,ease:"sine.inOut"}},.3);',
           f'tl.fromTo("#plt",{{scaleY:0}},{{scaleY:1,duration:.4,ease:"back.out(2)"}},1.6);',
           # everyone: the figure draws stroke by stroke
           f'draw("#fig .fh",{te - 1.6:.3f},1.7);', f'draw("#fig .fa",{te - .6:.3f},1.6);', f'draw("#fig .fl",{te - .1:.3f},1.5);',
           f'draw("#fig .fi",{te + .5:.3f},1.0);', f'draw("#fig .fs",{te + .8:.3f},1.0);', f'draw("#fig .fd",{te + 1.2:.3f},.8);',
           # a Buddha inside: the point ignites, A BUDDHA / inside.
           words_on("#h1a .h1aw", h1[:2], .06, .55, 26, 12),
           words_on("#h2 span", [h1[2]], .06, .6, 34, 16),
           f'tl.fromTo("#h2",{{scale:1.2,transformOrigin:"50% 60%"}},{{scale:1,duration:.85,ease:"expo.out",immediateRender:false}},{h1[2] - .06:.3f});',
           f'tl.fromTo("#h2",{{textShadow:"0 0 0px rgba(255,227,0,0)"}},{{textShadow:"0 0 40px rgba(255,227,0,.5)",duration:.8}},{h1[2]:.3f});',
           # everyone has your own Buddha inside: the lotus unfolds (canvas); A BUDDHA becomes YOUR OWN BUDDHA
           f'out("#h1a",{h2[0] - .3:.3f},.3);',
           words_on("#h1b .h1bw", h2[:3], .06, .55, 26, 12),
           f'tl.to("#h2",{{scale:1.1,duration:.18,ease:"power2.out"}},{h2[3] - .04:.3f});tl.to("#h2",{{scale:1,duration:.6,ease:"expo.out"}},{h2[3] + .14:.3f});',
           f'tl.fromTo("#sweep",{{x:-600,opacity:1}},{{x:1300,opacity:1,duration:1.8,ease:"power1.inOut"}},{h2[3] - .1:.3f});',
           # your own superpower: rings (canvas) + label row
           f'grow("#dv",{s1[0] - .25:.3f},.6);',
           words_on("#s1 .s1w", [s1[0], s1[2]], .06, .55, 20, 10),
           f'tl.to("#halo",{{scale:1.06,duration:.5,ease:"power2.out"}},{s1[2]:.3f});tl.to("#halo",{{scale:1,duration:1.4,ease:"sine.inOut"}},{s1[2] + .5:.3f});',
           # your own pure energy inside: particles fill the figure (canvas), label joins, the outline warms
           words_on("#e1 .e1w", [e1[0], e1[2]], .06, .55, 20, 10),
           f'tl.to("#s1",{{opacity:.6,duration:.6}},{e1[2]:.3f});',
           f'tl.to("#fig .wl",{{stroke:"#FFE9A6",duration:1.0,ease:"power2.out"}},{e1[4] - .1:.3f});',
           f'tl.to("#fig",{{filter:"drop-shadow(0 0 9px rgba(255,214,90,.6))",duration:1.0}},{e1[4] - .1:.3f});',
           f'tl.to("#h2",{{scale:1.08,duration:.18,ease:"power2.out"}},{e1[4] - .04:.3f});tl.to("#h2",{{scale:1,duration:.6,ease:"expo.out"}},{e1[4] + .14:.3f});',
           ]
    write(name, body, "\n".join(x for x in jsl if x), dur)
    print("beats", {k: round(v, 2) for k, v in T.items()}, "dur", dur)


if __name__ == "__main__":
    assert PORTRAIT and SAFE_CENTER, "run with GFX_PORTRAIT=1 GFX_SAFE_CENTER=1"
    build(); render("s3_buddha"); print(stills("s3_buddha", 8))
