"""PORTRAIT (9:16) explainer for Short s6 (Luang Pi Peem), cue "s6_radiant":
"Radiant. The nature of the mind is radiant. Okay, just like everyone has the Buddha inside, the superpower inside.
 The nature of the mind is pure. The nature of the mind is radiant."
The mind as a luminous circle (fine yellow line-art disc with a soft inner light), centre frame:
  frame 0   the ring draws on, the inner light swells, slow rays turn out of it;
  "Radiant" RADIANT. (Archivo yellow) lands under the circle, a ripple leaves the ring;
  "the nature of the mind" THE NATURE OF THE MIND (tracked label, word by word) at the top; "radiant" pulses the light;
  "everyone" a small seated figure (the s3 Buddha line art, scaled) draws inside the circle;
  "the Buddha inside" it glows warm, THE BUDDHA INSIDE label row; "the superpower inside" its heart ignites, rings radiate,
            THE SUPERPOWER INSIDE row;
  "pure"    the rows clear, RADIANT. steps down, PURE (Archivo, crystal white-gold) lands above it, the inner haze clears and the
            light turns crystal white-gold, a light sweep;
  "radiant" (last) the rays bloom fully, RADIANT. re-lights.
The end state of this graphic is the start state of s6_clouds (same circle, position, size and style): the circle code is
shared from here (MIND_*), g_s6_clouds.py imports it.
Layout in the safe box x 64-888 / y 288-1600 (centre x 476); GFX_SAFE_CENTER scales it to x 192-888.
Run: cd gfx2 && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 PATH=$HOME/.local/bin:$PATH /Users/aktorking/.ai-video-editor/venv/bin/python g_s6_radiant.py"""
import sys, json, random; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *
import g_s3_buddha as B3                                  # the approved seated-figure line art (geometry only)

CX, CY, R = 476, 770, 205                                 # the mind: centre and ring radius
OX, OY, CVW, CVH = 220, 100, 1400, 2400                  # canvases cover the full frame after the safe-centre scale
L, WD = 64, 824
FS, FMY = .35, 730                                        # figure scale, figure mid-y in s3 space (mapped to CY + 6)
HEART = (CX, CY + 6 + (712 - FMY) * FS)                   # the figure's heart point in layout space
RAD_Y0, RAD_Y1, PURE_Y = 1150, 1262, 1140                 # RADIANT. before / after "pure", PURE top
CAM_END = 1.03                                            # #pcam scale at the end (s6_clouds starts from it)


def pdust(idn, seed, n, blur, op, rmin, rmax):
    r = random.Random(seed)
    c = "".join(f'<circle cx="{r.uniform(-180, 1130):.0f}" cy="{r.uniform(-80, 2240):.0f}" r="{r.uniform(rmin, rmax):.1f}" '
                f'fill="{"#FFFFFF" if r.random() > .3 else Y}" opacity="{r.uniform(.25, 1) * op:.2f}"/>' for _ in range(n))
    return (f'<div class="fs" id="{idn}" style="filter:blur({blur}px)"><svg class="a" style="left:-180px;top:-80px;width:1310px;height:2320px" '
            f'viewBox="-180 -80 1310 2320">{c}</svg></div>')


def motes(seed=5, n=46):
    """drifting light motes inside the disc [angle, radius 0..1, speed, size, phase]"""
    r = random.Random(seed)
    return [[round(r.uniform(0, 6.283), 3), round(r.uniform(.08, .92) ** .7, 3), round(r.uniform(.15, .45), 2),
             round(r.uniform(.9, 2.4), 2), round(r.uniform(0, 6.283), 2)] for _ in range(n)]


