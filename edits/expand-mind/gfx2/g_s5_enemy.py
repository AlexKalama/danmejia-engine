"""PORTRAIT (9:16) explainer for Short s5 (Luang Pi Peem), cue "s5_enemy":
"the enemy of your thoughts is happiness. this is in the teaching"
Two opposing forces stacked on one vertical axis:
  top     THE ENEMY OF YOUR THOUGHTS (tracked label, word by word)
          THOUGHTS (YU white) inside a restless cluster of fine scribbled loops and sparks
  centre  a thin vertical gauge axis with a fine-line balance beam on a pivot (appears on "enemy"):
          it wobbles, tilted toward the restless thought end, while thoughts rule
  bottom  happiness. (BH yellow) with a warm glow: on "happiness" the beam swings, the happiness end lifts and glows,
          the whole beam rises up the axis, and the thought loops slow down, fade and still
          a lotus line icon + THE TEACHING label land on "teaching"
Layout in the safe box x 64-888 / y 288-1600 (centre x 476); GFX_SAFE_CENTER scales it to x 192-888.
Run: cd gfx2 && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 PATH=$HOME/.local/bin:$PATH /Users/aktorking/.ai-video-editor/venv/bin/python g_s5_enemy.py"""
import sys, json, random; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

CX, TY, HY = 476, 540, 1290                   # centre column, THOUGHTS centre, happiness centre
AX0, AX1, BY0, BY1, HW = 732, 1176, 1010, 884, 262   # axis span, beam y before / after, beam half width
RX, RY = 348, 146                              # thought-loop orbit ellipse
OX, OY, CVW, CVH = 220, 100, 1400, 2400        # canvases cover the full frame after the safe-centre scale
L, WD = 64, 824


def pdust(idn, seed, n, blur, op, rmin, rmax):
    r = random.Random(seed)
    c = "".join(f'<circle cx="{r.uniform(-180, 1130):.0f}" cy="{r.uniform(-80, 2240):.0f}" r="{r.uniform(rmin, rmax):.1f}" '
                f'fill="{"#FFFFFF" if r.random() > .3 else Y}" opacity="{r.uniform(.25, 1) * op:.2f}"/>' for _ in range(n))
    return (f'<div class="fs" id="{idn}" style="filter:blur({blur}px)"><svg class="a" style="left:-180px;top:-80px;width:1310px;height:2320px" '
            f'viewBox="-180 -80 1310 2320">{c}</svg></div>')


def loops(seed, n=30):
    """thought loops [theta0, radial, orbit speed, loop r, loop freq, alpha, trail, phase]"""
    r = random.Random(seed)
    return [[round(r.uniform(0, 6.283), 3), round(r.uniform(.92, 1.08), 3), round(r.choice((-1, 1)) * r.uniform(.25, .6), 3),
             round(r.uniform(9, 22), 1), round(r.choice((-1, 1)) * r.uniform(5, 9), 2), round(r.uniform(.45, .9), 2),
             round(r.uniform(.5, .95), 2), round(r.uniform(0, 6.283), 2)] for _ in range(n)]


def motes(seed, n=16):
    r = random.Random(seed)
    return [[round(r.uniform(-150, 150), 1), round(r.uniform(0, 1), 3), round(r.uniform(.35, .6), 2), round(r.uniform(1.6, 3.2), 1)] for _ in range(n)]


