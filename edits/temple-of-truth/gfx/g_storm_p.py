"""PORTRAIT (9:16) port of g_storm.py for the Temple Shorts.  Same story, same cue ("storm"), same words, same beats:
the glowing point runs right under a volumetric storm cloud that follows it (RUNNING from that storm cloud / from the anxiety,
THE CLOUD IS ALWAYS GOING TO FOLLOW YOU.), stops and gets rained on (STOP. GET WET.), then the cloud drifts past to the right,
the rain thins and warm yellow light rises behind the point (THAT STORM CLOUD, OVER TIME, IT'S GOING TO keep moving PAST YOU.).
Tall layout (layout space, safe box x 64-888 / y 288-1600, centre x 476): label top-left, the cloud high (centre y 610),
a tall rain column, the ground and the runner at y 1140, headline words stacked below the ground (y 1190-1530) so they never
touch the cloud or the runner.  The four canvases are 1400x2400 at (-220,-100) so after the safe-centre scale they still
cover the whole 1080x1920 frame (no hard canvas edges); drawing coordinates are layout coordinates (ctx translated).
Run: cd gfx && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 /Users/aktorking/.ai-video-editor/venv/bin/python g_storm_p.py"""
import sys, json, math, random; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

GY = 1140          # ground line (layout y)
CX = 476           # centre of the safe box
OX, OY, CVW, CVH = 220, 100, 1400, 2400   # canvas offset / size (covers the full frame after the 0.8447 scale)


def cl01(v):
    return max(0., min(1., v))


def blobs(seed):
    """cloud-local puffs [x, y, r, tone, alpha, phase, speed]; taller and a little narrower than the 16:9 cloud for the tall frame"""
    r = random.Random(seed); far, mid, near = [], [], []
    for _ in range(26):
        x = r.uniform(-470, 470); y = r.uniform(-220, 80) + (abs(x) / 470) ** 2 * 80
        far.append([round(x), round(y), round(r.uniform(150, 250)), round(r.uniform(38, 54)), round(r.uniform(.5, .75), 2),
                    round(r.uniform(0, 6.28), 2), round(r.uniform(.25, .6), 2)])
    HW = 330
    for _ in range(190):
        x = r.uniform(-HW, HW); top = -195 + (abs(x) / HW) ** 2.0 * 150
        y = r.uniform(top, 76); f = cl01((y - top) / (76 - top + 1e-6))
        rad = r.uniform(52, 120) * (1 - .3 * abs(x) / HW) * (1 - .2 * f)
        tone = 100 - f * 48 + r.uniform(-10, 10)
        mid.append([round(x), round(y), round(rad), round(tone), round(r.uniform(.32, .55), 2), round(r.uniform(0, 6.28), 2), round(r.uniform(.3, .8), 2)])
    mid.sort(key=lambda b: b[1])
    for _ in range(30):  # dark, sharper base and hanging scud
        x = r.uniform(-HW * .95, HW * .95)
        near.append([round(x), round(r.uniform(62, 106)), round(r.uniform(40, 80)), round(r.uniform(34, 46)), round(r.uniform(.5, .7), 2),
                     round(r.uniform(0, 6.28), 2), round(r.uniform(.5, 1.1), 2)])
    return dict(far=far, mid=mid, near=near)


def drops(seed, n=430):
    r = random.Random(seed)
    return [[round(r.random(), 4), round(r.random(), 4), round(r.uniform(950, 1400)), round(r.uniform(28, 62)), round(r.uniform(.25, .7), 2)] for _ in range(n)]


def dust(seed, n=80):
    r = random.Random(seed)
    return [[round(r.uniform(0, 1500)), round(r.uniform(760, GY - 8)), round(r.uniform(1.2, 2.8), 1), round(r.uniform(.15, .5), 2), round(r.uniform(.3, .6), 2)] for _ in range(n)]


def bolt(seed, x0):
    r = random.Random(seed); pts = [[x0, -40]]; x, y = x0, -40
    for k in range(7):
        x += (1 if k % 2 else -1) * r.uniform(8, 22) + r.uniform(-4, 4); y += r.uniform(18, 30); pts.append([round(x), round(y)])
    return pts


