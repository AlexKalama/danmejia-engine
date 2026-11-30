"""PORTRAIT (9:16) explainer for Short s1 (Luang Pi Peem on karma), cue "s1_karma":
"if you create some good karma, okay, you after that, you're going to go somewhere that's positive.
 but if you create some bad karma surely you're gonna go somewhere that is negative"
A calm vertical cause -> effect fork, mirrored about the glowing point ("YOU") in the centre:
  top    SOMEWHERE / positive.   (lands on "positive")
         warm radiant sun (line-art rings + soft light + slow rays)
         yellow path with a GOOD KARMA chip, energy rising up it
  centre the glowing point, YOU
         grey path with a BAD KARMA chip, energy sinking down it
         cold swirling smoke void with a dark core (gathers on "surely you're gonna go")
  bottom SOMEWHERE / negative.   (lands on "negative")
The cause lines (IF YOU CREATE SOME good karma / BUT IF YOU CREATE SOME bad karma) are spoken big in the empty half first,
then condense into the chips while the paths draw.  Both branches stay at the end (the balanced fork).
Layout in the safe box x 64-888 / y 288-1600 (centre x 476); GFX_SAFE_CENTER scales it to x 192-888.
Run: cd gfx2 && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 PATH=$HOME/.local/bin:$PATH /Users/aktorking/.ai-video-editor/venv/bin/python g_s1_karma.py"""
import sys, json, random; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

CX, SY, UY, VY = 476, 662, 960, 1258          # centre column, sun, soul ("you"), void
RR = 80                                         # outer ring radius of both end nodes (the paths end on it)
OX, OY, CVW, CVH = 220, 100, 1400, 2400         # canvases cover the full frame after the safe-centre scale
L, WD = 64, 824


def pdust(idn, seed, n, blur, op, rmin, rmax):
    r = random.Random(seed)
    c = "".join(f'<circle cx="{r.uniform(-180, 1130):.0f}" cy="{r.uniform(-80, 2240):.0f}" r="{r.uniform(rmin, rmax):.1f}" '
                f'fill="{"#FFFFFF" if r.random() > .3 else Y}" opacity="{r.uniform(.25, 1) * op:.2f}"/>' for _ in range(n))
    return (f'<div class="fs" id="{idn}" style="filter:blur({blur}px)"><svg class="a" style="left:-180px;top:-80px;width:1310px;height:2320px" '
            f'viewBox="-180 -80 1310 2320">{c}</svg></div>')


def smoke(seed, n=90):
    """vortex wisps [theta0, r0, omega, width, alpha, arc]"""
    r = random.Random(seed)
    return [[round(r.uniform(0, 6.283), 3), round(r.uniform(0, 1), 3), round(r.uniform(.35, .8), 2), round(r.uniform(6, 22), 1),
             round(r.uniform(.07, .2), 3), round(r.uniform(.35, 1.1), 2)] for _ in range(n)]