JSR = r"""
const CX=__CX__,TY=__TY__,HY=__HY__,AX0=__AX0__,AX1=__AX1__,BY0=__BY0__,BY1=__BY1__,HW=__HW__,RX=__RX__,RY=__RY__;
const OX=__OX__,OY=__OY__,CVW=__CVW__,CVH=__CVH__,LP=__LP__,MO=__MO__,DUR=__DUR__;
const TE=__TE__,TT=__TT__,TH=__TH__,TTE=__TTE__;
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
// restless thought time: runs at full speed until "happiness", then slows almost to a stop
const tau=t=>t<TH?t:TH+.07*(t-TH)+.93*(1-Math.exp(-1.5*(t-TH)))/1.5;
function render(t){
  const T=tau(t),hap=ss(TH-.08,TH+.9,t),still=ss(TH,TH+1.7,t);
  const R=(.42+.58*ss(TT-.12,TT+.35,t))*(1-.82*still)*ss(0,.5,t)+.35*kick(t,TT,2.2)*ss(TT-.05,TT,t);
  const sw=io(ss(TH-.05,TH+1.35,t));                       // the swing / lift
  // ---- soft layer: cold haze around THOUGHTS, warm field under happiness, rising motes
  wipeC(cS);
  glow(cS,CX,TY,470,"170,182,206",.10*R+.02);
  const br=1+.05*Math.sin(t*1.7);
  glow(cS,CX,HY,520*br,"255,200,60",.05+.20*hap);glow(cS,CX,HY,230*br,"255,232,140",.04+.26*hap);
  const by=BY0+(BY1-BY0)*sw;
  glow(cS,CX,by,360,"255,220,90",.10*hap*(1+.15*Math.sin(t*2.1)));
  if(hap>.01){for(const m of MO){const u=((m[1]+(t-TH)*m[2])%1+1)%1,y=HY-70-(HY-70-by-40)*u,x=CX+m[0]*(1-.55*u)+6*Math.sin(t*1.3+m[1]*9),
      e=ss(0,.15,u)*(1-ss(.75,1,u))*hap;glow(cS,x,y,m[3]*7,"255,227,0",.30*e);cS.fillStyle=`rgba(255,246,200,${.85*e})`;cS.beginPath();cS.arc(x,y,m[3],0,6.2832);cS.fill()}}
  // ---- blurred layer: a soft echo of the loops (gives them a faint glow)
  wipeC(cF);
  // ---- crisp layer
  wipeC(cN);
  // thought loops: fine scribbled epicycles orbiting the word, a bright spark at each head
  for(const c of [cF,cN]){const soft=c===cF;c.lineCap="round";c.lineJoin="round";
    for(const w of LP){const a=w[5]*(.08+.92*R)*(soft?.6:1);if(a<.01)continue;
      const rl=w[3]*1.25*(1-.45*still),N=30;let px=null,py=null;
      for(let i=0;i<=N;i++){const u=T-w[6]+w[6]*i/N,th=w[0]+w[2]*u,cx=CX+RX*w[1]*Math.cos(th),cy=TY+RY*w[1]*Math.sin(th);
        const x=cx+rl*Math.cos(w[4]*u+w[7]),y=cy+rl*.8*Math.sin(w[4]*u+w[7]);
        if(px!==null){c.strokeStyle=`rgba(226,230,238,${a*(i/N)*(i/N)})`;c.lineWidth=soft?5:1.8;c.beginPath();c.moveTo(px,py);c.lineTo(x,y);c.stroke()}
        px=x;py=y}
      if(!soft){glow(c,px,py,12,"235,240,250",.55*a);c.fillStyle=`rgba(255,255,255,${a})`;c.beginPath();c.arc(px,py,2.2,0,6.2832);c.fill()}}}
  // vertical gauge axis (drawn from the centre outward at the start)
  const ax=io(ss(0,.75,t)),am=(AX0+AX1)/2,ah=(AX1-AX0)/2*ax;
  cN.save();cN.setLineDash([3,10]);cN.lineDashOffset=-t*10;cN.strokeStyle="rgba(255,255,255,.30)";cN.lineWidth=2;
  cN.beginPath();cN.moveTo(CX,am-ah);cN.lineTo(CX,am+ah);cN.stroke();cN.restore();
  for(let y=AX0+12;y<AX1;y+=37){const e=ss(0,.12,ax-Math.abs(y-am)/((AX1-AX0)/2)+.12);if(e<=0)continue;
    cN.strokeStyle=`rgba(255,255,255,${.22*e})`;cN.lineWidth=1.5;cN.beginPath();cN.moveTo(CX-9,y);cN.lineTo(CX+9,y);cN.stroke()}
  // upward chevrons: happiness pushing the balance up
  if(hap>.01){for(let k=0;k<3;k++){const u=((t-TH)*.55+k/3)%1,y=HY-90-(HY-90-by-60)*u,e=ss(0,.2,u)*(1-ss(.7,1,u))*hap;
      cN.strokeStyle=`rgba(255,227,0,${.7*e})`;cN.lineWidth=2.2;cN.beginPath();cN.moveTo(CX-16,y+10);cN.lineTo(CX,y-4);cN.lineTo(CX+16,y+10);cN.stroke()}}
  // the balance beam: appears on "enemy", tilted toward the restless thought end, then swings so the happiness end lifts
  const pb=io(cl((t-TE+.02)/.75,0,1));
  if(pb>0){const ang=(9*(1-sw)-7*sw)*D+R*(3.2*Math.sin(T*2.7)+1.4*Math.sin(T*6.1+1))*D*(1-sw)+.6*D*Math.sin(t*1.4)*sw;
    const ca=Math.cos(ang),sa=Math.sin(ang),hl=HW*pb;
    const lx=CX-hl*ca,ly=by-hl*sa,rx=CX+hl*ca,ry=by+hl*sa;
    cN.save();cN.lineCap="round";cN.shadowColor=`rgba(255,227,0,${.25+.5*hap})`;cN.shadowBlur=10+10*hap;
    cN.strokeStyle=`rgba(255,255,255,${.85})`;cN.lineWidth=2.4;cN.beginPath();cN.moveTo(lx,ly);cN.lineTo(rx,ry);cN.stroke();cN.restore();
    // fine end stops
    const nx=-sa,ny=ca;
    for(const [x,y] of [[lx,ly],[rx,ry]]){cN.strokeStyle="rgba(255,255,255,.6)";cN.lineWidth=1.6;cN.beginPath();cN.moveTo(x-nx*12,y-ny*12);cN.lineTo(x+nx*12,y+ny*12);cN.stroke()}
    if(pb>.85){const e=ss(.85,1,pb);
      // thought end: a cold ring with a tiny restless knot
      ring(cN,lx,ly-26,16,"220,226,238",.8*e*(1-.45*still),1.8);
      for(let k=0;k<2;k++){const ph=T*(7+k*2)+k*3;cN.strokeStyle=`rgba(226,230,238,${.7*e*R})`;cN.lineWidth=1.3;cN.beginPath();
        cN.arc(lx+7*Math.cos(ph),ly-26+6*Math.sin(ph*1.3),7+3*k,ph,ph+4);cN.stroke()}
      cN.strokeStyle=`rgba(255,255,255,${.35*e})`;cN.lineWidth=1.2;cN.beginPath();cN.moveTo(lx,ly);cN.lineTo(lx,ly-10);cN.stroke();
      // happiness end: a warm seed that blooms when it lifts
      cN.strokeStyle=`rgba(255,227,0,${.45*e+.4*hap})`;cN.beginPath();cN.moveTo(rx,ry);cN.lineTo(rx,ry-13);cN.stroke();
      glow(cN,rx,ry-26,40+40*hap,"255,227,0",(.18+.55*hap)*e);
      cN.fillStyle=`rgba(255,240,170,${(.5+.5*hap)*e})`;cN.beginPath();cN.arc(rx,ry-26,6+5*hap,0,6.2832);cN.fill();
      ring(cN,rx,ry-26,13+3*hap,"255,227,0",(.5+.4*hap)*e,1.6);
      if(t>TH){const d=t-TH;ring(cN,rx,ry-26,16+d*120,"255,227,0",.5*Math.exp(-d*2.6),1.4)}}
    // pivot on the axis
    const pa=ss(0,.3,pb);glow(cN,CX,by,34,"255,227,0",.35*pa*(1+hap));ring(cN,CX,by,15,"255,255,255",.75*pa,1.8);
    cN.fillStyle=`rgba(255,227,0,${pa})`;cN.beginPath();cN.arc(CX,by,5.5,0,6.2832);cN.fill();
    cN.strokeStyle=`rgba(255,255,255,${.5*pa})`;cN.lineWidth=1.6;cN.beginPath();cN.moveTo(CX-20,by+34);cN.lineTo(CX,by+15);cN.lineTo(CX+20,by+34);cN.stroke()}
  // ripple from the word happiness
  if(t>TH){const d=t-TH;ring(cN,CX,HY,90+d*420,"255,227,0",.42*Math.exp(-d*2.0),1.8)}
  if(t>TT){const d=t-TT;ring(cN,CX,TY,120+d*380,"220,228,240",.22*Math.exp(-d*2.4)*(1-still),1.4)}
}
const st={t:0};tl.to(st,{t:DUR,duration:DUR,ease:"none",onUpdate:()=>render(st.t)},0);render(0);
"""


