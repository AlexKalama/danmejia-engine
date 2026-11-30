"""scenes2.py nN [name] : the Short's explainer scenes in the BOOK-DOC style (Dan 2026-11-23: "emulate the same style and fonts ... that we
did in the book ep"). Opaque black paper + grain + vignette, ambient yellow glow and slow push; small letter-spaced yellow labels with a rule;
white YU-Helvetica caps with lowercase BodoniH yellow accent words ("happy", "story" in the book); line icons inside glowing yellow rings;
numbered panels with corner ticks; strike bars; everything centred on the safe column (kit GFX_SAFE_CENTER).
Every word on screen is his, landing on its spoken time (nN/words_out.json).
plan.GFXS = [dict(kind=..., name=..., t0=..., t1=...), ...]  -> gfx/out/<name>.mp4 (kinetic -> .mov overlay)"""
import sys, os, json, re, importlib.util
sys.path.insert(0, "/Users/aktorking/Downloads/danmejia-engine/edits/book-doc/gfx")
import kit; kit.HERE = os.path.dirname(os.path.abspath(__file__))
from gx8 import *
from html import escape
from PIL import ImageFont
N = sys.argv[1]; ONLY = sys.argv[2] if len(sys.argv) > 2 else None; ROOT = os.path.dirname(kit.HERE)
spec = importlib.util.spec_from_file_location("plan", os.path.join(ROOT, N, "plan.py")); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
WO = json.load(open(os.path.join(ROOT, N, "words_out.json")))
nn = lambda x: re.sub(r"[^a-z0-9']", "", x.lower().replace("’", "'"))
CX, SL, SW = 476, 64, 824
FD = "/Users/aktorking/Downloads/danmejia-engine/library/fonts/"
kit.ICONS.update({
    "head": '<path class="ln d" pathLength="1" d="M13.6 22.4v-3.6c-2.2 0-3.6-.7-4-2.2l-1.3-.3.6-1.7-1-.8 1-1.1-.6-1.6C8 6.6 10.8 2.6 15 2.4c3.9-.2 6.6 2.6 6.6 6.4 0 2.8-1.3 4.6-2.9 5.8v7.8"/>',
    "cloud": '<path class="ln d" pathLength="1" d="M7 18.5h10.2a4.1 4.1 0 0 0 .5-8.15A6 6 0 0 0 6.1 9.9 4.3 4.3 0 0 0 7 18.5z"/>',
    "bowl": '<path class="ln d" pathLength="1" d="M3 11.5h18a9 8.5 0 0 1-18 0zM8.5 21h7"/><path class="ln d" pathLength="1" d="M10 8.5c0-1.6.8-2.6 1.6-3.6M13.5 8.5c0-1.6.8-2.6 1.6-3.6"/>',
    "robe": '<path class="ln d" pathLength="1" d="M8.6 3 3 6.2l2.2 5 2.8-1.2V21h8V10l2.8 1.2 2.2-5L15.4 3c-.6 1.8-1.9 2.9-3.4 2.9S9.2 4.8 8.6 3z"/>',
    "moon": '<path class="ln d" pathLength="1" d="M20 14.6A8.5 8.5 0 1 1 9.4 4a7 7 0 0 0 10.6 10.6z"/>',
    "hourglass": '<path class="ln d" pathLength="1" d="M6 3h12M6 21h12M7 3c0 5.2 10 6 10 9s-10 3.8-10 9M17 3c0 5.2-10 6-10 9s10 3.8 10 9"/>',
    "people": '<circle class="ln d" pathLength="1" cx="12" cy="8" r="3.6"/><path class="ln d" pathLength="1" d="M5 20.5c1.2-3.6 3.8-5.4 7-5.4s5.8 1.8 7 5.4"/>',
    "term": '<rect class="ln d" pathLength="1" x="2.5" y="4" width="19" height="16" rx="2"/><path class="ln d" pathLength="1" d="M6.5 9.5l3 2.5-3 2.5M12 15h5"/>',
})


def at(phrase, T0, after=-1e9, end=False):
    toks = [nn(x) for x in phrase.split() if nn(x)]
    for i in range(len(WO) - len(toks) + 1):
        if WO[i]["s"] - T0 < after - .05: continue
        if all(nn(WO[i + j]["w"]) == toks[j] for j in range(len(toks))):
            return round((WO[i + len(toks) - 1]["e"] if end else WO[i]["s"]) - T0, 3)
    raise SystemExit(f"{N}: phrase not found after {after:.2f}: {phrase!r}")


def js_blur(s, t, d=.5, y=22): return f'blurIn("{s}",{max(t, 0):.3f},{d},{y});'
def js_pop(s, t, d=.55): return f'popIn("{s}",{max(t, 0):.3f},{d});'
def js_zoom(s, t, d=.7): return f'zoomIn("{s}",{max(t, 0):.3f},{d});'


def fit(text, font, size, maxw=780, ls=0.0):
    while size > 20:
        f = ImageFont.truetype(FD + font, size)
        if f.getlength(text) + ls * size * len(text) <= maxw: return size
        size -= 2
    return size
fyu = lambda t, s, w=780: fit(t, "YUHelveticaBold.ttf", s, w, -.03)
fbh = lambda t, s, w=760: fit(t, "BodoniHBoldItalic.ttf", s, w, -.02)


def hdr(txt, y, idn="hd"):
    """book-doc label: small letter-spaced yellow caps, a short yellow rule under it"""
    return (label(txt, SL, y, idn, 32, Y, f"width:{SW}px;text-align:center;line-height:1.35;padding:0 40px 0 calc(40px + .24em);box-sizing:border-box")
            + f'<div class="rule" id="{idn}r" style="left:{CX - 120}px;top:{y + 58}px;width:240px;transform-origin:center"></div>')
def hdr_in(t, idn="hd"):
    return f'{js_blur("#" + idn, t, .5, 14)}grow("#{idn}r",{t + .15:.3f},.6);'