# ---------------------------------------------------------------- shared circle (used by s6_radiant and s6_clouds)
MIND_JS = r"""
const CX=__CX__,CY=__CY__,R=__R__,OX=__OX__,OY=__OY__,CVW=__CVW__,CVH=__CVH__,MO=__MO__,HX=__HX__,HY=__HY__;
const cv=id=>document.getElementById(id).getContext("2d");
const cS=cv("cS"),cN=cv("cN"),cP=cv("cP");
const wipeC=c=>{c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,CVW,CVH);c.setTransform(1,0,0,1,OX,OY)};
const cl=(x,a,b)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)};
const io=p=>p<.5?2*p*p:1-Math.pow(-2*p+2,2)/2;
const kick=(t,t0,k)=>t<t0?0:Math.exp(-(t-t0)*k);
const mix=(a,b,k)=>a.map((v,i)=>Math.round(v+(b[i]-v)*k)).join(",");
function glow(c,x,y,r,col,a){if(a<=0.003||r<=0)return;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(1,`rgba(${col},0)`);
  c.fillStyle=g;c.beginPath();c.arc(x,y,r,0,6.2832);c.fill()}
function ring(c,x,y,r,col,a,w){if(a<=0.003||r<=0)return;c.strokeStyle=`rgba(${col},${a})`;c.lineWidth=w;c.beginPath();c.arc(x,y,r,0,6.2832);c.stroke()}
// S: a appear, dr ring draw 0..1, bl bloom 0..1, cry crystal 0..1, lum light 0..1, k beat kick, hz inner haze, hp heart point, rt ray turn (rad)
function mind(t,S){
  const br=1+.03*Math.sin(t*1.6),lum=S.lum,a=S.a;
  const wc=mix([255,204,58],[255,238,190],S.cry),ic=mix([255,214,90],[255,246,222],S.cry),rc=mix([255,227,0],[255,236,150],S.cry*.6);
  // ---- sky: warm wash and turning rays
  wipeC(cS);
  glow(cS,CX,CY,(560+120*S.bl)*br,wc,(.11+.07*S.bl+.06*S.k)*a*lum);
  glow(cS,CX,CY,R*2.1*br,"255,232,140",(.17+.10*S.bl+.08*S.k)*a*lum);
  if(a>.01&&lum>.01){cS.save();cS.globalCompositeOperation="lighter";const n=28;
    for(let k=0;k<n;k++){const an=k/n*6.2832+S.rt,lg=k%2===0,sh=1+.08*Math.sin(t*1.1+k*1.7);
      const Lr=R+((lg?84:46)*(.35+.65*a)+(lg?150:80)*S.bl+34*S.k)*sh*(.3+.7*lum),hw=lg?.026:.018;
      const x0=CX+Math.cos(an)*(R+12),y0=CY+Math.sin(an)*(R+12);
      const g=cS.createLinearGradient(x0,y0,CX+Math.cos(an)*Lr,CY+Math.sin(an)*Lr);g.addColorStop(0,`rgba(${rc},${(.2+.08*S.bl+.06*S.k)*a*lum})`);g.addColorStop(1,`rgba(${rc},0)`);
      cS.fillStyle=g;cS.beginPath();cS.moveTo(x0,y0);cS.lineTo(CX+Math.cos(an-hw)*Lr,CY+Math.sin(an-hw)*Lr);cS.lineTo(CX+Math.cos(an+hw)*Lr,CY+Math.sin(an+hw)*Lr);cS.closePath();cS.fill()}
    cS.restore()}
  // ---- crisp: inner light, motes, line-art rings
  wipeC(cN);
  if(a>.005){
    cN.save();cN.beginPath();cN.arc(CX,CY,R-3,0,6.2832);cN.clip();
    const g=cN.createRadialGradient(CX,CY-18,0,CX,CY,R);g.addColorStop(0,`rgba(${ic},${(.34+.16*S.cry+.08*S.k)*a*lum})`);
    g.addColorStop(.62,`rgba(${ic},${(.13+.07*S.cry)*a*lum})`);g.addColorStop(1,`rgba(${ic},${(.07+.06*S.cry)*a*lum})`);cN.fillStyle=g;cN.fillRect(CX-R,CY-R,2*R,2*R);
    // inner haze (clears on "pure") + drifting motes that turn to white sparkles
    if(S.hz>.005)for(let k=0;k<5;k++){const an=t*.22+k*1.26;glow(cN,CX+Math.cos(an)*R*.42,CY+Math.sin(an*1.3)*R*.36,R*.6,"150,120,40",.10*S.hz*a)}
    cN.globalCompositeOperation="lighter";
    for(const m of MO){const an=m[0]+t*m[2]*.5,rr=m[1]*R*.92,x=CX+Math.cos(an)*rr,y=CY+Math.sin(an)*rr-6*Math.sin(t*m[2]+m[4]);
      const tw=.55+.45*Math.sin(t*m[2]*5+m[4]),al=(.35+.45*S.cry)*tw*a*lum;if(al<.02)continue;
      glow(cN,x,y,m[3]*4,S.cry>.5?"255,250,235":"255,226,120",.35*al);cN.fillStyle=`rgba(255,${240+15*S.cry|0},${170+80*S.cry|0},${al})`;cN.beginPath();cN.arc(x,y,m[3]*.8,0,6.2832);cN.fill()}
    cN.restore();
    glow(cN,CX,CY,R*.82*br,ic,(.30+.14*S.bl+.12*S.k)*a*lum);
    // main ring (draws on), inner hairline, dotted outer ring, cardinal ticks
    cN.save();cN.lineCap="round";cN.shadowColor=`rgba(${rc},${.85*(.35+.65*lum)})`;cN.shadowBlur=16;
    cN.strokeStyle=`rgba(${rc},${(.3+.7*lum)*a})`;cN.lineWidth=2.6;cN.beginPath();cN.arc(CX,CY,R,-1.5708,-1.5708+6.2832*S.dr);cN.stroke();cN.restore();
    if(S.dr<1&&S.dr>0){const e=-1.5708+6.2832*S.dr;glow(cN,CX+Math.cos(e)*R,CY+Math.sin(e)*R,34,"255,236,150",.8*(1-ss(.9,1,S.dr)))}
    ring(cN,CX,CY,R-16,"255,236,170",.28*S.dr*a*(.4+.6*lum),1.1);
    cN.save();cN.setLineDash([2,13]);cN.lineDashOffset=-t*9;cN.lineCap="round";
    cN.strokeStyle=`rgba(225,220,200,${.55*ss(.2,1,S.dr)*a*(.35+.65*lum)})`;cN.lineWidth=2;cN.beginPath();cN.arc(CX,CY,R+28,0,6.2832);cN.stroke();cN.restore();
    cN.save();cN.strokeStyle=`rgba(${rc},${.8*ss(.4,1,S.dr)*a*(.35+.65*lum)})`;cN.lineWidth=2;
    for(let k=0;k<4;k++){const an=k*1.5708+.7854+S.rt*.35;cN.beginPath();cN.moveTo(CX+Math.cos(an)*(R+20),CY+Math.sin(an)*(R+20));
      cN.lineTo(CX+Math.cos(an)*(R+36),CY+Math.sin(an)*(R+36));cN.stroke()}cN.restore()}
  // ---- top: the heart point of the figure + ripples (S.rip: [[t0,alpha],...])
  wipeC(cP);
  if(S.hp>.005){const b=1+.09*Math.sin(t*2.2);glow(cP,HX,HY,34*b,"255,227,0",(.55+.3*S.k)*S.hp*lum);glow(cP,HX,HY,12*b,"255,250,225",.95*S.hp*lum);
    cP.fillStyle=`rgba(255,255,255,${S.hp*lum})`;cP.beginPath();cP.arc(HX,HY,3.6,0,6.2832);cP.fill()}
  for(const [t0,al,x,y,sp] of S.rip){if(t>t0-.03){const d=t-t0+.03;ring(cP,x,y,(x===CX&&y===CY?R:14)+d*sp,"255,227,0",al*Math.exp(-d*2.2),1.8)}}
}
"""