JSR = r"""
const GY=__GY__,CX=__CX__,OX=__OX__,OY=__OY__,CVW=__CVW__,CVH=__CVH__,BL=__BL__,DR=__DR__,DU=__DU__,FL=__FL__,BO=__BO__,DUR=__DUR__,T0=__T0__,TS=__TS__,TP=__TP__;
const cv=id=>{const c=document.getElementById(id);return c.getContext("2d")};
const cS=cv("cS"),cF=cv("cF"),cM=cv("cM"),cN=cv("cN");
const wipeC=c=>{c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,CVW,CVH);c.setTransform(1,0,0,1,OX,OY)};
const cl=(x,a,b)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)};
const sp=t=>ss(T0,T0+.8,t)*(1-ss(TS-.2,TS+.3,t));
const SC=[];{let s=0;for(let i=0;i<=Math.ceil(DUR*60)+2;i++){SC.push(s);s+=sp(i/60)/60*500}}
const scroll=t=>{const i=Math.floor(t*60),f=t*60-i;return SC[Math.min(i,SC.length-2)]*(1-f)+SC[Math.min(i+1,SC.length-1)]*f};
const P=t=>418+58*ss(T0,TS,t);
const C=t=>{let x=P(t)-26+14*Math.sin(t*.9);x=x+(P(t)-x)*ss(TS-.1,TS+1.2,t);const e=ss(TP,DUR+.9,t);return x+1150*e};
const CY=t=>610+8*Math.sin(t*.7)-90*ss(TP+.4,DUR+.5,t);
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
  const XF=CX+(X-CX)*.7,XN=CX+(X-CX)*1.1;
  // sky: warm light rising behind the point + lightning ambience
  wipeC(cS);
  glow(cS,p,GY,1300,"255,214,60",.36*w);glow(cS,p,GY-40,600,"255,240,170",.28*w);
  if(w>.01){cS.save();cS.globalCompositeOperation="lighter";for(let k=0;k<6;k++){const an=-Math.PI/2+(k-2.5)*.22+.05*Math.sin(t*.6+k),L=1250,hw=.055;
     const bg=cS.createLinearGradient(p,GY,p+Math.cos(an)*L,GY+Math.sin(an)*L);bg.addColorStop(0,`rgba(255,227,90,${.075*w})`);bg.addColorStop(1,"rgba(255,227,90,0)");
     cS.fillStyle=bg;cS.beginPath();cS.moveTo(p,GY);cS.lineTo(p+Math.cos(an-hw)*L,GY+Math.sin(an-hw)*L);cS.lineTo(p+Math.cos(an+hw)*L,GY+Math.sin(an+hw)*L);cS.closePath();cS.fill()}cS.restore()}
  if(f>0){cS.fillStyle=`rgba(225,230,255,${.05*f})`;cS.fillRect(-OX,-OY,CVW,CVH)}
  // far layer (css blur): big soft masses + dust
  wipeC(cF);
  blobsOn(cF,BL.far,XF,Y-40,t,a*.95,1.15,false);
  cF.globalCompositeOperation="lighter";
  for(const q of FL){const d=t-q[0];if(d>=0&&d<.7)glow(cF,XF+q[1]*1.1,Y+q[2]-40,420,"200,210,255",.22*q[3]*(Math.exp(-d*12)))}
  cF.globalCompositeOperation="source-over";
  for(const d of DU){let x=((d[0]-sc*d[4])%1500+1500)%1500-200;cF.fillStyle=`rgba(255,240,200,${d[3]*(.6+.4*s)})`;cF.beginPath();cF.arc(x,d[1],d[2],0,6.2832);cF.fill()}
  // mid layer: the body
  wipeC(cM);
  blobsOn(cM,BL.mid,X,Y,t,a,1.08,true);blobsOn(cM,BL.near,XN,Y+8,t,a*.85,1.08,false);
  cM.globalCompositeOperation="lighter";
  for(const q of FL){const d=t-q[0];if(d>=0&&d<.7){const k=q[3]*(Math.exp(-d*14)+(d>.11?.65*Math.exp(-(d-.11)*15):0));
     glow(cM,X+q[1],Y+q[2],400,"255,236,196",.34*k);glow(cM,X+q[1]+100,Y+q[2]-60,230,"255,244,215",.22*k);glow(cM,X+q[1]-110,Y+q[2]+25,210,"255,244,215",.2*k)}}
  glow(cM,X-250,Y+100,420,"255,214,60",.22*w);
  for(const b of BO){const d=t-b[0];if(d<0||d>.26)continue;const k=Math.exp(-d*16)*(d>.07&&d<.11?.3:1);
     cM.save();cM.strokeStyle=`rgba(255,246,215,${.75*k})`;cM.lineWidth=2.4;cM.shadowColor="rgba(255,227,0,.9)";cM.shadowBlur=26;cM.beginPath();
     b[1].forEach((q,i)=>{const x=X+q[0],y=Y+q[1];i?cM.lineTo(x,y):cM.moveTo(x,y)});cM.stroke();cM.restore()}
  cM.globalCompositeOperation="source-over";
  // near layer: rain, ground, point
  wipeC(cN);
  const top=Y+100,HH=GY-top,slant=.06+.08*s;
  cN.lineCap="round";
  for(let i=0;i<DR.length;i++){const d=DR[i];if(i/DR.length>rn)continue;
     const yy=((d[1]*HH+t*d[2])%HH),y=top+yy,x0=X+(d[0]-.5)*580,x=x0-slant*yy;
     const near=Math.exp(-Math.pow((x-p)/120,2))*ss(TS-.2,TS+.6,t);
     const al=d[4]*cl(rn*1.3,0,1)*ss(0,40,yy)*(1+1.6*near);
     cN.strokeStyle=near>.15?`rgba(255,${238-30*near|0},${200-120*near|0},${Math.min(al,1)})`:`rgba(196,206,224,${al})`;
     cN.lineWidth=1.5+near;cN.beginPath();cN.moveTo(x,y);cN.lineTo(x+slant*d[3],y-d[3]);cN.stroke();
     if(yy>HH-34){const k=(yy-(HH-34))/34;cN.strokeStyle=`rgba(210,220,235,${.45*(1-k)*cl(rn*1.3,0,1)*(1+near)})`;cN.lineWidth=1.3;
        cN.beginPath();cN.ellipse(x,GY+2,3+k*12,1+k*3,0,3.1416,6.2832);cN.stroke()}}
  // ground line + ticks scrolling past (inside the safe box)
  const gg=cN.createLinearGradient(64,0,888,0);const gc=`${255},${255-28*w|0},${255-255*w|0}`;
  gg.addColorStop(0,`rgba(${gc},0)`);gg.addColorStop(.14,`rgba(${gc},${.3+.25*w})`);gg.addColorStop(.86,`rgba(${gc},${.3+.25*w})`);gg.addColorStop(1,`rgba(${gc},0)`);
  cN.fillStyle=gg;cN.fillRect(64,GY,824,2.5);
  for(let k=0;k<10;k++){let x=((k*104-sc)%1040+1040)%1040+0;const e=ss(60,180,x)*(1-ss(770,890,x));
     cN.fillStyle=`rgba(255,255,255,${.24*e})`;cN.fillRect(x,GY+16,2.5,12)}
  // the point: trail, ghosts, glow, core, wet reflection
  const py=GY-16-Math.abs(Math.sin(t*9))*5*s;
  if(s>.02){const tg=cN.createLinearGradient(p-280*s,0,p,0);tg.addColorStop(0,"rgba(255,227,0,0)");tg.addColorStop(1,`rgba(255,227,0,${.85*s})`);
     cN.fillStyle=tg;cN.beginPath();cN.moveTo(p-280*s,py);cN.lineTo(p,py-4.5);cN.lineTo(p,py+4.5);cN.closePath();cN.fill();
     for(let k=1;k<7;k++){cN.fillStyle=`rgba(255,240,170,${.35*s*(1-k/7)})`;cN.beginPath();cN.arc(p-k*38*s,py,5.5-k*.55,0,6.2832);cN.fill()}}
  const pa=ss(.5,1.2,t),wet=ss(TS+.3,TS+1.2,t);
  glow(cN,p,GY+16,170+60*wet,"255,227,0",(.10+.16*wet+.1*w)*pa);
  glow(cN,p,py,120+40*w,"255,227,0",(.55+.25*w)*pa);glow(cN,p,py,38,"255,250,220",.95*pa);
  cN.fillStyle=`rgba(255,255,255,${pa})`;cN.beginPath();cN.arc(p,py,7.5,0,6.2832);cN.fill();
  cN.save();cN.globalAlpha=pa*(.25+.3*wet);cN.translate(p,GY+12);cN.scale(1,.28);glow(cN,0,0,74,"255,240,180",.8);cN.restore();
}
const st={t:0};tl.to(st,{t:DUR,duration:DUR,ease:"none",onUpdate:()=>render(st.t)},0);render(0);
"""