def line(idn, parts, y, size, extra=""):
    """one centred line of mixed words: parts = [(text, 'w'|'acc'), ...]; 'acc' = lowercase BodoniH yellow accent, the rest YU white caps"""
    h = []
    for k, (t, kind) in enumerate(parts):
        if kind == "acc": h.append(f'<span class="{idn}w bh y" style="display:inline-block;font-size:{int(size * 1.45)}px;text-shadow:0 0 40px rgba(255,227,0,.35)">{escape(t)}</span>')
        else: h.append(" ".join(f'<span class="{idn}w" style="display:inline-block">{escape(x)}</span>' for x in t.upper().split()))
    return T(idn, " ".join(h), SL, y, SW, size, "yu w", "center", "line-height:1.12;white-space:nowrap;" + extra)


def ring(kind, idn, cx, cy, r=64, col=Y):
    """line icon inside a glowing yellow ring (book-doc phone/apps graphic)"""
    return (f'<div class="a" id="{idn}" style="left:{cx - r}px;top:{cy - r}px;width:{2 * r}px;height:{2 * r}px;border-radius:50%;'
            f'border:2px solid rgba(255,227,0,.85);box-shadow:0 0 24px rgba(255,227,0,.35),inset 0 0 18px rgba(255,227,0,.18);background:rgba(10,10,10,.6)"></div>'
            + ico(kind, idn + "i", cx - r * .55, cy - r * .55, r * 1.1, WH, 1.4))
def ring_in(idn, t):
    return (f'tl.fromTo("#{idn}",{{opacity:0,scale:.5}},{{opacity:1,scale:1,duration:.5,ease:"back.out(2.2)"}},{max(t, 0):.3f});'
            f'draw("#{idn}i .d",{t + .1:.3f},.7);tl.fromTo("#{idn}i",{{opacity:0}},{{opacity:1,duration:.2}},{t + .1:.3f});')


def pnl(idn, x, y, w, h, num):
    return panel(x, y, w, h, idn, f'<div class="a mm y" style="left:24px;top:18px;font-size:22px">{num}</div>'
                 f'<div class="a" style="left:24px;right:24px;top:56px;height:1px;background:rgba(255,227,0,.45)"></div>', top=False)


def words_js(idn, ts, lead=.05):
    return words_on(f"#{idn} .{idn}w", ts, lead, .45, 24, 12)


def tsw(phrase, Tz, after=-1e9):
    """start time of every word of phrase (in order)"""
    t0 = at(phrase, Tz, after); n = len([x for x in phrase.split() if nn(x)])
    i0 = next(i for i in range(len(WO)) if abs(WO[i]["s"] - Tz - t0) < 1e-3)
    return [WO[i0 + k]["s"] - Tz for k in range(n)]


# ---------------------------------------------------------------- scenes (layout centred around y 860 in safe coords)
def chatter(G, Tz):
    a = lambda p, **k: at(p, Tz, **k)
    t1, t2, t3, tn = a("mental chatter"), a("noise"), a("illusions of the mind"), a("not reality")
    sq = "M330 700 C 400 600, 560 860, 620 680 S 400 540, 480 820 S 650 620, 390 680 S 580 880, 440 620 S 640 800, 360 830 S 540 590, 600 850"
    body = [hdr("MENTAL CHATTER", 300), ICO_head("hd2", CX - 230, 450, 460),
            f'<svg class="a" id="sq" viewBox="0 0 1080 1920" style="left:0;top:0;width:1080px;height:1920px;stroke:#FFE300;stroke-width:5;opacity:.95;filter:drop-shadow(0 0 10px rgba(255,227,0,.6))">'
            f'<path class="ln d" pathLength="1" style="stroke-dasharray:1 1" d="{sq}"/></svg>',
            gl("g1", CX, 700, 900),
            line("l2", [("noise,", "acc")], 990, 70), line("l3", [("illusions of the", "w"), ("mind.", "acc")], 1130, 54),
            line("nr", [("not", "w"), ("reality.", "acc")], 1290, 92)]
    js = [hdr_in(max(t1 - .1, 0)), ico_in("hd2", max(t1 - .4, 0), 1.0), 'tl.set("#g1",{opacity:0},0);',
          f'draw("#sq .d",{t1:.3f},{tn - t1:.3f},"none");', words_js("l2", [t2]), words_js("l3", tsw("illusions of the mind", Tz)),
          f'tl.to("#sq",{{x:"+=3",duration:.05,repeat:{int((tn - t1) / .05)},yoyo:true}},{t1:.3f});',
          f'tl.to(["#sq","#l2","#l3"],{{opacity:0,filter:"blur(14px)",duration:.4,ease:"power2.in"}},{tn - .05:.3f});',
          f'tl.to("#hd2",{{stroke:"#FFE300",duration:.3}},{tn:.3f});', f'fadeIn("#g1",{tn:.3f},.4);', words_js("nr", tsw("not reality", Tz, tn - .1)),
          f'press("#nr",{tn + .7:.3f});flash("#g1",{tn + .7:.3f});', 'tl.set("#hd",{opacity:0},0);']
    return body, js