def mind_js():
    js = MIND_JS
    for k, v in dict(CX=CX, CY=CY, R=R, OX=OX, OY=OY, CVW=CVW, CVH=CVH, MO=json.dumps(motes()), HX=HEART[0], HY=f"{HEART[1]:.1f}").items():
        js = js.replace(f"__{k}__", str(v))
    return js


def cvs(idn, extra=""):
    return (f'<canvas id="{idn}" width="{CVW}" height="{CVH}" class="a" '
            f'style="left:{-OX}px;top:{-OY}px;width:{CVW}px;height:{CVH}px;{extra}"></canvas>')


def figure(drawn=False):
    """the s3 seated figure, scaled into the disc; strokes stay ~2 px (non-scaling)"""
    dash = f"stroke-dasharray:1 1;stroke-dashoffset:{0 if drawn else 1}"
    pth = lambda cls, dd, col, sw, op=1: (f'<path class="ln {cls}" pathLength="1" d="{dd}" stroke="{col}" stroke-width="{sw}" opacity="{op}" '
                                          f'vector-effect="non-scaling-stroke" style="{dash}"/>')
    WL, GL = "#F6F1E2", "#C9C1A6"
    d = B3.d
    g = (pth("fh wl", B3.head_d(), WL, 2.2) + pth("fa wl", d(B3.ARM), WL, 2.2) + pth("fa wl", d(B3.ARM, True), WL, 2.2)
         + pth("fl wl", d(B3.LEG), WL, 2.2) + pth("fl wl", d(B3.LEG, True), WL, 2.2)
         + pth("fs gl", d(B3.SHIN), GL, 1.6, .85) + pth("fs gl", d(B3.SHIN, True), GL, 1.6, .85))
    return ('<svg class="a" id="fig" viewBox="0 0 1080 1920" style="left:0;top:0;width:1080px;height:1920px;'
            'filter:drop-shadow(0 0 5px rgba(255,236,170,.45))">'
            f'<g transform="translate({CX} {CY + 6}) scale({FS}) translate(-476 {-FMY})">{g}</g></svg>')


