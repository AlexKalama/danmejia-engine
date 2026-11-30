"""PORTRAIT (9:16) explainer for Short s5 (Luang Pi Peem), cue "s5_thief":
"your thought is the thief of happiness, of your own happiness"
  top     YOUR THOUGHT IS (YU white, word by word) / the thief (BH yellow, lands on "thief")
  centre  a warm glowing orb (happiness) in fine line-art rings with slow rays, breathing from frame 0
          on "your thought" a thin cold line-art tendril of shadow creeps in from the left (fine strands over a dark smoky body)
          on "thief" its fine filament fingers close around part of the light and pull it away: a clump of light is drawn out,
          a stream of light particles flows from the orb into the clump and away along the tendril; the orb shrinks and dims,
          a dashed ghost ring keeps the size it had (what was taken)
          HAPPINESS label under the orb on the first "happiness"
  bottom  OF YOUR OWN / HAPPINESS. (YU white, lands on "of your own happiness")
Layout in the safe box x 64-888 / y 288-1600 (centre x 476); GFX_SAFE_CENTER scales it to x 192-888.
Run: cd gfx2 && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 PATH=$HOME/.local/bin:$PATH /Users/aktorking/.ai-video-editor/venv/bin/python g_s5_thief.py"""
import sys, json, random; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

CX, OCY, R0 = 476, 900, 92                     # orb centre and core radius
OX, OY, CVW, CVH = 220, 100, 1400, 2400
L, WD = 64, 824


def pdust(idn, seed, n, blur, op, rmin, rmax):
    r = random.Random(seed)
    c = "".join(f'<circle cx="{r.uniform(-180, 1130):.0f}" cy="{r.uniform(-80, 2240):.0f}" r="{r.uniform(rmin, rmax):.1f}" '
                f'fill="{"#FFFFFF" if r.random() > .3 else Y}" opacity="{r.uniform(.25, 1) * op:.2f}"/>' for _ in range(n))
    return (f'<div class="fs" id="{idn}" style="filter:blur({blur}px)"><svg class="a" style="left:-180px;top:-80px;width:1310px;height:2320px" '
            f'viewBox="-180 -80 1310 2320">{c}</svg></div>')


def parts(seed, n):
    r = random.Random(seed)
    return [[round(r.uniform(0, 1), 3), round(r.uniform(.55, 1.1), 2), round(r.uniform(-1, 1), 2), round(r.uniform(1.6, 3.4), 1),
             round(r.uniform(1.75, 4.5), 3)] for _ in range(n)]


