"""THE HERO.  Ash: "Most people ... are constantly running from that storm cloud ... running away from that anxiety. So when you're
running away from the anxiety, that cloud is always going to follow you. What you have to do is you have to stop, you have to get
wet. That storm cloud over time, it's going to keep moving past you."
A volumetric storm cloud painted on three canvases (far = big soft blurred masses moving slower, mid = billowing body, near = dark
underside + rain + the ground), internal lightning flicker and a few short internal bolts, rain streaks falling from its belly.
Below it one glowing point of light (the person) runs right with a motion trail while the ground ticks and dust scroll past
(camera tracks him) and the cloud follows: RUNNING / THE CLOUD IS ALWAYS GOING TO FOLLOW YOU.  On "stop" the point stops, the
cloud settles right over it and the rain falls on it (lit drops, splashes, wet reflection): STOP. GET WET.  Then the cloud drifts
past and away to the right, the rain thins out and a warm yellow light rises from the horizon behind the point: keep moving PAST YOU.
Everything is a pure function of the timeline time (seeded data from Python, no Math.random)."""
import sys, json, math, random; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

GY = 770


def blobs(seed):
    """cloud-local puffs [x, y, r, tone, alpha, phase, speed]; mid puffs are drawn top-first so the darker base overlaps the lit tops"""
    r = random.Random(seed); far, mid, near = [], [], []
    for _ in range(26):
        x = r.uniform(-760, 760); y = r.uniform(-120, 70) + (abs(x) / 760) ** 2 * 60
        far.append([round(x), round(y), round(r.uniform(150, 260)), round(r.uniform(38, 54)), round(r.uniform(.5, .75), 2),
                    round(r.uniform(0, 6.28), 2), round(r.uniform(.25, .6), 2)])
    HW = 470
    for _ in range(170):
        x = r.uniform(-HW, HW); top = -112 + (abs(x) / HW) ** 2.2 * 100
        y = r.uniform(top, 66); f = cl01((y - top) / (66 - top + 1e-6))
        rad = r.uniform(50, 125) * (1 - .3 * abs(x) / HW) * (1 - .2 * f)
        tone = 100 - f * 48 + r.uniform(-10, 10)
        mid.append([round(x), round(y), round(rad), round(tone), round(r.uniform(.32, .55), 2), round(r.uniform(0, 6.28), 2), round(r.uniform(.3, .8), 2)])
    mid.sort(key=lambda b: b[1])
    for _ in range(30):  # dark, sharper base and hanging scud
        x = r.uniform(-HW * .95, HW * .95)
        near.append([round(x), round(r.uniform(52, 96)), round(r.uniform(40, 84)), round(r.uniform(34, 46)), round(r.uniform(.5, .7), 2),
                     round(r.uniform(0, 6.28), 2), round(r.uniform(.5, 1.1), 2)])
    return dict(far=far, mid=mid, near=near)


def cl01(v):
    return max(0., min(1., v))


def drops(seed, n=320):
    r = random.Random(seed)
    return [[round(r.random(), 4), round(r.random(), 4), round(r.uniform(900, 1350)), round(r.uniform(26, 58)), round(r.uniform(.25, .7), 2)] for _ in range(n)]


def dust(seed, n=70):
    r = random.Random(seed)
    return [[round(r.uniform(0, 2200)), round(r.uniform(560, GY - 8)), round(r.uniform(1, 2.6), 1), round(r.uniform(.15, .5), 2), round(r.uniform(.3, .6), 2)] for _ in range(n)]


def bolt(seed, x0):
    r = random.Random(seed); pts = [[x0, -40]]; x, y = x0, -40
    for k in range(6):
        x += (1 if k % 2 else -1) * r.uniform(8, 22) + r.uniform(-4, 4); y += r.uniform(18, 30); pts.append([round(x), round(y)])
    return pts