JSR = r"""
const CX=__CX__,SY=__SY__,UY=__UY__,VY=__VY__,RR=__RR__,OX=__OX__,OY=__OY__,CVW=__CVW__,CVH=__CVH__,SM=__SM__,DUR=__DUR__;
const TGD=__TGD__,TA1=__TA1__,TA1E=__TA1E__,TSUN=__TSUN__,TPOS=__TPOS__,TBAD=__TBAD__,TA2=__TA2__,TA2E=__TA2E__,TV=__TV__,TNEG=__TNEG__,TDIM=__TDIM__;
const cv=id=>document.getElementById(id).getContext("2d");
const cS=cv("cS"),cF=cv("cF"),cN=cv("cN");
const wipeC=c=>{c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,CVW,CVH);c.setTransform(1,0,0,1,OX,OY)};
const cl=(x,a,b)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)};
const io=p=>p<.5?2*p*p:1-Math.pow(-2*p+2,2)/2;
const kick=(t,t0,k)=>t<t0?0:Math.exp(-(t-t0)*k);
function glow(c,x,y,r,col,a){if(a<=0.003||r<=0)return;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(1,`rgba(${col},0)`);
  c.fillStyle=g;c.beginPath();c.arc(x,y,r,0,6.2832);c.fill()}
function ring(c,x,y,r,col,a,w){if(a<=0.003||r<=0)return;c.strokeStyle=`rgba(${col},${a})`;c.lineWidth=w;c.beginPath();c.arc(x,y,r,0,6.2832);c.stroke()}
function arm(c,y0,y1,p,col,a,glowc,pulse,speed,t){
  if(p<=0)return;const yh=y0+(y1-y0)*p;
  c.save();c.lineCap="round";c.shadowColor=`rgba(${glowc},.8)`;c.shadowBlur=14;c.strokeStyle=`rgba(${col},${a})`;c.lineWidth=3;
  c.beginPath();c.moveTo(CX,y0);c.lineTo(CX,yh);c.stroke();c.restore();
  // energy pulses travelling from the point to the destination
  for(let k=0;k<4;k++){const s=((t*speed+k/4)%1+1)%1;if(s>p)continue;const y=y0+(y1-y0)*s,e=ss(0,.12,s)*(1-ss(.85,1,s))*ss(0,.25,p);
     glow(c,CX,y,22,pulse,.55*e);c.fillStyle=`rgba(255,255,255,${.9*e})`;c.beginPath();c.arc(CX,y,3.2,0,6.2832);c.fill()}
  // the drawing head
  if(p<1){const e=ss(0,.08,p)*(1-ss(.92,1,p));glow(c,CX,yh,46,pulse,.75*e);glow(c,CX,yh,14,"255,255,245",.95*e)}}
function render(t){
  const b=ss(TSUN,TSUN+1.4,t),pf=kick(t,TPOS-.05,2.6)*ss(TSUN,TSUN+.6,t),g=ss(TV,TV+1.7,t),nf=kick(t,TNEG-.05,3.2);
  const dimP=1-.22*ss(TDIM,TDIM+.8,t);
  // ---- sky: warm wash + rays around the sun, the cold shadow under the void
  wipeC(cS);
  glow(cS,CX,SY,620,"255,206,60",(.17+.08*pf)*b*dimP);glow(cS,CX,SY,280,"255,232,140",(.26+.14*pf)*b*dimP);
  if(b>.01){cS.save();cS.globalCompositeOperation="lighter";const n=18;
    for(let k=0;k<n;k++){const an=k/n*6.2832+t*.06,L=(k%2?150:225)*(.55+.45*b)*(1+.07*Math.sin(t*1.1+k*1.7))*(1+.12*pf),hw=k%2?.022:.03;
      const x0=CX+Math.cos(an)*70,y0=SY+Math.sin(an)*70;
      const bg=cS.createLinearGradient(x0,y0,CX+Math.cos(an)*L,SY+Math.sin(an)*L);bg.addColorStop(0,`rgba(255,227,90,${(.16+.08*pf)*b*dimP})`);bg.addColorStop(1,"rgba(255,227,90,0)");
      cS.fillStyle=bg;cS.beginPath();cS.moveTo(x0,y0);cS.lineTo(CX+Math.cos(an-hw)*L,SY+Math.sin(an-hw)*L);cS.lineTo(CX+Math.cos(an+hw)*L,SY+Math.sin(an+hw)*L);cS.closePath();cS.fill()}
    cS.restore()}
  if(g>.005){const sg=cS.createRadialGradient(CX,VY,0,CX,VY,340);sg.addColorStop(0,`rgba(0,0,2,${.78*g})`);sg.addColorStop(.55,`rgba(0,0,3,${.42*g})`);sg.addColorStop(1,"rgba(0,0,4,0)");
    cS.fillStyle=sg;cS.beginPath();cS.arc(CX,VY,340,0,6.2832);cS.fill();glow(cS,CX,VY,230,"150,166,192",.07*g)}
  // ---- soft layer (css blur): the swirling smoke, gathering inward
  wipeC(cF);
  if(g>.005){cF.lineCap="round";const R0=52,R1=150,spread=1+1.3*(1-g);
    for(const w of SM){let u=((w[1]-t*.16)%1+1)%1;const r=(R0+(R1-R0)*u)*spread,fade=ss(0,.18,u)*(1-ss(.78,1,u));
      const th=w[0]+t*w[2]*(1+70/r)*1.0+2.2*(1-u);const a=w[4]*fade*g*(1+.8*nf);if(a<.004)continue;
      cF.strokeStyle=`rgba(${168+20*u|0},${176+18*u|0},${192+14*u|0},${a})`;cF.lineWidth=w[3]*(.5+.7*u);
      cF.beginPath();cF.arc(CX,VY,r,th,th+w[5]*(.6+.6*u));cF.stroke()}
    glow(cF,CX,VY,120,"185,198,222",.10*g)}
  // ---- crisp layer: paths, cores, the point
  wipeC(cN);
  // faint dashed guide of both possible paths
  const gd=ss(.25,1.1,t);if(gd>0){cN.save();cN.setLineDash([3,11]);cN.lineDashOffset=-t*8;cN.strokeStyle=`rgba(255,255,255,${.16*gd})`;cN.lineWidth=2;
    cN.beginPath();cN.moveTo(CX,SY+RR);cN.lineTo(CX,VY-RR);cN.stroke();cN.restore()}
  const p1=io(cl((t-TA1)/(TA1E-TA1),0,1)),p2=io(cl((t-TA2)/(TA2E-TA2),0,1));
  arm(cN,UY-28,SY+RR,p1,"255,227,0",.9*(dimP*.9+.1),"255,227,0","255,227,0",.42,t);
  arm(cN,UY+28,VY-RR,p2,"206,214,228",.8,"170,185,210","190,204,228",.32,t);
  // sun core + ripple on "positive"
  if(b>.005){const br=1+.04*Math.sin(t*1.9);glow(cN,CX,SY,120*br,"255,236,150",(.55+.25*pf)*b*dimP);
    cN.save();cN.shadowColor="rgba(255,227,0,.9)";cN.shadowBlur=30;cN.fillStyle=`rgba(255,247,212,${b})`;cN.beginPath();cN.arc(CX,SY,30*(.4+.6*b)*br,0,6.2832);cN.fill();cN.restore()}
  if(t>TPOS-.05){const d=t-TPOS+.05;ring(cN,CX,SY,62+d*330,"255,227,0",.55*Math.exp(-d*2.2)*b,2)}
  // void core: dark disc with a cold rim, an inward ripple on "negative"
  if(g>.005){const br=1+.03*Math.sin(t*1.5+1),rc=44*(.3+.7*g)*br*(1-.08*nf);
    glow(cN,CX,VY,rc*1.9,"170,186,214",.16*g);cN.fillStyle=`rgba(3,3,5,${.96*g})`;cN.beginPath();cN.arc(CX,VY,rc,0,6.2832);cN.fill();
    ring(cN,CX,VY,rc,"214,222,236",.62*g,1.6)}
  if(t>TNEG-.05){const d=t-TNEG+.05;ring(cN,CX,VY,240-d*360,"200,212,232",.5*ss(0,.12,d)*(1-ss(.3,.42,d)),1.6)}
  // the point ("you"): breathing, warm on "good karma", a cold flicker on "bad karma"
  const pa=ss(.05,.8,t),br=1+.08*Math.sin(t*2.3),warm=ss(TGD-.1,TGD+.5,t),cold=kick(t,TBAD,1.6)*ss(TBAD-.1,TBAD,t);
  glow(cN,CX,UY,130*br,"255,227,0",(.28+.2*warm)*pa*(1-.6*cold));glow(cN,CX,UY,130*br,"190,204,228",.3*cold*pa);
  glow(cN,CX,UY,40*br,"255,250,225",.95*pa);
  cN.fillStyle=`rgba(255,255,255,${pa})`;cN.beginPath();cN.arc(CX,UY,8.5,0,6.2832);cN.fill();
  ring(cN,CX,UY,26*br,"255,255,255",.35*pa,1.4);
  if(t>TGD){const d=t-TGD;ring(cN,CX,UY,30+d*260,"255,227,0",.5*Math.exp(-d*2.4),1.6)}
  if(t>TBAD){const d=t-TBAD;ring(cN,CX,UY,30+d*260,"200,212,232",.45*Math.exp(-d*2.4),1.6)}
}
const st={t:0};tl.to(st,{t:DUR,duration:DUR,ease:"none",onUpdate:()=>render(st.t)},0);render(0);
"""