def build(name="s5_enemy", cue="s5_enemy"):
    c = Cue(cue); dur = c.dur
    lab = times(c, "the enemy of your thoughts")      # THE ENEMY OF YOUR THOUGHTS (label) + THOUGHTS (big)
    t_hap = c.at("happiness")
    t_this = c.at("this")
    tch = times(c, "the teaching"); t_teach = tch[1]
    T = dict(TE=lab[1], TT=lab[4], TH=t_hap, TTE=t_teach)

    js = JSR
    for k, v in dict(CX=CX, TY=TY, HY=HY, AX0=AX0, AX1=AX1, BY0=BY0, BY1=BY1, HW=HW, RX=RX, RY=RY, OX=OX, OY=OY, CVW=CVW, CVH=CVH,
                     LP=json.dumps(loops(5)), MO=json.dumps(motes(9)), DUR=f"{dur:.3f}", **{k: f"{v:.3f}" for k, v in T.items()}).items():
        js = js.replace(f"__{k}__", str(v))

    cvs = lambda idn, blur: (f'<canvas id="{idn}" width="{CVW}" height="{CVH}" class="a" '
                             f'style="left:{-OX}px;top:{-OY}px;width:{CVW}px;height:{CVH}px;{blur}"></canvas>')
    sh = "text-shadow:0 4px 22px rgba(0,0,0,.65),0 1px 3px rgba(0,0,0,.6);"
    box = lambda idn, top, inner, extra="", cls="": (f'<div class="a {cls}" id="{idn}" style="left:{L}px;top:{top}px;width:{WD}px;'
                                                     f'text-align:center;white-space:nowrap;{extra}">{inner}</div>')
    sp = lambda t, cls, extra="": f'<span class="{cls}" style="display:inline-block;{extra}">{escape(t)}</span>'
    body = [amb_html(CX, 900, 1500),
            pdust("far", 13, 150, 2.6, .32, .8, 2.2),
            cvs("cS", "filter:blur(2px)"), f'<div class="fs" id="soft">{cvs("cF", "filter:blur(6px)")}</div>',
            cvs("cN", ""),
            # label
            box("lab", 298, W("THE ENEMY OF YOUR THOUGHTS", "", "lw"), f"font-size:30px;line-height:1;color:{Y};{sh}", "mm"),
            f'<div class="rule" id="lr" style="left:{CX - 80}px;top:344px;width:160px;transform-origin:center"></div>',
            # the two forces
            box("tw", TY - 56, sp("THOUGHTS", "tww yu w"), f"font-size:112px;line-height:1;{sh}"),
            box("hw", HY - 66, sp("happiness.", "hww bh y"), f"font-size:128px;line-height:1.05;{sh}"),
            # the teaching
            ico("lotus", "lot", CX - 42, 1404, 84, Y, 1.4, "filter:drop-shadow(0 0 8px rgba(255,227,0,.6))"),
            box("tch", 1506, W("THE TEACHING", "", "chw"), f"font-size:36px;line-height:1;color:{Y};{sh}", "mm"),
            '<div class="a" id="sweep" style="left:0;top:-300px;width:420px;height:2600px;opacity:0;mix-blend-mode:screen;filter:blur(36px);'
            'transform:rotate(14deg);background:linear-gradient(90deg,rgba(255,236,150,0),rgba(255,236,150,.12) 50%,rgba(255,236,150,0))"></div>',
            pdust("near", 41, 16, 3.5, .45, 2.5, 4.5)]
    body = f'<div class="fs" id="pcam" style="transform-origin:{CX}px 900px">{"".join(body)}</div>'

    jsl = [js, f'push("#pcam",{dur:.2f},1,1.03);', ambient(dur, (1, 1)),
           f'tl.fromTo("#far",{{x:20,y:12}},{{x:-30,y:-16,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#near",{{x:80,y:30}},{{x:-120,y:-40,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#soft",{{x:-6}},{{x:6,duration:{dur:.2f},ease:"sine.inOut"}},0);',
           words_on("#lab .lw", lab, .05, .55, 18, 10),
           f'tl.fromTo("#lr",{{scaleX:0}},{{scaleX:1,duration:.7,ease:"expo.out"}},{lab[4]:.3f});',
           # THOUGHTS lands on "thoughts", restless micro-jitter until happiness, then cools a touch
           words_on("#tw .tww", [lab[4]], .06, .6, 30, 14),
           f'tl.fromTo("#tw",{{scale:1.16,transformOrigin:"50% 50%"}},{{scale:1,duration:.8,ease:"expo.out",immediateRender:false}},{lab[4] - .06:.3f});',
           f'tl.to("#tw",{{opacity:.72,duration:1.2,ease:"power2.out"}},{t_hap + .2:.3f});',
           # happiness lands, warm
           words_on("#hw .hww", [t_hap], .08, .65, 34, 16),
           f'tl.fromTo("#hw",{{scale:1.2,transformOrigin:"50% 50%"}},{{scale:1,duration:.9,ease:"expo.out",immediateRender:false}},{t_hap - .08:.3f});',
           f'tl.fromTo("#hw",{{textShadow:"0 0 0px rgba(255,227,0,0)"}},{{textShadow:"0 0 44px rgba(255,227,0,.55)",duration:.9}},{t_hap:.3f});',
           f'tl.fromTo("#hw",{{y:0}},{{y:-10,duration:{dur - t_hap - .9:.2f},ease:"sine.inOut",immediateRender:false}},{t_hap + .9:.3f});',
           f'tl.fromTo("#sweep",{{x:-600,opacity:1}},{{x:1300,opacity:1,duration:1.6,ease:"power1.inOut"}},{t_this - .1:.3f});',
           # the teaching
           ico_in("lot", t_teach - .1, .7),
           words_on("#tch .chw", tch, .06, .5, 18, 10),
           f'tl.fromTo("#lot",{{y:0}},{{y:-4,duration:.6,ease:"sine.inOut",immediateRender:false}},{dur - .6:.3f});',
           ]
    write(name, body, "\n".join(x for x in jsl if x), dur)
    print("beats", {k: round(v, 2) for k, v in T.items()}, "dur", dur)


if __name__ == "__main__":
    assert PORTRAIT and SAFE_CENTER, "run with GFX_PORTRAIT=1 GFX_SAFE_CENTER=1"
    build(); render("s5_enemy"); print(stills("s5_enemy", 8))