JSR = r"""
const CX=__CX__,OCY=__OCY__,R0=__R0__,OX=__OX__,OY=__OY__,CVW=__CVW__,CVH=__CVH__,PA=__PA__,PB=__PB__,DUR=__DUR__;
const TY=__TY__,TTH=__TTH__,TP=__TP__,TPE=__TPE__,THAP=__THAP__,TOWN=__TOWN__;
const cv=id=>document.getElementById(id).getContext("2d");
const cS=cv("cS"),cF=cv("cF"),cN=cv("cN");
const wipeC=c=>{c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,CVW,CVH);c.setTransform(1,0,0,1,OX,OY)};
const cl=(x,a,b)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)};
const io=p=>p<.5?2*p*p:1-Math.pow(-2*p+2,2)/2;
const kick=(t,t0,k)=>t<t0?0:Math.exp(-(t-t0)*k);
const D=Math.PI/180;
function glow(c,x,y,r,col,a){if(a<=0.003||r<=0)return;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(1,`rgba(${col},0)`);
  c.fillStyle=g;c.beginPath();c.arc(x,y,r,0,6.2832);c.fill()}
function ring(c,x,y,r,col,a,w){if(a<=0.003||r<=0)return;c.strokeStyle=`rgba(${col},${a})`;c.lineWidth=w;c.beginPath();c.arc(x,y,r,0,6.2832);c.stroke()}
// the tendril path (tail on the left edge -> tip at the orb), gently swaying
function P(t){return [[118,1186],[150+8*Math.sin(t*1.2),1080+8*Math.sin(t*1.5)],[176+10*Math.sin(t*1.05+1),924+8*Math.sin(t*1.3)],[336,902]]}
function B(p,s){const u=1-s;return [u*u*u*p[0][0]+3*u*u*s*p[1][0]+3*u*s*s*p[2][0]+s*s*s*p[3][0],u*u*u*p[0][1]+3*u*u*s*p[1][1]+3*u*s*s*p[2][1]+s*s*s*p[3][1]]}
function N(p,s){const a=B(p,Math.max(0,s-.01)),b=B(p,Math.min(1,s+.01));const dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1;return [-dy/l,dx/l]}
const SP=v=>44*Math.pow(1-v,1.4)+3;
function render(t){
  const cr=1-Math.pow(1-ss(TY-.06,TTH+.06,t),2.2);                 // creep
  const grip=ss(TTH-.04,TTH+.4,t);                                   // fingers close on "thief"
  const pp=io(ss(TP,TPE,t));                                         // pull away
  const q=cr*(1-.3*pp)-.03*ss(TPE,DUR,t);                            // tip parameter along the path
  const loss=io(ss(TP,TPE+.2,t));
  const flow=ss(TP-.15,TP+.35,t)*(1-.5*ss(TPE,TPE+1,t));
  const p=P(t),H=B(p,Math.max(q,.001));
  const G0=[CX-44,OCY],rg0=60;const G=[G0[0]+(H[0]+52-G0[0])*pp,G0[1]+(H[1]-6-G0[1])*pp],rg=rg0+(42-rg0)*pp;
  const br=1+.035*Math.sin(t*1.9),Rc=R0*(1-.27*loss)*br,lum=1-.38*loss,on=ss(0,.45,t);
  // ---- soft layer: warm field, rays, the dark smoky body of the tendril
  wipeC(cS);
  glow(cS,CX,OCY,560,"255,200,60",.20*lum*on);glow(cS,CX,OCY,260,"255,232,140",.30*lum*on);
  cS.save();cS.globalCompositeOperation="lighter";const n=18;
  for(let k=0;k<n;k++){const an=k/n*6.2832+t*.07,Lr=(k%2?165:240)*(.8+.2*lum)*(1+.06*Math.sin(t*1.2+k*1.7)),hw=k%2?.022:.03;
    const x0=CX+Math.cos(an)*84,y0=OCY+Math.sin(an)*84;
    const g=cS.createLinearGradient(x0,y0,CX+Math.cos(an)*Lr,OCY+Math.sin(an)*Lr);g.addColorStop(0,`rgba(255,227,90,${.17*lum*on})`);g.addColorStop(1,"rgba(255,227,90,0)");
    cS.fillStyle=g;cS.beginPath();cS.moveTo(x0,y0);cS.lineTo(CX+Math.cos(an-hw)*Lr,OCY+Math.sin(an-hw)*Lr);cS.lineTo(CX+Math.cos(an+hw)*Lr,OCY+Math.sin(an+hw)*Lr);cS.closePath();cS.fill()}
  cS.restore();
  if(q>.01){cS.save();cS.lineCap="round";const M=44;
    for(let i=0;i<M;i++){const v=(i+.5)/M,a=B(p,q*i/M),b=B(p,q*(i+1)/M),wd=2*SP(v)*(.25+.75*ss(.15,.7,cr))+18;
      cS.strokeStyle=`rgba(2,2,5,${.6*ss(0,.35,v)})`;cS.lineWidth=wd;cS.beginPath();cS.moveTo(a[0],a[1]);cS.lineTo(b[0],b[1]);cS.stroke()}
    glow(cS,H[0],H[1],90,"0,0,4",.55*ss(.5,1,q));cS.restore()}
  // ---- blurred layer: bloom of the stolen light and particles
  wipeC(cF);
  // ---- crisp layer
  wipeC(cN);
  // orb core
  glow(cN,CX,OCY,Rc*1.45,"255,236,150",.5*lum*on);
  cN.save();cN.shadowColor="rgba(255,227,0,.9)";cN.shadowBlur=36;
  const cg=cN.createRadialGradient(CX-Rc*.25,OCY-Rc*.3,0,CX,OCY,Rc);cg.addColorStop(0,`rgba(255,252,232,${on})`);cg.addColorStop(.55,`rgba(255,236,140,${.92*on*(.75+.25*lum)})`);
  cg.addColorStop(1,`rgba(255,214,40,${.55*on*lum})`);cN.fillStyle=cg;cN.beginPath();cN.arc(CX,OCY,Rc,0,6.2832);cN.fill();cN.restore();
  // ghost of the size it had
  const gh=ss(TP+.5,TPE+.3,t);if(gh>0){cN.save();cN.setLineDash([4,9]);cN.lineDashOffset=t*8;ring(cN,CX,OCY,R0*br,"255,255,255",.8*gh,2.2);cN.restore()}
  // light bridge (the portion being drawn out) + stolen clump
  if(grip>.01){const d=Math.hypot(G[0]-CX,G[1]-OCY),tf=(1-ss(.35,1,pp))*ss(0,.15,pp);
    if(tf>.01){cN.save();cN.lineCap="round";cN.shadowColor="rgba(255,227,0,.9)";cN.shadowBlur=24;cN.strokeStyle=`rgba(255,240,170,${.7*tf})`;
      cN.lineWidth=26*(1-.7*ss(0,1,pp));cN.beginPath();cN.moveTo(CX-Rc*.6,OCY);cN.quadraticCurveTo((CX+G[0])/2,OCY+6*Math.sin(t*3),G[0],G[1]);cN.stroke();cN.restore()}
    const ca=ss(.05,.5,pp);
    glow(cN,G[0],G[1],rg*2.4,"255,227,0",.55*ca);glow(cN,G[0],G[1],rg*1.1,"255,240,170",.7*ca);cN.fillStyle=`rgba(255,246,200,${.95*ca})`;cN.beginPath();cN.arc(G[0],G[1],rg*.6*(1+.06*Math.sin(t*5)),0,6.2832);cN.fill()}
  // particles A: orb -> clump ; B: clump -> away along the tendril
  if(flow>.01){for(const c of [cF,cN]){const soft=c===cF;
    for(const w of PA){const u=((w[0]+t*w[1]*1.05)%1+1)%1,sa=Math.PI+w[2]*1.1,sx=CX+Math.cos(sa)*Rc*.75,sy=OCY+Math.sin(sa)*Rc*.75;
      const e=u*u*(3-2*u),x=sx+(G[0]-sx)*e,y=sy+(G[1]-sy)*e+w[2]*34*Math.sin(Math.PI*u),a=flow*Math.sin(Math.PI*u);
      if(soft)glow(c,x,y,w[3]*6,"255,227,0",.35*a);else{c.fillStyle=`rgba(255,248,210,${.95*a})`;c.beginPath();c.arc(x,y,w[3],0,6.2832);c.fill()}}
    for(const w of PB){const u=((w[0]+t*w[1]*.6)%1+1)%1,s=q-(q-.14)*u,pt=B(p,Math.max(0,s)),nn=N(p,Math.max(.01,s)),o=w[2]*12*Math.sin(u*9+w[4]),a=flow*ss(0,.12,u)*(1-ss(.55,1,u))*ss(.2,.4,pp);
      const x=pt[0]+nn[0]*o,y=pt[1]+nn[1]*o;
      if(soft)glow(c,x,y,w[3]*5,"255,227,0",.3*a);else{c.fillStyle=`rgba(255,240,170,${.85*a})`;c.beginPath();c.arc(x,y,w[3]*.8,0,6.2832);c.fill()}}}}
  // tendril: fine cold strands over the dark body
  if(q>.01){const M=80;cN.save();cN.lineCap="round";cN.lineJoin="round";cN.shadowColor="rgba(150,166,196,.75)";cN.shadowBlur=7;
    const K=9;
    for(let k=0;k<K;k++){const kn=(k-(K-1)/2)/((K-1)/2),cen=1-Math.abs(kn);let prev=null;
      for(let i=0;i<=M;i++){const v=i/M,s=q*v,pt=B(p,s),nn=N(p,Math.max(.01,s));
        const o=SP(v)*kn*(.25+.75*ss(.15,.7,cr))+5*(1-v)*Math.sin(v*10+t*1.7+k*1.9)+3*(1-v)*Math.sin(v*23-t*2.3+k);
        const x=pt[0]+nn[0]*o,y=pt[1]+nn[1]*o;
        if(prev){cN.strokeStyle=`rgba(212,219,232,${(.3+.6*cen)*ss(0,.32,v)})`;cN.lineWidth=(1+1.1*cen)*(.7+.3*v);cN.beginPath();cN.moveTo(prev[0],prev[1]);cN.lineTo(x,y);cN.stroke()}
        prev=[x,y]}}
    // filament fingers: spread while creeping, wrap the light on "thief", stay closed round the clump while pulling
    const fo=ss(.55,1,cr);
    const F=[[-158,-1],[-134,-1],[-112,-1],[158,1],[132,1]];
    for(let k=0;k<F.length;k++){const th0=F[k][0]*D,sg=F[k][1],wrap=(64-6*k)*D*grip;
      const A=[G[0]+Math.cos(th0)*rg*1.34,G[1]+Math.sin(th0)*rg*1.34];const sway=4*Math.sin(t*2.2+k*1.3);
      cN.strokeStyle=`rgba(218,224,236,${.92*fo})`;cN.lineWidth=1.9;
      cN.beginPath();cN.moveTo(H[0],H[1]);
      const reach=.55+.45*ss(.75,1,cr);const ax=H[0]+(A[0]-H[0])*reach,ay=H[1]+(A[1]-H[1])*reach+sway;
      cN.quadraticCurveTo((H[0]+ax)/2+sg*6,(H[1]+ay)/2-sg*10,ax,ay);
      if(grip>.01){const st=th0,M2=16;for(let i=1;i<=M2;i++){const th=st-sg*wrap*i/M2,r=rg*(1.34-.28*i/M2);cN.lineTo(G[0]+Math.cos(th)*r,G[1]+Math.sin(th)*r+sway*(1-i/M2))}}
      cN.stroke();
      if(grip>.01){const th=th0-sg*wrap,r=rg*1.04;glow(cN,G[0]+Math.cos(th)*r,G[1]+Math.sin(th)*r,8,"220,228,240",.6*grip)}}
    glow(cN,H[0],H[1],18,"200,210,228",.5*fo);cN.restore()}
  if(t>TTH){const d=t-TTH;ring(cN,G0[0],G0[1],rg0+d*200,"210,220,236",.4*Math.exp(-d*3),1.4)}
  if(t>TOWN){const d=t-TOWN;ring(cN,CX,OCY,Rc+20+d*300,"255,227,0",.4*Math.exp(-d*2.4),1.6)}
}
const st={t:0};tl.to(st,{t:DUR,duration:DUR,ease:"none",onUpdate:()=>render(st.t)},0);render(0);
"""