JSR = r"""
const GY=__GY__,BL=__BL__,DR=__DR__,DU=__DU__,FL=__FL__,BO=__BO__,DUR=__DUR__,T0=__T0__,TS=__TS__,TP=__TP__;
const cv=id=>{const c=document.getElementById(id);return c.getContext("2d")};
const cS=cv("cS"),cF=cv("cF"),cM=cv("cM"),cN=cv("cN");
const cl=(x,a,b)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)};
const sp=t=>ss(T0,T0+.8,t)*(1-ss(TS-.2,TS+.3,t));
const SC=[];{let s=0;for(let i=0;i<=Math.ceil(DUR*60)+2;i++){SC.push(s);s+=sp(i/60)/60*640}}
const scroll=t=>{const i=Math.floor(t*60),f=t*60-i;return SC[Math.min(i,SC.length-2)]*(1-f)+SC[Math.min(i+1,SC.length-1)]*f};
const P=t=>700+270*ss(T0,TS,t);
const C=t=>{let x=P(t)-95+22*Math.sin(t*.9);x=x+(P(t)-x)*ss(TS-.1,TS+1.2,t);const e=ss(TP,DUR+.9,t);return x+1500*e};
const CY=t=>372+8*Math.sin(t*.7)-60*ss(TP+.4,DUR+.5,t);
const A=t=>ss(0,1.3,t)*(1-.45*ss(TP+1.2,DUR,t));
const R=t=>(ss(1.5,2.7,t)*.72+.28*ss(TS-.1,TS+.5,t))*(1-ss(TP+.7,TP+2.3,t));
const WM=t=>ss(TP+.2,DUR-.5,t);
const fl=t=>{let f=0;for(const q of FL){const d=t-q[0];if(d>=0&&d<.7)f+=q[3]*(Math.exp(-d*14)+(d>.11?.65*Math.exp(-(d-.11)*15):0))}return Math.min(f,1.2)};
function blobsOn(c,arr,X,Y,t,a,sc,lit){for(const b of arr){const x=X+b[0]*sc+Math.sin(t*b[6]+b[5])*9,y=Y+b[1]*sc+Math.cos(t*b[6]*.8+b[5])*6,
  r=b[2]*sc*(1+.05*Math.sin(t*b[6]*1.3+b[5]*2)),tn=b[3],al=b[4]*a;if(al<=0.003)continue;let g;
  if(lit){const L=Math.min(tn+38,170)|0,D=tn*.62|0;g=c.createRadialGradient(x-r*.22,y-r*.3,r*.05,x,y,r);
    g.addColorStop(0,`rgba(${L},${L},${L+6},${al})`);g.addColorStop(.38,`rgba(${tn},${tn},${tn+5},${al*.9})`);
    g.addColorStop(.72,`rgba(${D},${D},${D+4},${al*.45})`);g.addColorStop(1,`rgba(${D},${D},${D+4},0)`)}
  else{g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${tn},${tn},${tn+5},${al})`);g.addColorStop(.55,`rgba(${tn},${tn},${tn+5},${al*.55})`);
    g.addColorStop(1,`rgba(${tn},${tn},${tn+5},0)`)}
  c.fillStyle=g;c.beginPath();c.arc(x,y,r,0,6.2832);c.fill()}}
function glow(c,x,y,r,col,a){if(a<=0.003)return;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(1,`rgba(${col},0)`);
  c.fillStyle=g;c.beginPath();c.arc(x,y,r,0,6.2832);c.fill()}
function render(t){
  const X=C(t),Y=CY(t),a=A(t),f=fl(t),w=WM(t),p=P(t),s=sp(t),rn=R(t),sc=scroll(t);
  const XF=960+(X-960)*.7,XN=960+(X-960)*1.1;
  // sky: warm light rising behind the point + lightning ambience
  cS.clearRect(0,0,1920,1080);
  glow(cS,p,GY,1250,"255,214,60",.36*w);glow(cS,p,GY-40,560,"255,240,170",.28*w);
  if(w>.01){cS.save();cS.globalCompositeOperation="lighter";for(let k=0;k<6;k++){const an=-Math.PI/2+(k-2.5)*.26+.05*Math.sin(t*.6+k),L=1100,hw=.06;
     const bg=cS.createLinearGradient(p,GY,p+Math.cos(an)*L,GY+Math.sin(an)*L);bg.addColorStop(0,`rgba(255,227,90,${.075*w})`);bg.addColorStop(1,"rgba(255,227,90,0)");
     cS.fillStyle=bg;cS.beginPath();cS.moveTo(p,GY);cS.lineTo(p+Math.cos(an-hw)*L,GY+Math.sin(an-hw)*L);cS.lineTo(p+Math.cos(an+hw)*L,GY+Math.sin(an+hw)*L);cS.closePath();cS.fill()}cS.restore()}
  if(f>0){cS.fillStyle=`rgba(225,230,255,${.05*f})`;cS.fillRect(0,0,1920,1080)}
  // far layer (css blur): big soft masses + dust
  cF.clearRect(0,0,1920,1080);
  blobsOn(cF,BL.far,XF,Y-30,t,a*.95,1.2,false);
  cF.globalCompositeOperation="lighter";
  for(const q of FL){const d=t-q[0];if(d>=0&&d<.7)glow(cF,XF+q[1]*1.1,Y+q[2]-30,420,"200,210,255",.22*q[3]*(Math.exp(-d*12)))}
  cF.globalCompositeOperation="source-over";
  for(const d of DU){let x=((d[0]-sc*d[4])%2200+2200)%2200-140;cF.fillStyle=`rgba(255,240,200,${d[3]*(.6+.4*s)})`;cF.beginPath();cF.arc(x,d[1],d[2],0,6.2832);cF.fill()}
  // mid layer: the body
  cM.clearRect(0,0,1920,1080);
  blobsOn(cM,BL.mid,X,Y,t,a,1.12,true);blobsOn(cM,BL.near,XN,Y+8,t,a*.85,1.12,false);
  cM.globalCompositeOperation="lighter";
  for(const q of FL){const d=t-q[0];if(d>=0&&d<.7){const k=q[3]*(Math.exp(-d*14)+(d>.11?.65*Math.exp(-(d-.11)*15):0));
     glow(cM,X+q[1],Y+q[2],400,"255,236,196",.34*k);glow(cM,X+q[1]+110,Y+q[2]-40,230,"255,244,215",.22*k);glow(cM,X+q[1]-120,Y+q[2]+25,210,"255,244,215",.2*k)}}
  glow(cM,X-360,Y+90,460,"255,214,60",.22*w);
  for(const b of BO){const d=t-b[0];if(d<0||d>.26)continue;const k=Math.exp(-d*16)*(d>.07&&d<.11?.3:1);
     cM.save();cM.strokeStyle=`rgba(255,246,215,${.75*k})`;cM.lineWidth=2.2;cM.shadowColor="rgba(255,227,0,.9)";cM.shadowBlur=26;cM.beginPath();
     b[1].forEach((q,i)=>{const x=X+q[0],y=Y+q[1];i?cM.lineTo(x,y):cM.moveTo(x,y)});cM.stroke();cM.restore()}
  cM.globalCompositeOperation="source-over";
  // near layer: underside, bolts, rain, ground, point
  cN.clearRect(0,0,1920,1080);
  
  const top=Y+88,HH=GY-top,slant=.07+.13*s;
  cN.lineCap="round";
  for(let i=0;i<DR.length;i++){const d=DR[i];if(i/DR.length>rn)continue;
     const yy=((d[1]*HH+t*d[2])%HH),y=top+yy,x0=X+(d[0]-.5)*900,x=x0-slant*yy;
     const near=Math.exp(-Math.pow((x-p)/130,2))*ss(TS-.2,TS+.6,t);
     const al=d[4]*cl(rn*1.3,0,1)*ss(0,40,yy)*(1+1.6*near);
     cN.strokeStyle=near>.15?`rgba(255,${238-30*near|0},${200-120*near|0},${Math.min(al,1)})`:`rgba(196,206,224,${al})`;
     cN.lineWidth=1.3+near;cN.beginPath();cN.moveTo(x,y);cN.lineTo(x+slant*d[3],y-d[3]);cN.stroke();
     if(yy>HH-34){const k=(yy-(HH-34))/34;cN.strokeStyle=`rgba(210,220,235,${.45*(1-k)*cl(rn*1.3,0,1)*(1+near)})`;cN.lineWidth=1.2;
        cN.beginPath();cN.ellipse(x,GY+2,3+k*12,1+k*3,0,3.1416,6.2832);cN.stroke()}}
  // ground line + ticks scrolling past
  const gg=cN.createLinearGradient(140,0,1780,0);const gc=`${255},${255-28*w|0},${255-255*w|0}`;
  gg.addColorStop(0,`rgba(${gc},0)`);gg.addColorStop(.15,`rgba(${gc},${.28+.25*w})`);gg.addColorStop(.85,`rgba(${gc},${.28+.25*w})`);gg.addColorStop(1,`rgba(${gc},0)`);
  cN.fillStyle=gg;cN.fillRect(140,GY,1640,2);
  for(let k=0;k<16;k++){let x=((k*130-sc)%2080+2080)%2080-80;const e=ss(140,320,x)*(1-ss(1600,1780,x));
     cN.fillStyle=`rgba(255,255,255,${.22*e})`;cN.fillRect(x,GY+14,2,10)}
  // the point: trail, ghosts, glow, core, wet reflection
  const py=GY-14-Math.abs(Math.sin(t*9))*5*s;
  if(s>.02){const tg=cN.createLinearGradient(p-340*s,0,p,0);tg.addColorStop(0,"rgba(255,227,0,0)");tg.addColorStop(1,`rgba(255,227,0,${.85*s})`);
     cN.fillStyle=tg;cN.beginPath();cN.moveTo(p-340*s,py);cN.lineTo(p,py-4);cN.lineTo(p,py+4);cN.closePath();cN.fill();
     for(let k=1;k<7;k++){cN.fillStyle=`rgba(255,240,170,${.35*s*(1-k/7)})`;cN.beginPath();cN.arc(p-k*44*s,py,5-k*.5,0,6.2832);cN.fill()}}
  const pa=ss(.5,1.2,t),wet=ss(TS+.3,TS+1.2,t);
  glow(cN,p,GY+16,170+60*wet,"255,227,0",(.10+.16*wet+.1*w)*pa);
  glow(cN,p,py,110+40*w,"255,227,0",(.55+.25*w)*pa);glow(cN,p,py,34,"255,250,220",.95*pa);
  cN.fillStyle=`rgba(255,255,255,${pa})`;cN.beginPath();cN.arc(p,py,6.5,0,6.2832);cN.fill();
  cN.save();cN.globalAlpha=pa*(.25+.3*wet);cN.translate(p,GY+12);cN.scale(1,.28);glow(cN,0,0,70,"255,240,180",.8);cN.restore();
}
const st={t:0};tl.to(st,{t:DUR,duration:DUR,ease:"none",onUpdate:()=>render(st.t)},0);render(0);
"""