# ---------------------------------------------------------------- N1 v2 (Dan 2026-11-23: v1 head icon + scribble "cartoonish and childish" -> premium concept)
# A volumetric point-cloud head (3D scan look) assembles from dust; on "mental chatter" his own earlier doubts orbit it in 3D rings
# (depth-blurred, motion trails); on "noise" the cloud turns turbulent and a signal line under it goes to static; on "illusions of the mind"
# the head splits into drifting ghost copies; on "This is not reality" everything implodes into one point of light, a shockwave rings out,
# the signal flatlines and the head re-forms still and clean. Deterministic canvas driven by the GSAP timeline (seeded random, no state).
CH2_JS = r"""(()=>{
const D=%DUR%,TM=%TM%,TN=%TN%,TI=%TI%,TTHIS=%TTHIS%,TNOT=%TNOT%,TREAL=%TREAL%;
const cv=document.getElementById("cv"),ctx=cv.getContext("2d");
const off=document.createElement("canvas");off.width=1080;off.height=1920;const oc=off.getContext("2d");
let s=90210;const R=()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const cl=v=>Math.max(0,Math.min(1,v)),ss=(a,b,t)=>{const x=cl((t-a)/(b-a));return x*x*(3-2*x)},eo=x=>x>=1?1:1-Math.pow(2,-10*x);
const hp=new Path2D("M250 460 L262 335 C330 300 352 185 322 112 C292 40 205 8 150 30 C92 52 70 108 76 150 L70 178 L58 204 L34 250 C40 258 50 262 60 264 L57 282 L49 292 L60 302 L52 314 C54 344 78 360 110 358 C148 356 172 342 186 330 L180 400 L176 460 Z");
const m=document.createElement("canvas");m.width=380;m.height=470;const mc=m.getContext("2d");mc.fill(hp);
const img=mc.getImageData(0,0,380,470).data,inside=(x,y)=>{x|=0;y|=0;return x>=0&&y>=0&&x<380&&y<470&&img[(y*380+x)*4+3]>128};
const PX=200,PY=230,CX=476,CY=730,K=1.32;
const halfw=y=>y<340?150*Math.sqrt(Math.max(0,1-((y-190)/178)**2)):72;
function mk(x,y,z,o){const a=R()*6.283,r=520+R()*700;return{x:x-PX,y:y-PY,z:z,sx:Math.cos(a)*r,sy:Math.sin(a)*r*1.3,sz:(R()-.5)*600,d:R()*.4,ph:R()*6.283,
  f1:2+R()*5,f2:2+R()*5,esc:R()<.22,ex:R()-.5,ey:R()-.5,ez:R()-.5,yel:o||R()<.26,o:o}}
const P=[];
while(P.length<2700){const x=R()*380,y=R()*470;if(!inside(x,y))continue;const w=halfw(y),sh=R()<.72;P.push(mk(x,y,(R()<.5?-1:1)*w*(sh?(.8+.2*R()):R()),0))}
let k=0;while(k<760){const x=R()*380,y=R()*470;if(!inside(x,y))continue;let e=false;for(const q of [[5,0],[-5,0],[0,5],[0,-5]])if(!inside(x+q[0],y+q[1]))e=true;if(!e)continue;P.push(mk(x,y,(R()-.5)*26,1));k++}
const WD=["DON'T GO.","WHY?","THESE BALD GUYS?","DOESN'T MAKE ANY SENSE","LOSE YOUR EYEBROWS","WHY?","SLEEP ON THE FLOOR","TRAVELING THE WORLD","DON'T GO.","THIS IS NOT YOU"];
const WO=WD.map((w,i)=>({w:w,r:200+(i%3)*42,tl:-.5+.26*(i%4),ph:i*2.399,sp:.5+.12*(i%3),yo:-90+(i%5)*42,ta:TM+.02+i*.075,y:(i==0||i==1||i==5||i==8)}));
function state(t){
  const A=(.55*ss(TM-.05,TN,t)+.45*ss(TN-.05,TN+.15,t))*(1-ss(TTHIS,TNOT-.05,t));
  const c0=TTHIS+.06,c1=TNOT+.02,imp=Math.pow(cl((t-c0)/(c1-c0)),3),ref=eo(cl((t-c1-.1)/(TREAL+.5-c1))),impE=imp*(1-ref);
  const G=ss(TI-.05,TI+.5,t)*(1-ss(TTHIS-.08,TTHIS+.1,t));
  return{A:A,imp:imp,ref:ref,impE:impE,G:G,yaw:-.62+.5*ss(0,D,t)+A*.05*Math.sin(t*7),c1:c1}}
function head(c,t,S,xo,yo2,yawo,am,mono){
  const yaw=S.yaw+yawo,cy=Math.cos(yaw),sy=Math.sin(yaw),fr=Math.round(t*30);
  for(let i=0;i<P.length;i++){const p=P[i];
    const F=eo(cl((t-p.d*.55)/.75));
    const j=S.A*(p.o?6:10);let x=p.x+Math.sin(t*p.f1*2+p.ph)*j,y=p.y+Math.cos(t*p.f2*2+p.ph*1.3)*j,z=p.z+Math.sin(t*p.f2*1.7+p.ph*.7)*j;
    if(p.esc){const e=S.A*(70+150*(.5+.5*Math.sin(t*1.9+p.ph)));x+=p.ex*e*2.4;y+=p.ey*e*2.2;z+=p.ez*e*2}
    x=p.sx+(x-p.sx)*F;y=p.sy+(y-p.sy)*F;z=p.sz+(z-p.sz)*F;
    const sh=1-S.impE;x*=sh;y*=sh;z*=sh;
    const xr=x*cy-z*sy,zr=x*sy+z*cy,sc=1100/(1100+zr);
    const X=CX+(xo+xr*sc)*K,Y=CY+(yo2+y*sc)*K;
    let a=(.42+.58*cl(1-(zr+160)/320))*am*(p.o?1:.85);
    a*=1-ss(150,236,p.y);if(S.A>.6&&!p.o&&((i*7+fr)%23==0))a*=2.2;
    a*=.35+.65*F;if(a<.02)continue;
    const z2=(p.o?2.8:2.1)*sc*(1+S.imp*.5);
    c.fillStyle=mono?`rgba(255,250,235,${a.toFixed(3)})`:(p.yel?`rgba(255,227,0,${a.toFixed(3)})`:`rgba(255,246,214,${a.toFixed(3)})`);
    c.fillRect(X-z2/2,Y-z2/2,z2,z2)}}
function words(c,t,S,front){
  const fr=Math.round(t*30),cyw=Math.cos(S.yaw*.3),syw=Math.sin(S.yaw*.3);
  c.textAlign="center";c.textBaseline="middle";
  WO.forEach((o,i)=>{if(t<o.ta)return;let vis=1;if(t-o.ta<.2)vis=((fr+i)%2)?1:.15;vis*=1-S.imp;vis*=ss(o.ta,o.ta+.12,t);if(vis<.02)return;
    for(let e=3;e>=0;e--){
      const th=o.ph+o.sp*t+1.7*S.A*(t-TM)-e*.06*(1+2*S.A);const r=o.r*(1-S.impE)*(.6+.4*ss(o.ta,o.ta+.35,t));
      let x=r*Math.cos(th),z=r*Math.sin(th)*Math.cos(o.tl),y=o.yo+r*Math.sin(th)*Math.sin(o.tl)*.5;
      const xr=x*cyw-z*syw,zr=x*syw+z*cyw;if((zr<0)!=front)return;const sc=1100/(1100+zr);
      const a=vis*(e?(.22/e)*S.A:1)*(.28+.72*cl(1-(zr+260)/520));
      c.font=`${Math.round(29*sc)}px YU`;c.letterSpacing=`${(3*sc).toFixed(1)}px`;
      c.filter=zr>40?`blur(${Math.min(5,zr/60).toFixed(1)}px)`:"none";
      c.fillStyle=o.y?`rgba(255,227,0,${a.toFixed(3)})`:`rgba(255,255,255,${a.toFixed(3)})`;
      const hw=c.measureText(o.w).width/2+6;c.fillText(o.w,Math.max(64+hw,Math.min(888-hw,CX+xr*sc*K)),CY+(y*sc-20)*K)}
    c.filter="none"})}
function wave(c,t,S){
  const rev=ss(TM,TM+.6,t);if(rev<=0)return;const y0=1068,x0=CX-366,x1=CX+366,fr=Math.round(t*30);
  const amp=4+64*S.A*(1-S.impE),calm=S.ref*3.5;c.beginPath();
  for(let i=0;i<=220;i++){const u=i/220;if(Math.abs(u-.5)>rev*.5)continue;const x=x0+(x1-x0)*u,env=Math.sin(Math.PI*u);
    let n=Math.sin(i*12.9898+fr*78.233)*43758.5453;n=(n-Math.floor(n))*2-1;
    const v=(Math.sin(x*.031+t*9)*.45+Math.sin(x*.083-t*13)*.25+n*.55*S.A)*amp*env+Math.sin(x*.02-t*2.6)*calm*env;
    (i&&Math.abs((i-1)/220-.5)<=rev*.5)?c.lineTo(x,y0+v):c.moveTo(x,y0+v)}
  c.lineCap="round";c.lineJoin="round";c.strokeStyle="rgba(255,227,0,.95)";c.lineWidth=2.6;
  c.filter="blur(7px)";c.globalAlpha=.8;c.stroke();c.filter="none";c.globalAlpha=1;c.stroke()}
function frame(c,t,S){
  const op=ss(TM-.05,TM+.4,t)*(1-.45*S.impE),bx0=CX-350,bx1=CX+350,by0=CY-320,by1=CY+300,L=34,ex=18*(1-eo(cl((t-TM)/.6)))+8*S.A*Math.sin(t*23)*.3-10*S.ref;
  if(op<=0)return;c.strokeStyle=`rgba(255,227,0,${(.75*op).toFixed(3)})`;c.lineWidth=2.5;
  [[bx0-ex,by0-ex,1,1],[bx1+ex,by0-ex,-1,1],[bx0-ex,by1+ex,1,-1],[bx1+ex,by1+ex,-1,-1]].forEach(q=>{c.beginPath();c.moveTo(q[0],q[1]+q[3]*L);c.lineTo(q[0],q[1]);c.lineTo(q[0]+q[2]*L,q[1]);c.stroke()});
  if(t>TN&&t<TTHIS){const u=((t-TN)/.85)%1,y=by0+(by1-by0)*u;const g=c.createLinearGradient(0,y-40,0,y+2);g.addColorStop(0,"rgba(255,227,0,0)");g.addColorStop(1,`rgba(255,227,0,${(.22*S.A).toFixed(3)})`);
    c.fillStyle=g;c.fillRect(bx0,y-40,bx1-bx0,42);c.fillStyle=`rgba(255,240,170,${(.55*S.A).toFixed(3)})`;c.fillRect(bx0,y,bx1-bx0,1.5)}}
function burst(c,t,S){
  if(S.imp>0&&S.ref<1){const r=14+90*S.imp,g=c.createRadialGradient(CX,CY,0,CX,CY,r*2.4);const a=S.imp*(1-S.ref);
    g.addColorStop(0,`rgba(255,255,240,${a})`);g.addColorStop(.25,`rgba(255,227,0,${(.8*a).toFixed(3)})`);g.addColorStop(1,"rgba(255,227,0,0)");c.fillStyle=g;c.fillRect(CX-r*2.4,CY-r*2.4,r*4.8,r*4.8)}
  const u=cl((t-S.c1)/.75);if(u>0&&u<1){const r=30+760*eo(u),a=(1-u)*(1-u);
    c.strokeStyle=`rgba(255,227,0,${(.9*a).toFixed(3)})`;c.lineWidth=3+10*(1-u);c.filter="blur(6px)";c.beginPath();c.arc(CX,CY,r,0,6.283);c.stroke();c.filter="none";
    c.lineWidth=2;c.strokeStyle=`rgba(255,255,245,${a.toFixed(3)})`;c.beginPath();c.arc(CX,CY,r,0,6.283);c.stroke();
    const f=cl(1-(t-S.c1)/.22);if(f>0){c.fillStyle=`rgba(255,250,225,${(.05*f).toFixed(3)})`;c.fillRect(0,0,1080,1920)}}}
function draw(t){
  const S=state(t);ctx.clearRect(0,0,1080,1920);oc.clearRect(0,0,1080,1920);
  ctx.globalCompositeOperation="lighter";words(ctx,t,S,false);
  oc.globalCompositeOperation="lighter";
  if(S.G>.01){const g=eo(S.G);head(oc,t,S,-130*g,-6*g,.55*g,.34*S.G,1);head(oc,t,S,130*g,6*g,-.55*g,.34*S.G,1)}
  head(oc,t,S,0,0,0,1,0);
  ctx.filter="blur(9px)";ctx.globalAlpha=.85;ctx.drawImage(off,0,0);ctx.filter="none";ctx.globalAlpha=1;ctx.drawImage(off,0,0);
  frame(ctx,t,S);wave(ctx,t,S);words(ctx,t,S,true);burst(ctx,t,S);ctx.globalCompositeOperation="source-over"}
const o={v:0};draw(0);tl.to(o,{v:D,duration:D,ease:"none",onUpdate:()=>draw(o.v)},0);
})();"""