SH = "text-shadow:0 4px 22px rgba(0,0,0,.65),0 1px 3px rgba(0,0,0,.6);"


def box(idn, top, inner, extra="", cls=""):
    return (f'<div class="a {cls}" id="{idn}" style="left:{L}px;top:{top}px;width:{WD}px;'
            f'text-align:center;white-space:nowrap;{extra}">{inner}</div>')


def sp(t, cls, extra=""):
    return f'<span class="{cls}" style="display:inline-block;{extra}">{escape(t)}</span>'


JSR = r"""
const DUR=__DUR__,TR1=__TR1__,TR2=__TR2__,TEV=__TEV__,TBU=__TBU__,TSU=__TSU__,TPU=__TPU__,TR3=__TR3__;
const RIP=[[TR1,.6,CX,CY,300],[TR2,.45,CX,CY,300],[TBU,.45,HX,HY,260],[TSU,.6,HX,HY,320],[TSU+.5,.35,HX,HY,320],[TPU,.6,CX,CY,320],[TR3,.7,CX,CY,360],[TR3+.4,.4,CX,CY,360]];
function render(t){
  const S={a:ss(0,1.3,t),dr:io(cl(t/1.5,0,1)),bl:.12*ss(TR2-.1,TR2+.8,t)+.13*ss(TSU,TSU+1,t)+.15*ss(TPU,TPU+1,t)+.6*ss(TR3-.1,TR3+.5,t),
    cry:ss(TPU-.1,TPU+.8,t),lum:1,k:kick(t,TR1,2.4)*ss(0,.1,t)+.8*kick(t,TR2,2.6)+.7*kick(t,TSU,2.2)+.8*kick(t,TPU,2.2)+kick(t,TR3,1.8),
    hz:ss(.3,2,t)*(1-ss(TPU-.1,TPU+.9,t)),hp:ss(TSU-.05,TSU+.4,t),rt:t*.07,rip:RIP};
  mind(t,S)}
const st={t:0};tl.to(st,{t:DUR,duration:DUR,ease:"none",onUpdate:()=>render(st.t)},0);render(0);
"""