def build(name="storm_p", cue="storm"):
    c = Cue(cue); dur = c.dur
    # cue lookups in exactly the original order (so every beat lands on the same word)
    t_const = c.at("constantly"); t_run = c.at("running"); t_storm, t_cloud = times(c, "storm cloud")
    tr = [c.at("running", after=c.i) for _ in range(4)]
    t_fa = times(c, "from the anxiety")
    t_ra = c.at("running away from that anxiety")
    t_so = c.at("So")
    tf = times(c, "that cloud is always going to follow you")
    t_what = c.at("What"); t_stop = c.at("stop"); tw = times(c, "get wet")
    tsc = times(c, "That storm cloud over time")
    tg = times(c, "it's going to")
    tk = times(c, "keep moving past you")
    T0, TS, TP = t_run - .15, t_stop, tsc[0] + .15
    flashes = [[t_cloud - .05, -120, 0, 1.0], [tr[1] + .1, 140, 20, .55], [t_fa[2] + .2, -60, 40, .7], [t_ra + .45, 150, 10, .6],
               [tf[1], -150, 30, 1.0], [tf[7] + .1, 110, 0, .5], [t_stop + .05, 0, 40, 1.0], [tw[1] + .2, -140, 20, .6]]
    bolts = [[t_cloud - .05, bolt(5, -110)], [tf[1], bolt(9, -150)], [t_stop + .05, bolt(13, 20)]]
    js = JSR
    for k, v in dict(GY=GY, CX=CX, OX=OX, OY=OY, CVW=CVW, CVH=CVH, BL=json.dumps(blobs(21)), DR=json.dumps(drops(4)), DU=json.dumps(dust(8)),
                     FL=json.dumps(flashes), BO=json.dumps(bolts), DUR=f"{dur:.3f}", T0=f"{T0:.3f}", TS=f"{TS:.3f}", TP=f"{TP:.3f}").items():
        js = js.replace(f"__{k}__", str(v))
    cvs = lambda idn, blur: (f'<canvas id="{idn}" width="{CVW}" height="{CVH}" class="a" '
                             f'style="left:{-OX}px;top:{-OY}px;width:{CVW}px;height:{CVH}px;{blur}"></canvas>')
    L, WD = 64, 824               # safe box left / width (centre 476)
    box = lambda idn, top, inner, extra="", cls="": f'<div class="a {cls}" id="{idn}" style="left:{L}px;top:{top}px;width:{WD}px;text-align:center;{extra}">{inner}</div>'
    sh = "text-shadow:0 4px 22px rgba(0,0,0,.6),0 1px 3px rgba(0,0,0,.6);"
    body = [cvs("cS", ""), f'<div class="fs" id="far">{cvs("cF", "filter:blur(7px)")}</div>', f'<div class="fs" id="mid">{cvs("cM", "filter:blur(2.4px)")}</div>',
            f'<div class="fs" id="near">{cvs("cN", "")}</div>',
            label("THE STORM CLOUD", L + 8, 322, "lab", 28, Y),
            f'<div class="rule" id="lr" style="left:{L + 8}px;top:366px;width:290px;transform-origin:left"></div>',
            # A: RUNNING / from that storm cloud -> from the anxiety
            box("la", 1196,
                f'<div class="ar w" id="run" style="display:inline-block;font-size:118px;line-height:1">RUNNING</div>'
                f'<div style="position:relative;height:96px;margin-top:22px">'
                f'<div class="bh y a" id="fs1" style="left:0;top:0;width:{WD}px;font-size:64px;white-space:nowrap">{W("from that storm cloud", "", "f1")}</div>'
                f'<div class="bh y a" id="fs2" style="left:0;top:0;width:{WD}px;font-size:64px;white-space:nowrap">{W("from the anxiety", "", "f2")}</div></div>',
                "line-height:1;" + sh),
            # B: THE CLOUD IS ALWAYS GOING TO / FOLLOW YOU.
            box("lb",
                1210,
                f'<div class="yu w" style="font-size:50px;white-space:nowrap;line-height:1">{W("THE CLOUD IS ALWAYS GOING TO", "", "bw")}</div>'
                f'<div class="yu" style="font-size:118px;white-space:nowrap;line-height:1;margin-top:22px;color:{Y}">'
                f'<span class="bw" style="display:inline-block">FOLLOW</span> <span class="bw" style="display:inline-block">YOU.</span></div>', sh),
            # C: STOP. / GET WET.
            box("lc", 1196,
                f'<div class="ar w" style="font-size:156px;line-height:.95;white-space:nowrap"><span class="cw" style="display:inline-block">STOP.</span></div>'
                f'<div class="ar" style="font-size:114px;line-height:.95;white-space:nowrap;margin-top:18px;color:{Y}">'
                f'<span class="cw" style="display:inline-block">GET</span> <span class="cw" style="display:inline-block">WET.</span></div>', sh),
            # D: THAT STORM CLOUD, OVER TIME, / IT'S GOING TO / keep moving / PAST YOU.
            box("ld0", 1190, W("THAT STORM CLOUD, OVER TIME,", "", "dw") + "<br>" + W("IT'S GOING TO", "", "dw"),
                "font-size:30px;line-height:1.45;white-space:nowrap;color:#D8D6CC;" + sh, "mm"),
            box("ld", 1290,
                f'<span class="ew bh y" style="display:inline-block;font-size:118px">keep</span> <span class="ew bh y" style="display:inline-block;font-size:118px">moving</span>'
                f'<br><span class="ew ar w" style="display:inline-block;font-size:108px;margin-top:20px">PAST</span> '
                f'<span class="ew ar w" style="display:inline-block;font-size:108px;margin-top:20px">YOU.</span>',
                "font-size:118px;line-height:1;white-space:nowrap;" + sh),
            ]
    body = f'<div class="fs" id="pcam" style="transform-origin:{CX}px 900px">{"".join(body)}</div>'
    jsl = [js, f'push("#pcam",{dur:.2f},1,1.04);',
           f'tl.fromTo("#far",{{x:-18,scale:1.04}},{{x:18,scale:1,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#near",{{x:10,y:4}},{{x:-14,y:-4,duration:{dur:.2f},ease:"none"}},0);',
           words_on("#lab", [t_storm - .1], 0, .6), f'grow("#lr",{t_storm - .1:.3f},.8);',
           # A
           f'tl.fromTo("#run",{{opacity:0,x:-80,filter:"blur(16px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:.6,ease:"expo.out"}},{t_run - .06:.3f});',
           ]
    c2 = Cue(cue); tfs = times(c2, "from that storm cloud")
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
    write(name, body, "\n".join(x for x in jsl if x), dur)


if __name__ == "__main__":
    assert PORTRAIT and SAFE_CENTER, "run with GFX_PORTRAIT=1 GFX_SAFE_CENTER=1"
    build(); render("storm_p"); print(stills("storm_p", 8))