def chatter2(G, Tz):
    a = lambda p, **k: at(p, Tz, **k)
    dur = round(G["t1"] - G["t0"], 3)
    tm, tn, ti, tthis = a("mental chatter"), a("noise"), a("illusions of the mind"), a("this is not reality")
    tnot, treal = a("not reality", after=ti), a("reality", after=ti)
    js_c = CH2_JS
    for k_, v_ in dict(DUR=dur, TM=tm, TN=tn, TI=ti, TTHIS=tthis, TNOT=tnot, TREAL=treal).items(): js_c = js_c.replace(f"%{k_}%", f"{v_:.3f}")
    body = [gl("g1", CX, 730, 1000), '<canvas class="a" id="cv" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>',
            hdr("MENTAL CHATTER", 300),
            line("l2", [("noise,", "acc")], 1112, 84), line("l3", [("illusions of the", "w"), ("mind.", "acc")], 1238, 56),
            line("nr", [("not", "w"), ("reality.", "acc")], 1118, 104)]
    js = ['tl.set("#g1",{opacity:0},0);', js_c, hdr_in(max(tm - .1, 0)),
          words_js("l2", [tn]),
          f'tl.to("#l2",{{keyframes:[{{x:6,duration:.04}},{{x:-5,duration:.04}},{{x:4,duration:.04}},{{x:-2,duration:.04}},{{x:0,duration:.06}}]}},{tn + .08:.3f});',
          words_js("l3", tsw("illusions of the mind", Tz)),
          f'tl.fromTo("#l3 .l3w:last-child",{{textShadow:"0 0 40px rgba(255,227,0,.35)"}},{{textShadow:"-14px 0 10px rgba(255,227,0,.35),14px 0 10px rgba(255,255,255,.25)",duration:.5,ease:"sine.inOut",yoyo:true,repeat:1}},{a("mind", after=ti) + .05:.3f});',
          f'tl.to(["#l2","#l3"],{{opacity:0,y:-8,filter:"blur(14px)",duration:.3,ease:"power2.in"}},{tthis + .02:.3f});',
          words_js("nr", tsw("not reality", Tz, tnot - .1)),
          f'fadeIn("#g1",{tnot + .05:.3f},.4);press("#nr",{treal + .45:.3f});flash("#g1",{treal + .45:.3f});', 'tl.set("#hd",{opacity:0},0);']
    return body, js