def build(name="s5_thief", cue="s5_thief"):
    c = Cue(cue); dur = c.dur
    h1 = times(c, "your thought is")
    h2 = times(c, "the thief")
    t_hap = c.at("happiness")
    h3 = times(c, "of your own happiness")
    T = dict(TY=h1[0], TTH=h2[1], TP=h2[1] + .36, TPE=h2[1] + 1.75, THAP=t_hap, TOWN=h3[3])

    js = JSR
    for k, v in dict(CX=CX, OCY=OCY, R0=R0, OX=OX, OY=OY, CVW=CVW, CVH=CVH, PA=json.dumps(parts(3, 34)), PB=json.dumps(parts(8, 22)),
                     DUR=f"{dur:.3f}", **{k: f"{v:.3f}" for k, v in T.items()}).items():
        js = js.replace(f"__{k}__", str(v))

    cvs = lambda idn, blur: (f'<canvas id="{idn}" width="{CVW}" height="{CVH}" class="a" '
                             f'style="left:{-OX}px;top:{-OY}px;width:{CVW}px;height:{CVH}px;{blur}"></canvas>')
    sh = "text-shadow:0 4px 22px rgba(0,0,0,.65),0 1px 3px rgba(0,0,0,.6);"
    box = lambda idn, top, inner, extra="", cls="": (f'<div class="a {cls}" id="{idn}" style="left:{L}px;top:{top}px;width:{WD}px;'
                                                     f'text-align:center;white-space:nowrap;{extra}">{inner}</div>')
    sp = lambda t, cls, extra="": f'<span class="{cls}" style="display:inline-block;{extra}">{escape(t)}</span>'
    R = 170
    rsvg = lambda idn, inner: (f'<svg class="a" id="{idn}" viewBox="{-R} {-R} {2 * R} {2 * R}" '
                               f'style="left:{CX - R}px;top:{OCY - R}px;width:{2 * R}px;height:{2 * R}px">{inner}</svg>')
    rings = (rsvg("or1", f'<circle class="ln d" pathLength="1" r="122" stroke="{Y}" stroke-width="1.8" opacity=".8" style="stroke-dasharray:1 1;stroke-dashoffset:1;'
                         f'filter:drop-shadow(0 0 6px rgba(255,227,0,.7))"/>')
             + rsvg("or2", f'<circle r="152" fill="none" stroke="{Y}" stroke-width="2" stroke-linecap="round" stroke-dasharray="1.5 14" opacity=".7"/>'
                           + "".join(f'<path d="M0 -161V-147" stroke="{Y}" stroke-width="2" transform="rotate({a})"/>' for a in (0, 90, 180, 270))))
    body = [amb_html(CX, 900, 1500),
            pdust("far", 17, 150, 2.6, .32, .8, 2.2),
            cvs("cS", "filter:blur(3px)"), '<div class="fs" id="orbs">', rings, '</div>',
            f'<div class="fs" id="soft">{cvs("cF", "filter:blur(5px)")}</div>',
            cvs("cN", ""),
            box("h1", 318, W("YOUR THOUGHT IS", "", "h1w"), f"font-size:76px;line-height:1;{sh}", "yu w"),
            box("h2", 398, sp("the", "h2w bh y") + " " + sp("thief", "h2w bh y"), f"font-size:150px;line-height:1.05;{sh}"),
            box("hl", 1086, sp("HAPPINESS", "hlw"), f"font-size:32px;line-height:1;color:{Y};{sh}", "mm"),
            box("h3", 1240, W("OF YOUR OWN", "", "h3w"), f"font-size:72px;line-height:1;{sh}", "yu w"),
            box("h4", 1322, sp("HAPPINESS.", "h4w yu w"), f"font-size:116px;line-height:1;{sh}"),
            pdust("near", 43, 16, 3.5, .45, 2.5, 4.5)]
    body = f'<div class="fs" id="pcam" style="transform-origin:{CX}px {OCY}px">{"".join(body)}</div>'

    jsl = [js, f'push("#pcam",{dur:.2f},1,1.03);', ambient(dur, (1, 1)),
           f'tl.fromTo("#far",{{x:20,y:12}},{{x:-30,y:-16,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#near",{{x:80,y:30}},{{x:-120,y:-40,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#soft",{{x:-5}},{{x:5,duration:{dur:.2f},ease:"sine.inOut"}},0);',
           f'tl.fromTo("#or2",{{rotation:0}},{{rotation:34,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#or1",{{opacity:0}},{{opacity:1,duration:.3}},0);draw("#or1 .d",0,1.1);',
           f'tl.fromTo("#or2",{{opacity:0}},{{opacity:1,duration:.8}},0);',
           f'tl.to("#orbs",{{opacity:.55,duration:1.2}},{T["TP"]:.3f});',
           words_on("#h1 .h1w", h1, .05, .55, 26, 12),
           words_on("#h2 .h2w", h2, .06, .6, 34, 16),
           f'tl.fromTo("#h2",{{scale:1.18,transformOrigin:"50% 55%"}},{{scale:1,duration:.85,ease:"expo.out",immediateRender:false}},{h2[1] - .06:.3f});',
           f'tl.fromTo("#h2",{{textShadow:"0 0 0px rgba(255,227,0,0)"}},{{textShadow:"0 0 40px rgba(255,227,0,.45)",duration:.8}},{h2[1]:.3f});',
           words_on("#hl .hlw", [t_hap], .05, .5, 14, 8),
           f'tl.to("#hl",{{opacity:0,filter:"blur(8px)",duration:.35,ease:"power2.in"}},{h3[0] - .3:.3f});',
           words_on("#h3 .h3w", h3[:3], .05, .5, 24, 12),
           words_on("#h4 .h4w", [h3[3]], .06, .6, 30, 14),
           f'tl.fromTo("#h4",{{scale:1.14,transformOrigin:"50% 50%"}},{{scale:1,duration:.75,ease:"expo.out",immediateRender:false}},{h3[3] - .06:.3f});',
           f'tl.fromTo(["#h1","#h2"],{{y:0}},{{y:-8,duration:{dur:.2f},ease:"sine.inOut",immediateRender:false}},0);',
           ]
    write(name, body, "\n".join(x for x in jsl if x), dur)
    print("beats", {k: round(v, 2) for k, v in T.items()}, "dur", dur)


if __name__ == "__main__":
    assert PORTRAIT and SAFE_CENTER, "run with GFX_PORTRAIT=1 GFX_SAFE_CENTER=1"
    build(); render("s5_thief"); print(stills("s5_thief", 8))