def build(name="s1_karma", cue="s1_karma"):
    c = Cue(cue); dur = c.dur
    c1 = times(c, "if you create some good karma")          # IF YOU CREATE SOME good karma
    t_after = c.at("after that")
    t_some1 = c.at("somewhere"); t_pos = c.at("positive")
    c2 = times(c, "but if you create some bad karma")       # BUT IF YOU CREATE SOME bad karma
    c2e = c.at("karma", end=True, after=c.i - 1)
    t_surely = c.at("surely"); t_go = c.at("go")
    t_some2 = c.at("somewhere"); t_neg = c.at("negative")
    T = dict(TGD=c1[4], TA1=t_after + .12, TA1E=t_some1 + .1, TSUN=t_some1 - .05, TPOS=t_pos, TBAD=c2[5],
             TA2=c2e + .45, TA2E=t_go + .1, TV=t_surely + .2, TNEG=t_neg, TDIM=c2[0] - .2)

    js = JSR
    for k, v in dict(CX=CX, SY=SY, UY=UY, VY=VY, RR=RR, OX=OX, OY=OY, CVW=CVW, CVH=CVH, SM=json.dumps(smoke(7)), DUR=f"{dur:.3f}",
                     **{k: f"{v:.3f}" for k, v in T.items()}).items():
        js = js.replace(f"__{k}__", str(v))

    cvs = lambda idn, blur: (f'<canvas id="{idn}" width="{CVW}" height="{CVH}" class="a" '
                             f'style="left:{-OX}px;top:{-OY}px;width:{CVW}px;height:{CVH}px;{blur}"></canvas>')
    sh = "text-shadow:0 4px 22px rgba(0,0,0,.65),0 1px 3px rgba(0,0,0,.6);"
    box = lambda idn, top, inner, extra="", cls="": (f'<div class="a {cls}" id="{idn}" style="left:{L}px;top:{top}px;width:{WD}px;'
                                                     f'text-align:center;white-space:nowrap;{extra}">{inner}</div>')
    sp = lambda t, cls, extra="": f'<span class="{cls}" style="display:inline-block;{extra}">{escape(t)}</span>'
    # line-art rings around both end nodes (svg, rotate slowly in opposite directions)
    R = 110
    rsvg = lambda idn, y, inner: (f'<svg class="a" id="{idn}" viewBox="{-R} {-R} {2 * R} {2 * R}" '
                                  f'style="left:{CX - R}px;top:{y - R}px;width:{2 * R}px;height:{2 * R}px">{inner}</svg>')
    sun_rings = (rsvg("sr1", SY, f'<circle class="ln d" pathLength="1" r="52" stroke="{Y}" stroke-width="2" style="stroke-dasharray:1 1;stroke-dashoffset:1;'
                                 f'filter:drop-shadow(0 0 6px rgba(255,227,0,.8))"/>')
                 + rsvg("sr2", SY, f'<circle r="{RR}" fill="none" stroke="{Y}" stroke-width="2" stroke-linecap="round" stroke-dasharray="1.5 13" opacity=".75"/>'
                                   + "".join(f'<path d="M0 {-RR - 9}V{-RR + 3}" stroke="{Y}" stroke-width="2" transform="rotate({a})"/>' for a in (0, 90, 180, 270))))
    void_rings = (rsvg("vr1", VY, f'<circle class="ln d" pathLength="1" r="52" stroke="#B9C2D0" stroke-width="1.6" opacity=".7" '
                                  f'style="stroke-dasharray:1 1;stroke-dashoffset:1"/>')
                  + rsvg("vr2", VY, f'<circle r="{RR}" fill="none" stroke="#AEB6C4" stroke-width="2" stroke-linecap="round" stroke-dasharray="1.5 13" opacity=".6"/>'
                                    + "".join(f'<path d="M0 {-RR - 9}V{-RR + 3}" stroke="#AEB6C4" stroke-width="2" opacity=".8" transform="rotate({a})"/>' for a in (45, 135, 225, 315))))
    # chips sit left of their path, a hairline ties each one to it
    chip = lambda idn, y, txt, col, line: (f'<div class="a" id="{idn}" style="left:{L}px;top:{y - 28}px;width:{CX - 7 - L}px;height:56px;display:flex;justify-content:flex-end;align-items:center">'
                                           f'<div class="mm" style="font-size:28px;line-height:1;color:{col};padding:13px 20px 11px 26px;border-radius:30px;'
                                           f'background:rgba(9,9,9,.94);box-shadow:0 0 0 1.5px {line},0 10px 30px rgba(0,0,0,.6);white-space:nowrap">{escape(txt)}</div>'
                                           f'<div class="cl" style="width:24px;height:2px;background:{line};transform-origin:left center"></div></div>')
    m1, m2 = (UY - 28 + SY + RR) // 2, (UY + 28 + VY - RR) // 2
    body = [amb_html(CX, 900, 1500), gl("gpos", CX, 470, 900),
            pdust("far", 11, 150, 2.6, .32, .8, 2.2),
            cvs("cS", ""), f'<div class="fs" id="soft">{cvs("cF", "filter:blur(5px)")}</div>',
            '<div class="fs" id="posg">', sun_rings, '</div>', void_rings,
            cvs("cN", ""),
            chip("k1", m1, "GOOD KARMA", Y, "rgba(255,227,0,.85)"),
            chip("k2", m2, "BAD KARMA", "#D9DEE7", "rgba(190,200,216,.7)"),
            f'<div class="a mm" id="you" style="left:{CX + 44}px;top:{UY - 13}px;font-size:26px;line-height:1;color:#D8D6CC;{sh}">YOU</div>',
            label("KARMA", L + 24, 318, "lab", 30, Y),
            f'<div class="rule" id="lr" style="left:{L + 24}px;top:364px;width:150px;transform-origin:left"></div>',
            # effects (stay to the end)
            '<div class="fs" id="post">',
            box("p1", 384, sp("SOMEWHERE", "pw yu w"), f"font-size:50px;line-height:1;{sh}"),
            box("p2", 440, sp("positive.", "pw bh y"), f"font-size:112px;line-height:1;{sh}"),
            '</div>',
            box("n1", 1404, sp("SOMEWHERE", "nw yu w"), f"font-size:50px;line-height:1;{sh}"),
            box("n2", 1460, sp("negative.", "nw bh w"), f"font-size:112px;line-height:1;{sh}"),
            # causes (spoken big in the empty half, then condensed into the chips)
            f'<div class="fs" id="c1">',
            box("c1a", 714, W("IF YOU CREATE SOME", "", "c1w"), f"font-size:46px;line-height:1;{sh}", "yu w"),
            box("c1b", 772, sp("good", "c1w bh y") + " " + sp("karma", "c1w bh y"), f"font-size:100px;line-height:1;{sh}"),
            '</div>',
            f'<div class="fs" id="c2">',
            box("c2a", 1040, W("BUT IF YOU CREATE SOME", "", "c2w"), f"font-size:46px;line-height:1;{sh}", "yu w"),
            box("c2b", 1098, sp("bad", "c2w bh w") + " " + sp("karma", "c2w bh w"), f"font-size:100px;line-height:1;{sh}"),
            '</div>',
            '<div class="a" id="sweep" style="left:0;top:-300px;width:420px;height:2600px;opacity:0;mix-blend-mode:screen;filter:blur(36px);'
            'transform:rotate(14deg);background:linear-gradient(90deg,rgba(255,236,150,0),rgba(255,236,150,.13) 50%,rgba(255,236,150,0))"></div>',
            pdust("near", 37, 16, 3.5, .45, 2.5, 4.5)]
    body = f'<div class="fs" id="pcam" style="transform-origin:{CX}px {UY}px">{"".join(body)}</div>'

    CHX = CX - 7 - 24 - 140                                     # chip centre x (pill ~281 px wide)
    out_c = lambda sel, t, cy, ty: (f'tl.to("{sel}",{{opacity:0,scale:.38,x:{CHX - CX},y:{ty - cy},filter:"blur(12px)",duration:.5,ease:"power3.in",'
                                    f'transformOrigin:"{CX}px {cy}px"}},{t:.3f});')
    chip_in = lambda idn, t: (f'tl.fromTo("#{idn}",{{opacity:0,scale:.75,filter:"blur(10px)",transformOrigin:"100% 50%"}},'
                              f'{{opacity:1,scale:1,filter:"blur(0px)",duration:.55,ease:"back.out(1.8)"}},{t:.3f});'
                              f'tl.fromTo("#{idn} .cl",{{scaleX:0}},{{scaleX:1,duration:.4,ease:"expo.out"}},{t + .25:.3f});')
    t_c1out, t_c2out = t_after - .25, c2e + .1
    jsl = [js, f'push("#pcam",{dur:.2f},1,1.025);', ambient(dur, (1, 1)),
           'tl.set("#gpos",{opacity:0},0);',
           f'tl.fromTo("#far",{{x:20,y:12}},{{x:-30,y:-16,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#near",{{x:80,y:30}},{{x:-120,y:-40,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#soft",{{x:-6}},{{x:6,duration:{dur:.2f},ease:"sine.inOut"}},0);',
           f'tl.fromTo(["#sr2"],{{rotation:0}},{{rotation:38,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo(["#vr2"],{{rotation:0}},{{rotation:-46,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo(["#post","#n1","#n2"],{{y:4}},{{y:-6,duration:{dur:.2f},ease:"sine.inOut"}},0);',
           words_on("#lab", [0.05], .05, .6), 'grow("#lr",.05,.8);',
           words_on("#you", [c1[1]], .06, .5, 10, 8),
           # cause 1: IF YOU CREATE SOME / good karma
           words_on("#c1 .c1w", c1, .06, .55, 26, 12),
           f'tl.fromTo("#c1b",{{scale:1.14,transformOrigin:"50% 60%"}},{{scale:1,duration:.8,ease:"expo.out",immediateRender:false}},{c1[5] - .06:.3f});',
           f'tl.fromTo("#c1b",{{textShadow:"0 0 0px rgba(255,227,0,0)"}},{{textShadow:"0 0 34px rgba(255,227,0,.45)",duration:.7}},{c1[5]:.3f});',
           out_c("#c1", t_c1out, 793, m1), chip_in("k1", t_c1out + .3),
           # the sun blooms where the path arrives; SOMEWHERE / positive.
           f'tl.set(["#sr1","#sr2"],{{opacity:0}},0);tl.to("#sr2",{{opacity:1,duration:.8}},{T["TSUN"]:.3f});',
           f'tl.to("#sr1",{{opacity:1,duration:.1}},{T["TSUN"]:.3f});draw("#sr1 .d",{T["TSUN"]:.3f},1.0);',
           words_on("#p1 .pw", [t_some1], .06, .55, 22, 12),
           words_on("#p2 .pw", [t_pos], .06, .6, 34, 16),
           f'tl.fromTo("#p2",{{scale:1.22,transformOrigin:"50% 60%"}},{{scale:1,duration:.85,ease:"expo.out",immediateRender:false}},{t_pos - .06:.3f});',
           f'tl.fromTo("#p2",{{textShadow:"0 0 0px rgba(255,227,0,0)"}},{{textShadow:"0 0 40px rgba(255,227,0,.5)",duration:.8}},{t_pos:.3f});',
           f'tl.to("#gpos",{{opacity:.7,duration:1}},{t_pos - .2:.3f});',
           f'tl.fromTo("#sweep",{{x:-600,opacity:1}},{{x:1300,opacity:1,duration:1.6,ease:"power1.inOut"}},{t_pos - .1:.3f});',
           # cause 2: BUT IF YOU CREATE SOME / bad karma (the positive branch steps back a little, stays visible)
           f'tl.to(["#post","#posg"],{{opacity:.78,duration:.8}},{T["TDIM"]:.3f});tl.to("#gpos",{{opacity:.35,duration:.8}},{T["TDIM"]:.3f});',
           words_on("#c2 .c2w", c2, .06, .55, 26, 12),
           f'tl.fromTo("#c2b",{{scale:1.14,transformOrigin:"50% 60%"}},{{scale:1,duration:.8,ease:"expo.out",immediateRender:false}},{c2[6] - .06:.3f});',
           out_c("#c2", t_c2out, 1119, m2), chip_in("k2", t_c2out + .3),
           # the void gathers where the second path arrives; SOMEWHERE / negative.
           f'tl.set(["#vr1","#vr2"],{{opacity:0}},0);tl.to("#vr2",{{opacity:1,duration:1.0}},{T["TV"]:.3f});',
           f'tl.to("#vr1",{{opacity:1,duration:.1}},{T["TV"] + .3:.3f});draw("#vr1 .d",{T["TV"] + .3:.3f},1.2);',
           words_on("#n1 .nw", [t_some2], .06, .55, 22, 12),
           words_on("#n2 .nw", [t_neg], .08, .5, 34, 16),
           f'tl.fromTo("#n2",{{scale:1.18,transformOrigin:"50% 40%"}},{{scale:1,duration:.5,ease:"expo.out",immediateRender:false}},{t_neg - .08:.3f});',
           ]
    write(name, body, "\n".join(x for x in jsl if x), dur)
    print("beats", {k: round(v, 2) for k, v in T.items()}, "dur", dur)


if __name__ == "__main__":
    assert PORTRAIT and SAFE_CENTER, "run with GFX_PORTRAIT=1 GFX_SAFE_CENTER=1"
    build(); render("s1_karma"); print(stills("s1_karma", 8))