def build(name="s6_radiant", cue="s6_radiant"):
    c = Cue(cue); dur = c.dur
    t_r1 = c.at("radiant")
    lab = times(c, "the nature of the mind")                 # THE NATURE OF THE MIND (label, word by word)
    t_r2 = c.at("radiant")
    t_ev = c.at("everyone")
    bu = times(c, "the buddha inside")                       # THE BUDDHA INSIDE
    su = times(c, "the superpower inside")                   # THE SUPERPOWER INSIDE
    n2 = times(c, "the nature of the mind")
    t_pu = c.at("pure")
    n3 = times(c, "the nature of the mind")
    t_r3 = c.at("radiant")
    T = dict(TR1=t_r1, TR2=t_r2, TEV=t_ev, TBU=bu[1], TSU=su[1], TPU=t_pu, TR3=t_r3)

    js = mind_js() + JSR
    for k, v in dict(DUR=f"{dur:.3f}", **{k: f"{v:.3f}" for k, v in T.items()}).items():
        js = js.replace(f"__{k}__", str(v))

    row = lambda idn, top, a, b, cc: box(idn, top, sp(a, f"{idn}w", "color:#D8D6CC") + " " + sp(b, f"{idn}w", f"color:{Y}") + " "
                                         + sp(cc, f"{idn}w", "color:#D8D6CC"), f"font-size:34px;line-height:1;{SH}", "mm")
    body = [amb_html(CX, CY + 60, 1500),
            pdust("far", 11, 150, 2.6, .32, .8, 2.2),
            cvs("cS"), cvs("cN"), figure(), cvs("cP"),
            box("lab", 318, W("THE NATURE OF THE MIND", "", "lw"), f"font-size:30px;line-height:1;color:{Y};{SH}", "mm"),
            f'<div class="rule" id="lr" style="left:{CX - 60}px;top:364px;width:120px;transform-origin:50% 50%"></div>',
            box("pure", PURE_Y, sp("PURE", "ar"), f"font-size:104px;line-height:1;color:#FFF4D2;{SH}"),
            box("rad", RAD_Y0, sp("RADIANT.", "ar"), f"font-size:104px;line-height:1;color:{Y};{SH}"),
            row("r1", 1300, "THE", "BUDDHA", "INSIDE"),
            row("r2", 1356, "THE", "SUPERPOWER", "INSIDE"),
            '<div class="a" id="sweep" style="left:0;top:-300px;width:420px;height:2600px;opacity:0;mix-blend-mode:screen;filter:blur(36px);'
            'transform:rotate(14deg);background:linear-gradient(90deg,rgba(255,244,210,0),rgba(255,244,210,.14) 50%,rgba(255,244,210,0))"></div>',
            pdust("near", 37, 16, 3.5, .45, 2.5, 4.5)]
    body = f'<div class="fs" id="pcam" style="transform-origin:{CX}px {CY}px">{"".join(body)}</div>'

    glowto = lambda sel, t, a, d=.7: f'tl.to("{sel}",{{textShadow:"0 0 40px rgba(255,227,0,{a})",duration:{d}}},{t:.3f});'
    jsl = [js, f'tl.fromTo("#pcam",{{scale:.985}},{{scale:{CAM_END},duration:{dur:.2f},ease:"power1.out"}},0);', ambient(dur, (1, 1)),
           f'tl.fromTo("#far",{{x:20,y:12}},{{x:-30,y:-16,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#near",{{x:80,y:30}},{{x:-120,y:-40,duration:{dur:.2f},ease:"none"}},0);',
           # RADIANT. on the first "Radiant"
           words_on("#rad span", [t_r1], .06, .6, 34, 16),
           f'tl.fromTo("#rad",{{scale:1.2,transformOrigin:"50% 60%"}},{{scale:1,duration:.85,ease:"expo.out",immediateRender:false}},{t_r1 - .06:.3f});',
           f'tl.fromTo("#rad",{{textShadow:"0 0 0px rgba(255,227,0,0)"}},{{textShadow:"0 0 36px rgba(255,227,0,.45)",duration:.8}},{t_r1:.3f});',
           # THE NATURE OF THE MIND, word by word; the rule grows on "mind"; "radiant" pulses the word
           words_on("#lab .lw", lab, .05, .55, 18, 10),
           f'tl.fromTo("#lr",{{scaleX:0}},{{scaleX:1,duration:.7,ease:"expo.out"}},{lab[4]:.3f});',
           f'tl.to("#rad",{{scale:1.07,duration:.16,ease:"power2.out"}},{t_r2 - .04:.3f});tl.to("#rad",{{scale:1,duration:.6,ease:"expo.out"}},{t_r2 + .12:.3f});',
           # everyone: the seated figure draws in the disc; the Buddha inside: it warms, the row lands
           f'tl.set("#fig",{{opacity:0}},0);tl.to("#fig",{{opacity:1,duration:.3}},{t_ev - .1:.3f});',
           f'draw("#fig .fh",{t_ev - .1:.3f},1.0);', f'draw("#fig .fa",{t_ev + .3:.3f},1.1);', f'draw("#fig .fl",{t_ev + .7:.3f},1.0);',
           f'draw("#fig .fs",{t_ev + 1.0:.3f},.9);',
           words_on("#r1 .r1w", bu, .05, .55, 18, 10),
           f'tl.to("#fig .wl",{{stroke:"#FFF0BE",duration:.8}},{bu[1]:.3f});',
           f'tl.to("#fig",{{filter:"drop-shadow(0 0 9px rgba(255,214,90,.7))",duration:.8}},{bu[1]:.3f});',
           words_on("#r2 .r2w", su, .05, .55, 18, 10),
           f'tl.to("#r1",{{opacity:.6,duration:.5}},{su[1]:.3f});',
           # the nature of the mind is pure: rows clear, RADIANT. steps down, PURE lands, the light turns crystal
           f'out("#r1",{n2[0] - .2:.3f},.4);out("#r2",{n2[0] - .1:.3f},.4);',
           f'tl.to("#lab",{{scale:1.06,duration:.18,ease:"power2.out",transformOrigin:"50% 50%"}},{n2[1]:.3f});tl.to("#lab",{{scale:1,duration:.6,ease:"expo.out"}},{n2[1] + .18:.3f});',
           f'tl.to("#rad",{{y:{RAD_Y1 - RAD_Y0},duration:.7,ease:"power3.inOut"}},{t_pu - .55:.3f});',
           f'tl.to("#rad",{{opacity:.72,duration:.6}},{t_pu - .4:.3f});',
           words_on("#pure span", [t_pu], .06, .6, 34, 16),
           f'tl.fromTo("#pure",{{scale:1.2,transformOrigin:"50% 60%"}},{{scale:1,duration:.85,ease:"expo.out",immediateRender:false}},{t_pu - .06:.3f});',
           f'tl.fromTo("#pure",{{textShadow:"0 0 0px rgba(255,244,210,0)"}},{{textShadow:"0 0 42px rgba(255,244,210,.55)",duration:.8}},{t_pu:.3f});',
           f'tl.to("#fig .wl",{{stroke:"#FFFFFF",duration:.8}},{t_pu:.3f});',
           f'tl.fromTo("#sweep",{{x:-600,opacity:1}},{{x:1300,opacity:1,duration:1.6,ease:"power1.inOut"}},{t_pu - .1:.3f});',
           f'tl.to("#lab",{{scale:1.06,duration:.18,ease:"power2.out",transformOrigin:"50% 50%"}},{n3[1]:.3f});tl.to("#lab",{{scale:1,duration:.6,ease:"expo.out"}},{n3[1] + .18:.3f});',
           # the last "radiant": the rays bloom fully, RADIANT. re-lights
           f'tl.to("#rad",{{opacity:1,duration:.25}},{t_r3 - .08:.3f});',
           f'tl.to("#rad",{{scale:1.1,duration:.16,ease:"power2.out"}},{t_r3 - .06:.3f});tl.to("#rad",{{scale:1,duration:.5,ease:"expo.out"}},{t_r3 + .1:.3f});',
           glowto("#rad", t_r3, .65, .5),
           ]
    write(name, body, "\n".join(x for x in jsl if x), dur)
    print("beats", {k: round(v, 2) for k, v in T.items()}, "dur", dur)


if __name__ == "__main__":
    assert PORTRAIT and SAFE_CENTER, "run with GFX_PORTRAIT=1 GFX_SAFE_CENTER=1"
    build(); render("s6_radiant"); print(stills("s6_radiant", 8))