def ICO_head(idn, x, y, s):
    return ico("head", idn, x, y, s, WH, .55, "filter:drop-shadow(0 0 14px rgba(255,255,255,.25))")


def suffer(G, Tz):
    a = lambda p, **k: at(p, Tz, **k)
    tl_, td = a("life is suffering"), a("desire")
    tm1 = a("is making you suffer", after=td); tg = a("greed", after=tm1); tm2 = a("is making you suffer", after=tg)
    cy = 820
    body = [gl("g1", CX, cy, 800), line("l1", [("life is", "w"), ("suffering.", "acc")], 330, 70),
            f'<div class="a" id="core" style="left:{CX - 150}px;top:{cy - 150}px;width:300px;height:300px;border-radius:50%;border:2px solid rgba(255,227,0,.9);'
            f'box-shadow:0 0 50px rgba(255,227,0,.35),inset 0 0 40px rgba(255,227,0,.15);background:rgba(10,10,10,.55)"></div>',
            T("ct", '<span class="bh y" style="text-shadow:0 0 40px rgba(255,227,0,.4)">suffer</span>', CX - 150, cy - 62, 300, fbh("suffer", 100, 250), "", "center"),
            ring("heart", "r1", 190, 1160, 74), label("DESIRE", 40, 1262, "lb1", 30, WH, "width:300px;text-align:center"),
            ring("dollar", "r2", 762, 1160, 74), label("GREED", 612, 1262, "lb2", 30, WH, "width:300px;text-align:center"),
            f'<svg class="a" id="a1" viewBox="0 0 1080 1920" style="left:0;top:0;width:1080px;height:1920px;stroke:#FFE300;stroke-width:3">'
            f'<path class="ln d" pathLength="1" style="stroke-dasharray:1 1" d="M240 1090 C 270 980, 330 950, {CX - 110} {cy + 110}"/></svg>',
            f'<svg class="a" id="a2" viewBox="0 0 1080 1920" style="left:0;top:0;width:1080px;height:1920px;stroke:#FFE300;stroke-width:3">'
            f'<path class="ln d" pathLength="1" style="stroke-dasharray:1 1" d="M712 1090 C 682 980, 622 950, {CX + 110} {cy + 110}"/></svg>',
            line("l4", [("is making you", "w"), ("suffer.", "acc")], 1380, 50)]
    js = ['tl.set("#g1",{opacity:0},0);', words_js("l1", tsw("life is suffering", Tz)),
          f'tl.fromTo("#core",{{opacity:0,scale:.4}},{{opacity:1,scale:1,duration:.7,ease:"expo.out"}},{tl_ + .3:.3f});', js_zoom("#ct", tl_ + .45, .6), f'fadeIn("#g1",{tl_ + .5:.3f},.6);',
          ring_in("r1", td - .1), js_blur("#lb1", td - .05, .45, 12), f'draw("#a1 .d",{tm1:.3f},.8,"expo.out");',
          f'press("#core",{tm1 + .7:.3f});flash("#g1",{tm1 + .7:.3f});', words_js("l4", tsw("is making you suffer", Tz, td)),
          ring_in("r2", tg - .1), js_blur("#lb2", tg - .05, .45, 12), f'draw("#a2 .d",{tm2:.3f},.8,"expo.out");',
          f'press("#core",{tm2 + .7:.3f});flash("#g1",{tm2 + .7:.3f});',
          f'tl.to("#core",{{boxShadow:"0 0 90px rgba(255,227,0,.55), inset 0 0 60px rgba(255,227,0,.3)",duration:.6,yoyo:true,repeat:3}},{tm1 + .8:.3f});']
    return body, js