def build(name="storm"):
    c = Cue(name); dur = c.dur
    t_const = c.at("constantly"); t_run = c.at("running"); t_storm, t_cloud = times(c, "storm cloud")
    tr = [c.at("running", after=c.i) for _ in range(4)]   # running, running, running, running
    t_fa = times(c, "from the anxiety")
    t_ra = c.at("running away from that anxiety")
    t_so = c.at("So")
    tf = times(c, "that cloud is always going to follow you")
    t_what = c.at("What"); t_stop = c.at("stop"); tw = times(c, "get wet")
    tsc = times(c, "That storm cloud over time")
    tg = times(c, "it's going to")
    tk = times(c, "keep moving past you")
    T0, TS, TP = t_run - .15, t_stop, tsc[0] + .15
    flashes = [[t_cloud - .05, -120, 0, 1.0], [tr[1] + .1, 180, 20, .55], [t_fa[2] + .2, -60, 40, .7], [t_ra + .45, 220, 10, .6],
               [tf[1], -200, 30, 1.0], [tf[7] + .1, 120, 0, .5], [t_stop + .05, 0, 40, 1.0], [tw[1] + .2, -150, 20, .6]]
    bolts = [[t_cloud - .05, bolt(5, -120)], [tf[1], bolt(9, -200)], [t_stop + .05, bolt(13, 20)]]
    js = JSR
    for k, v in dict(GY=GY, BL=json.dumps(blobs(21)), DR=json.dumps(drops(4)), DU=json.dumps(dust(8)), FL=json.dumps(flashes),
                     BO=json.dumps(bolts), DUR=f"{dur:.3f}", T0=f"{T0:.3f}", TS=f"{TS:.3f}", TP=f"{TP:.3f}").items():
        js = js.replace(f"__{k}__", str(v))
    cvs = lambda idn, blur: f'<canvas id="{idn}" width="1920" height="1080" class="a" style="left:0;top:0;width:1920px;height:1080px;{blur}"></canvas>'
    TY = 846
    body = [cvs("cS", ""), f'<div class="fs" id="far">{cvs("cF", "filter:blur(7px)")}</div>', f'<div class="fs" id="mid">{cvs("cM", "filter:blur(2.6px)")}</div>',
            f'<div class="fs" id="near">{cvs("cN", "")}</div>',
            label("THE STORM CLOUD", 130, 100, "lab", 24, Y),
            '<div class="rule" id="lr" style="left:130px;top:138px;width:250px;transform-origin:left"></div>',
            # A: RUNNING  from that storm cloud / from the anxiety
            f'<div class="a cx" id="la" style="top:{TY + 10}px;white-space:nowrap;line-height:1">'
            f'<span class="ar w" id="run" style="display:inline-block;font-size:108px">RUNNING</span>'
            f'<span style="display:inline-block;position:relative;width:640px;height:90px;vertical-align:bottom;text-align:left">'
            f'<span class="bh y a" id="fs1" style="left:28px;bottom:8px;font-size:66px">{W("from that storm cloud", "", "f1")}</span>'
            f'<span class="bh y a" id="fs2" style="left:28px;bottom:8px;font-size:66px">{W("from the anxiety", "", "f2")}</span></span></div>',
            # B: the cloud is always going to follow you
            T("lb", W("THE CLOUD IS ALWAYS GOING TO", "", "bw") + " " + f'<span class="bw" style="display:inline-block;color:{Y}">FOLLOW</span> '
              f'<span class="bw" style="display:inline-block;color:{Y}">YOU.</span>', 0, TY + 34, 1920, 60, "yu w", "center", "white-space:nowrap"),
            # C: STOP. GET WET.
            T("lc", '<span class="cw" style="display:inline-block">STOP.</span> ' + f'<span class="cw" style="display:inline-block;color:{Y}">GET</span> '
              f'<span class="cw" style="display:inline-block;color:{Y}">WET.</span>', 0, TY + 8, 1920, 112, "ar w", "center", "white-space:nowrap"),
            # D: that storm cloud over time, it's going to / keep moving PAST YOU
            T("ld0", W("THAT STORM CLOUD, OVER TIME, IT'S GOING TO", "", "dw"), 0, TY - 16, 1920, 24, "mm", "center", "white-space:nowrap;color:#D8D6CC"),
            T("ld", f'<span class="ew bh y" style="display:inline-block;font-size:112px">keep</span> <span class="ew bh y" style="display:inline-block;font-size:112px">moving</span> '
              + W("PAST YOU.", "ar", "ew"), 0, TY + 26, 1920, 96, "w", "center", "white-space:nowrap;line-height:1"),
            ]
    jsl = [js, f'push("#cam",{dur:.2f},1,1.05);',
           f'tl.fromTo("#far",{{x:-20,scale:1.04}},{{x:20,scale:1,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#near",{{x:12,y:4}},{{x:-16,y:-4,duration:{dur:.2f},ease:"none"}},0);',
           words_on("#lab", [t_storm - .1], 0, .6), f'grow("#lr",{t_storm - .1:.3f},.8);',
           # A
           f'tl.fromTo("#run",{{opacity:0,x:-80,filter:"blur(16px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:.6,ease:"expo.out"}},{t_run - .06:.3f});',
           ]
    # "from that storm cloud" word times (first occurrence)
    c2 = Cue(name); tfs = times(c2, "from that storm cloud")
    jsl += [words_on("#fs1 .f1", tfs, .06, .5),
            f'out("#fs1",{t_fa[0] - .3:.3f},.3);',
            words_on("#fs2 .f2", t_fa, .06, .5),
            *[f'tl.fromTo("#run",{{x:-26,skewX:-10}},{{x:0,skewX:0,duration:.3,ease:"power3.out"}},{t:.3f});' for t in tr],
            f'tl.fromTo("#run",{{x:-26,skewX:-10}},{{x:0,skewX:0,duration:.3,ease:"power3.out"}},{t_ra:.3f});',
            f'out("#la",{t_so - .1:.3f},.4);',
            # B
            words_on("#lb .bw", tf, .06, .5),
            f'tl.fromTo("#lb",{{textShadow:"0 0 0px rgba(255,227,0,0)"}},{{textShadow:"0 0 26px rgba(255,227,0,.35)",duration:.5}},{tf[-1]:.3f});',
            f'out("#lb",{t_stop - .35:.3f},.3);',
            # C
            words_on("#lc .cw", [t_stop, tw[0], tw[1]], .06, .5),
            f'press("#lc",{tw[1] + .05:.3f});',
            f'out("#lc",{tsc[0] - .3:.3f},.35);',
            # D
            words_on("#ld0 .dw", tsc + tg, .04, .5, 10, 8),
            words_on("#ld .ew", tk, .06, .55),
            f'tl.fromTo("#ld .ew:nth-child(1),#ld .ew:nth-child(2)",{{textShadow:"0 0 0px rgba(255,227,0,0)"}},{{textShadow:"0 0 34px rgba(255,227,0,.55)",duration:.8}},{tk[1]:.3f});',
            ]
    write(name, "".join(body), "\n".join(x for x in jsl if x), dur)


if __name__ == "__main__":
    build(); render("storm"); print(stills("storm", 12))