def simple(G, Tz):
    a = lambda p, **k: at(p, Tz, **k)
    ts, te, tf, tc, tp = a("simple life"), a("everything is provided"), a("my food"), a("clothing"), a("15 amazing people")
    body = [gl("g1", CX, 800, 900), line("l1", [("simple", "acc"), ("life,", "w")], 300, 84),
            line("l2", [("everything is provided,", "w")], 450, 42),
            pnl("p1", 96, 560, 360, 330, "01"), ring("bowl", "r1", 276, 690, 70), T("t1", "MY FOOD,", 96, 800, 360, 44, "yu w", "center"),
            pnl("p2", 496, 560, 360, 330, "02"), ring("robe", "r2", 676, 690, 70), T("t2", "MY CLOTHING.", 496, 800, 360, 44, "yu w", "center"),
            ICO("check", "k1", 380, 580, 50), ICO("check", "k2", 780, 580, 50),
            "".join(ico("people", f"pp{i}", 196 + (i % 5) * 120, 960 + (i // 5) * 104, 84, Y, 1.6, "filter:drop-shadow(0 0 8px rgba(255,227,0,.5))") for i in range(15)),
            line("l3", [("15 amazing", "w"), ("people,", "acc")], 1290, 64)]
    js = ['tl.set("#g1",{opacity:0},0);', words_js("l1", [ts - .25, ts + .2]), f'fadeIn("#g1",{ts:.3f},.6);', words_js("l2", tsw("everything is provided", Tz)),
          panel_in("p1", tf - .3), ring_in("r1", tf - .15), js_blur("#t1", tf - .05, .45, 12), f'draw("#k1 .d",{tf + .4:.3f},.45,"expo.out");',
          panel_in("p2", tc - .35), ring_in("r2", tc - .25), js_blur("#t2", tc - .15, .45, 12), f'draw("#k2 .d",{tc + .3:.3f},.45,"expo.out");',
          'tl.set(["#k1","#k2"],{opacity:1},0);',
          f'tl.fromTo("[id^=pp]",{{opacity:0,scale:.3,y:20}},{{opacity:1,scale:1,y:0,duration:.4,ease:"back.out(2.4)",stagger:.05}},{tp - .1:.3f});',
          f'draw("[id^=pp] .d",{tp - .1:.3f},.6);', words_js("l3", tsw("15 amazing people", Tz)), f'flash("#g1",{tp + .4:.3f});']
    return body, js


def ICO(kind, idn, x, y, s, col=Y, sw=2.2):
    return ico(kind, idn, x, y, s, col, sw)


def ident(G, Tz):
    """book-doc 'missing' graphic: panel 01 (struck, X) not-equal panel 02 (check), then the line with its accent word"""
    a = lambda p, **k: at(p, Tz, **k)
    to, ti, tt, tf = a("overthinking problem"), a("identification problem"), a("taking their thoughts"), a("as facts")
    body = [gl("g1", CX, 760, 900), hdr("IT'S NOT THAT THEY HAVE", 300),
            pnl("p1", 96, 430, 760, 230, "01"), ICO("x", "x1", 800, 444, 40, WH, 2), line("o1", [("an overthinking problem,", "w")], 540, 52, "left:96px;width:760px"),
            strk("s1", 150, 568, 650),
            T("ne", "≠", SL, 690, SW, 110, "me y", "center", "text-shadow:0 0 30px rgba(255,227,0,.6)"),
            pnl("p2", 96, 840, 760, 260, "02"), ICO("check", "c2", 800, 854, 40),
            line("o2", [("an", "w"), ("identification", "acc")], 920, 50, "left:96px;width:760px"), line("o3", [("problem.", "w")], 1015, 50, "left:96px;width:760px"),
            line("l5", [("they're taking their", "w")], 1180, 50), line("l6", [("thoughts as", "w"), ("facts.", "acc")], 1260, 64)]
    js = ['tl.set("#g1",{opacity:0},0);', hdr_in(max(to - 1.3, 0)), panel_in("p1", to - .5), words_js("o1", tsw("an overthinking problem", Tz)),
          strike_js("s1", ti - .5), f'draw("#x1 .d",{ti - .5:.3f},.4);', f'dim("#o1",{ti - .4:.3f},.35,.45);',
          js_pop("#ne", ti - .45, .5), panel_in("p2", ti - .4), words_js("o2", tsw("an identification", Tz, to + .3)), words_js("o3", tsw("problem", Tz, ti)),
          f'draw("#c2 .d",{ti + .6:.3f},.45);', f'fadeIn("#g1",{ti:.3f},.6);',
          words_js("l5", tsw("they're taking their", Tz, ti)), words_js("l6", tsw("thoughts as facts", Tz, ti)), f'press("#l6",{tf + .5:.3f});flash("#g1",{tf + .5:.3f});']
    return body, js


def days(G, Tz):
    a = lambda p, **k: at(p, Tz, **k)
    t45 = a("45 days of change"); tc = a("change", after=t45); tm = a("meditation", after=tc); td = a("dhamma", after=tm); tw = a("wisdom", after=td)
    cells = "".join(f'<div class="a" id="dc{i}" style="left:{134 + (i % 9) * 78}px;top:{520 + (i // 9) * 62}px;width:62px;height:46px;border-radius:7px;'
                    f'border:1.5px solid rgba(255,227,0,.5);background:rgba(255,227,0,0)"></div>' for i in range(45))
    rows = [("change", "spark", tc), ("meditation", "lotus", tm), ("dhamma", "book", td), ("wisdom", "eye", tw)]
    rh = "".join(ring(ic, f"rr{k}", 150 + k * 216 + 30, 1000, 62) + label(w.upper(), 150 + k * 216 + 30 - 110, 1080, f"rl{k}", 26, WH, "width:220px;text-align:center")
                 for k, (w, ic, _) in enumerate(rows))
    body = [gl("g1", CX, 700, 900), hdr("DAYS OF CHANGE", 300),
            f'<div class="a me y" id="num" style="left:64px;top:340px;width:824px;font-size:150px;text-align:center;line-height:1;text-shadow:0 0 40px rgba(255,227,0,.4)">0</div>',
            cells, rh, line("l9", [("of", "w"), ("wisdom.", "acc")], 1200, 70)]
    js = ['tl.set("#g1",{opacity:0},0);', 'tl.set("#hd",{opacity:0},0);', hdr_in(tc - .1), js_blur("#num", t45 - .3, .4), f'count("#num",0,45,{t45 - .1:.3f},.9,"","",0,false);',
          f'fadeIn("#g1",{t45:.3f},.5);',
          f'tl.fromTo("[id^=dc]",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.25,ease:"back.out(2)",stagger:.012}},{t45 - .25:.3f});',
          f'tl.to("[id^=dc]",{{background:"rgba(255,227,0,.95)",borderColor:"rgba(255,227,0,1)",boxShadow:"0 0 12px rgba(255,227,0,.5)",duration:.12,stagger:.019}},{t45 - .1:.3f});']
    for k, (_, _, t) in enumerate(rows): js += [ring_in(f"rr{k}", t - .15), js_blur(f"#rl{k}", t - .08, .45, 12)]
    js += [words_js("l9", tsw("of wisdom", Tz, td)), f'flash("#g1",{tw + .3:.3f});']
    return body, js


def program(G, Tz):
    a = lambda p, **k: at(p, Tz, **k)
    te, tn = a("evil thought came"), a("this is not me")
    tt = a("these thoughts are not me"); tp = a("mental program"); tr = a("running your life")
    lines = [("THESE THOUGHTS ARE NOT ME", tt, "01"), ("A MENTAL PROGRAM", tp - .1, "02"), ("RUNNING YOUR LIFE", tr, "03")]
    term = "".join(f'<div class="a mm" id="tl{k}" style="left:120px;top:{1150 + k * 74}px;width:720px;font-size:30px;color:{Y if k == 1 else "#EDEDED"};'
                   f'white-space:nowrap;overflow:hidden;letter-spacing:.14em"><span style="color:{Y};opacity:.7">{num}&nbsp;&nbsp;</span>{escape(s)}</div>'
                   for k, (s, _, num) in enumerate(lines))
    body = [gl("g1", CX, 620, 800), line("l1", [("evil", "acc"), ("thought came.", "w")], 290, 64), strk("s1", CX - 300, 330, 600),
            ICO_head("hd2", CX - 200, 430, 400), ico("cloud", "ev", 640, 470, 190, "#9A9A94", 1.4),
            line("nm", [("this is not", "w"), ("me.", "acc")], 900, 72),
            pnl("tm", 80, 1080, 792, 330, "PROGRAM"), term]
    js = ['tl.set("#g1",{opacity:0},0);', ico_in("hd2", max(te - .7, 0), 1.0), words_js("l1", tsw("evil thought came", Tz)),
          f'tl.fromTo("#ev",{{x:220,opacity:0}},{{x:-290,opacity:1,duration:1.2,ease:"power2.out"}},{te - .05:.3f});', f'draw("#ev .d",{te - .05:.3f},.8);',
          f'tl.to("#ev",{{x:"-=4",duration:.05,repeat:{max(int((tn - te - 1.15) / .05), 1)},yoyo:true}},{te + 1.15:.3f});',
          strike_js("s1", tn - .02), f'dim("#l1",{tn + .05:.3f},.3,.45);',
          f'tl.to("#ev",{{x:260,opacity:0,filter:"blur(10px)",duration:.55,ease:"power3.in"}},{tn + .15:.3f});',
          f'tl.to("#hd2",{{stroke:"#FFE300",duration:.3}},{tn + .3:.3f});', f'fadeIn("#g1",{tn + .3:.3f},.4);', words_js("nm", tsw("this is not me", Tz)),
          panel_in("tm", tt - .4)]
    for k, (_, t, _) in enumerate(lines):
        js.append(f'tl.fromTo("#tl{k}",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:.9,ease:"steps(24)"}},{t - .05:.3f});')
    return body, js


def critic(G, Tz):
    a = lambda p, **k: at(p, Tz, **k)
    te, t1, t2, t3, ti = a("enemy every day"), a("why are you doing this"), a("you shouldn't do that"), a("you should do this"), a("it's impossible")
    bub = lambda idn, x, y, w, txt, num: (pnl(idn, x, y, w, 170, num) + T(idn + "t", txt, x + 24, y + 78, w - 48, 44, "yu w", "left", "line-height:1.08"))
    body = [gl("g1", CX, 820, 800), line("l1", [("an", "w"), ("enemy", "acc"), ("every day", "w")], 290, 64),
            ICO_head("h", CX - 150, 640, 300),
            bub("b1", 70, 420, 500, "WHY ARE YOU<br>DOING THIS?", "01"), bub("b2", 380, 980, 500, "YOU SHOULDN'T<br>DO THAT.", "02"),
            bub("b3", 70, 1180, 500, "YOU SHOULD<br>DO THIS.", "03"),
            line("im", [("it's", "w"), ("impossible", "acc")], 1400, 72)]
    js = ['tl.set("#g1",{opacity:0},0);', words_js("l1", tsw("an enemy every day", Tz)), ico_in("h", te, 1.0), f'fadeIn("#g1",{te:.3f},.5);']
    for b, t in (("b1", t1), ("b2", t2), ("b3", t3)):
        js += [panel_in(b, t - .12), js_blur(f"#{b}t", t - .05, .4, 12), f'tl.to("#{b}",{{x:"+=4",duration:.05,repeat:5,yoyo:true}},{t + .4:.3f});']
    js += [f'tl.to("#h",{{x:"+=2",duration:.05,repeat:{int((ti - t1) / .05)},yoyo:true}},{t1:.3f});',
           f'tl.to(["#b1","#b2","#b3"],{{opacity:.3,filter:"blur(3px)",duration:.4}},{ti - .05:.3f});', words_js("im", tsw("it's impossible", Tz)),
           f'press("#im",{ti + .6:.3f});flash("#g1",{ti + .6:.3f});']
    return body, js


def life(G, Tz):
    a = lambda p, **k: at(p, Tz, **k)
    t_sl, t_die, t_35, t_cp = a(G["at_sleep"]), a(G["at_die"]), a(G["at_35"]), a(G["at_couple"])
    X0, X1, Y_ = 112, 840, 900; sc = lambda yr: X0 + (X1 - X0) * yr / 80
    tk = "".join(f'<div class="a" id="tk{i}" style="left:{sc(i * 10) - 1}px;top:{Y_ + 38}px;width:2px;height:14px;background:rgba(255,255,255,.4)"></div>' for i in range(9))
    body = [gl("g1", CX, Y_, 900), line("l1", [("we", "w"), ("sleep", "acc"), ("for 25 years", "w")], 330, 64),
            ring("moon", "mn", sc(12.5), Y_ - 150, 56),
            f'<div class="a" id="bar" style="left:{X0}px;top:{Y_}px;width:{X1 - X0}px;height:30px;border-radius:15px;background:rgba(255,255,255,.12);overflow:hidden;box-shadow:0 0 30px rgba(255,227,0,.15)">'
            f'<div id="sl" style="position:absolute;left:0;top:0;height:30px;width:{sc(25) - X0}px;background:#6E6E69;transform-origin:left center"></div>'
            f'<div id="lv" style="position:absolute;left:{sc(25) - X0}px;top:0;height:30px;width:{sc(35) - sc(25)}px;background:#FFFFFF;transform-origin:left center"></div>'
            f'<div id="rm" style="position:absolute;left:{sc(35) - X0}px;top:0;height:30px;width:{sc(77) - sc(35)}px;background:{Y};transform-origin:left center"></div></div>',
            tk, label("25 YEARS", sc(0), Y_ + 66, "l25", 28, WH),
            ring("flag", "fl", sc(77), Y_ - 150, 56), T("l80", "75 OR 80", sc(77) - 180, Y_ - 250, 300, 54, "me w", "center"),
            f'<div class="a" id="mk" style="left:{sc(35) - 3}px;top:{Y_ - 70}px;width:6px;height:180px;background:{Y};box-shadow:0 0 18px rgba(255,227,0,.7)"></div>',
            T("l35", '<span class="yu w" style="font-size:54px">I\'M</span> <span class="bh y" style="font-size:96px">35</span>', sc(35) - 200, Y_ + 120, 400, 60, "", "center", "white-space:nowrap"),
            ring("hourglass", "hg", CX, 1240, 66),
            line("lc", [("a couple years", "w"), ("to live.", "acc")], 1350, 60)]
    js = [ambient(G["t1"] - G["t0"]), 'tl.set("#g1",{opacity:0},0);', words_js("l1", tsw("we sleep for 25 years", Tz)), js_blur("#bar", max(t_sl - .3, 0), .45, 10),
          f'tl.fromTo("[id^=tk]",{{opacity:0}},{{opacity:1,duration:.3,stagger:.03}},{max(t_sl - .2, 0):.3f});',
          f'tl.fromTo("#sl",{{scaleX:0}},{{scaleX:1,duration:1.0,ease:"expo.out"}},{t_sl:.3f});', ring_in("mn", t_sl + .1), js_blur("#l25", t_sl + .2, .45, 12),
          f'tl.fromTo(["#lv","#rm"],{{scaleX:0}},{{scaleX:1,duration:1.0,ease:"expo.out",stagger:.12}},{t_die - .1:.3f});', ring_in("fl", t_die - .05), js_pop("#l80", t_die, .5),
          f'tl.fromTo("#mk",{{scaleY:0,transformOrigin:"50% 0%"}},{{scaleY:1,duration:.4,ease:"expo.out"}},{t_35 - .05:.3f});', js_zoom("#l35", t_35 - .05, .5), f'fadeIn("#g1",{t_35:.3f},.5);',
          f'tl.to(["#sl","#lv"],{{opacity:.3,duration:.4}},{t_cp:.3f});', ring_in("hg", t_cp - .1),
          f'tl.to("#hgi",{{rotation:180,duration:.8,ease:"expo.inOut",transformOrigin:"50% 50%"}},{t_cp + .9:.3f});', words_js("lc", tsw("a couple years to live", Tz)),
          f'press("#rm",{t_cp + .2:.3f});']
    return body, js


def kinetic(G, Tz):
    """live words over him (alpha overlay): words before the key in white YU, the key big in yellow BodoniH, the rest below"""
    words = G["words"].split(); key = G["key"].lower()
    ts = tsw(" ".join(words), Tz); ki = [w.lower().strip("?,.") for w in words].index(key)
    pre, post = words[:ki], words[ki + 1:]
    body = [gl("g1", CX, 430, 700)]; js = ['tl.set("#g1",{opacity:0},0);']; y = 300
    if pre: body.append(line("k1", [(" ".join(pre), "w")], y, fyu(" ".join(pre).upper(), 66))); js.append(words_js("k1", ts[:ki])); y += 78
    kt = words[ki].lower()
    body.append(T("k2", f'<span class="bh y" style="text-shadow:0 0 50px rgba(255,227,0,.45)">{escape(kt)}</span>', SL, y, SW, fbh(kt, 180, 760), "", "center", "white-space:nowrap")); y += 190
    js += [js_zoom("#k2", ts[ki] - .06, .5), f'fadeIn("#g1",{ts[ki]:.3f},.4);', f'press("#k2",{ts[ki] + .45:.3f});']
    if post: body.append(line("k3", [(" ".join(post), "w")], y, fyu(" ".join(post).upper(), 60))); js.append(words_js("k3", ts[ki + 1:]))
    return body, js


KINDS = dict(chatter=chatter, chatter2=chatter2, suffer=suffer, simple=simple, ident=ident, days=days, program=program, critic=critic, life=life, kinetic=kinetic)
for G in P.GFXS:
    if ONLY and G["name"] != ONLY: continue
    T0 = G["t0"]; dur = round(G["t1"] - T0, 3); alpha = G["kind"] == "kinetic"
    body, js = KINDS[G["kind"]](G, T0)
    if alpha:
        pool = ('<div class="a" id="pool" style="left:-600px;top:-420px;width:2300px;height:1450px;'
                'background:linear-gradient(180deg,rgba(0,0,0,.55),rgba(0,0,0,.22) 55%,rgba(0,0,0,0))"></div>')
        body = [pool] + body; js = ['fadeIn("#pool",0,.35);'] + js
    else:
        body = [amb_html(CX, 860, 1300), f'<div class="a" style="left:0;top:0;width:1080px;height:1920px;transform:translateY({G.get("dy", 230)}px)">'] + body + ['</div>']
        js = [ambient(dur)] + js
    js.append(f'out("#cam",{dur - .32:.3f},.3);')
    write(G["name"], "".join(body), "".join(js), dur, alpha=alpha)
    render(G["name"]); print(stills(G["name"]))
