"""PORTRAIT (9:16) explainer for Short s2 (Luang Pi Peem), cue "s2_heavenhell":
"according to the Buddhist perspective, we have heaven and hell, okay."
A calm two-realm split about one glowing point on a thin horizon line:
  THE BUDDHIST PERSPECTIVE lands word by word above the point, then rises to the top on "we have"
  (two soft pulses travel up and down from the point: there are two places).
  upper realm: warm radiant light, a line-art sun with slow rays over two line-art cloud banks, rising golden motes;
               HEAVEN blooms on "heaven".
  lower realm: cold dark shadow, drifting grey smoke, a low smoulder glow behind a line-art ridge, deep embers;
               HELL rises on "hell".
Both realms hold and breathe to the end.
Layout in the safe box x 64-888 / y 288-1600 (centre x 476); GFX_SAFE_CENTER scales it to x 192-888.
Run: cd gfx2 && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 PATH=$HOME/.local/bin:$PATH /Users/aktorking/.ai-video-editor/venv/bin/python g_s2_heavenhell.py"""
import sys, json, random, math; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

CX, LY, SUNY, RY = 476, 950, 722, 1316           # centre column, horizon line, sun, smoulder ridge
OX, OY, CVW, CVH = 220, 100, 1400, 2400           # canvases cover the full frame after the safe-centre scale
L, WD = 64, 824
LAB0 = 636                                        # label start (centre of the empty upper half), then it rises to 318


def pdust(idn, seed, n, blur, op, rmin, rmax):
    r = random.Random(seed)
    c = "".join(f'<circle cx="{r.uniform(-180, 1130):.0f}" cy="{r.uniform(-80, 2240):.0f}" r="{r.uniform(rmin, rmax):.1f}" '
                f'fill="{"#FFFFFF" if r.random() > .3 else Y}" opacity="{r.uniform(.25, 1) * op:.2f}"/>' for _ in range(n))
    return (f'<div class="fs" id="{idn}" style="filter:blur({blur}px)"><svg class="a" style="left:-180px;top:-80px;width:1310px;height:2320px" '
            f'viewBox="-180 -80 1310 2320">{c}</svg></div>')


def parts(seed, n, x0, x1, sp, sz):
    """[x, phase, speed, size, wobble]"""
    r = random.Random(seed)
    return [[round(r.uniform(x0, x1), 1), round(r.random(), 3), round(r.uniform(*sp), 3), round(r.uniform(*sz), 2), round(r.uniform(-1, 1), 2)]
            for _ in range(n)]


def cloud(x0, x1, yb, weights, lift, seed):
    """line-art cloud bank: scalloped top (arcs between raised cusps) over a flat base"""
    r = random.Random(seed); tot = sum(weights); xs = [x0]
    for w in weights: xs.append(xs[-1] + (x1 - x0) * w / tot)
    ys = [yb] + [yb - lift * r.uniform(.7, 1.1) for _ in weights[1:]] + [yb]
    d = f"M{xs[0]:.1f} {ys[0]:.1f}"
    for i in range(len(weights)):
        ch = math.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i]); rad = ch * r.uniform(.53, .62)
        d += f" A{rad:.1f} {rad:.1f} 0 0 1 {xs[i + 1]:.1f} {ys[i + 1]:.1f}"
    return d + " Z"


def ridge(x0, x1, yb, amp, seed, n=22):
    """soft rugged ridge line (smoothed with quadratic midpoints)"""
    r = random.Random(seed)
    pts = [(x0 + (x1 - x0) * k / n, yb - amp * (.35 + .65 * r.random()) * math.sin(math.pi * k / n) ** .6) for k in range(n + 1)]
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for k in range(1, n):
        mx, my = (pts[k][0] + pts[k + 1][0]) / 2, (pts[k][1] + pts[k + 1][1]) / 2
        d += f" Q{pts[k][0]:.1f} {pts[k][1]:.1f} {mx:.1f} {my:.1f}"
    return d + f" L{pts[-1][0]:.1f} {pts[-1][1]:.1f}"


JSR = r"""
const CX=__CX__,LY=__LY__,SUNY=__SUNY__,RY=__RY__,OX=__OX__,OY=__OY__,CVW=__CVW__,CVH=__CVH__,DUR=__DUR__;
const TWE=__TWE__,TH=__TH__,TL=__TL__,TOK=__TOK__;
const MOT=__MOT__,EMB=__EMB__,PUF=__PUF__;
const cv=id=>document.getElementById(id).getContext("2d");
const cS=cv("cS"),cF=cv("cF"),cN=cv("cN");
const wipeC=c=>{c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,CVW,CVH);c.setTransform(1,0,0,1,OX,OY)};
const cl=(x,a,b)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)};
const kick=(t,t0,k)=>t<t0?0:Math.exp(-(t-t0)*k);
function glow(c,x,y,r,col,a){if(a<=0.003||r<=0)return;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(1,`rgba(${col},0)`);
  c.fillStyle=g;c.beginPath();c.arc(x,y,r,0,6.2832);c.fill()}
function ring(c,x,y,r,col,a,w){if(a<=0.003||r<=0)return;c.strokeStyle=`rgba(${col},${a})`;c.lineWidth=w;c.beginPath();c.arc(x,y,r,0,6.2832);c.stroke()}
const clipAbove=c=>{c.save();c.beginPath();c.rect(-OX,-OY,CVW,LY+OY);c.clip()};
const clipBelow=c=>{c.save();c.beginPath();c.rect(-OX,LY+1,CVW,CVH);c.clip()};
function render(t){
  const b=ss(TH-.15,TH+1.3,t),g=ss(TL-.1,TL+1.3,t);
  const bh=1+.05*Math.sin(t*1.7),gh=1+.09*Math.sin(t*2.3)+.05*Math.sin(t*5.3+1);
  // ---- washes: warm light above the line, cold shadow + a low smoulder below it
  wipeC(cS);
  clipAbove(cS);
  glow(cS,CX,SUNY,600*bh,"255,206,60",.15*b);glow(cS,CX,SUNY,280,"255,232,140",.24*b*bh);
  if(b>.01){cS.save();cS.translate(CX,LY-10);cS.scale(1,.24);glow(cS,0,0,470,"255,214,90",.16*b*bh);cS.restore()}
  cS.restore();
  clipBelow(cS);
  if(g>.005){const dk=cS.createRadialGradient(CX,1140,0,CX,1140,560);dk.addColorStop(0,`rgba(0,0,3,${.72*g})`);dk.addColorStop(1,"rgba(0,0,4,0)");
    cS.fillStyle=dk;cS.fillRect(-OX,LY,CVW,900);glow(cS,CX,1110,380,"120,136,165",.07*g);
    cS.save();cS.translate(CX,RY+6);cS.scale(1,.3);glow(cS,0,0,440,"150,52,16",.5*g*gh);glow(cS,0,0,250,"235,110,34",.32*g*gh);cS.restore()}
  cS.restore();
  // ---- soft layer (css blur): cold smoke rising off the ridge and drifting
  wipeC(cF);
  if(g>.005){clipBelow(cF);
    for(const p of PUF){const u=((t*p[2]+p[1])%1+1)%1,y=RY-14-u*290,x=p[0]+p[4]*u*70+12*Math.sin(t*.6+p[1]*6.3),r=24+u*p[3];
      const a=.15*ss(0,.18,u)*(1-ss(.55,1,u))*g;if(a<.004)continue;glow(cF,x,y,r,"150,160,180",a)}
    cF.restore()}
  // ---- crisp layer: motes, embers, pulses, the sun core, the point
  wipeC(cN);
  if(b>.005){clipAbove(cN);
    for(const m of MOT){const u=((t*m[2]+m[1])%1+1)%1,y=LY-26-u*(LY-26-470),x=m[0]+9*Math.sin(t*.8+m[1]*9);
      const a=ss(0,.15,u)*(1-ss(.7,1,u))*b*(.6+.4*Math.sin(t*3+m[1]*20));if(a<.01)continue;
      if(m[3]>2)glow(cN,x,y,m[3]*5,"255,227,0",.35*a);cN.fillStyle=`rgba(255,246,205,${a})`;cN.beginPath();cN.arc(x,y,m[3],0,6.2832);cN.fill()}
    cN.restore()}
  if(g>.005){clipBelow(cN);
    for(const e of EMB){const u=((t*e[2]+e[1])%1+1)%1,y=RY-2-u*250,x=e[0]+e[4]*Math.sin(t*1.3+e[1]*11)*u*34;
      const a=ss(0,.08,u)*(1-ss(.45,.95,u))*g*(.55+.45*Math.sin(t*9+e[1]*37));if(a<.01)continue;
      glow(cN,x,y,e[3]*5.5,"255,110,30",.5*a);cN.fillStyle=`rgba(255,200,120,${a})`;cN.beginPath();cN.arc(x,y,e[3]*.8,0,6.2832);cN.fill()}
    cN.restore()}
  // two soft pulses on "we have": one up, one down
  {const s=cl((t-TWE)/1.0,0,1);if(s>0&&s<1){const e=ss(0,.15,s)*(1-ss(.7,1,s)),d=170*(1-Math.pow(1-s,2));
    glow(cN,CX,LY-d,34,"255,227,0",.7*e);glow(cN,CX,LY-d,9,"255,250,225",.95*e);glow(cN,CX,LY+d,34,"170,186,214",.55*e);glow(cN,CX,LY+d,8,"230,236,246",.8*e)}}
  // sun core + a warm ripple on "heaven"
  if(b>.005){glow(cN,CX,SUNY,118*bh,"255,236,150",.5*b);
    cN.save();cN.shadowColor="rgba(255,227,0,.9)";cN.shadowBlur=30;cN.fillStyle=`rgba(255,247,212,${b})`;cN.beginPath();cN.arc(CX,SUNY,28*(.4+.6*b)*bh,0,6.2832);cN.fill();cN.restore()}
  if(t>TH-.05){const d=t-TH+.05;ring(cN,CX,SUNY,62+d*320,"255,227,0",.5*Math.exp(-d*2.2)*b,2)}
  // the point on the line: breathing, warm on "heaven", a cold flicker on "hell", a soft white ring on "okay"
  const pa=ss(.02,.6,t),br=1+.08*Math.sin(t*2.3),warm=ss(TH-.1,TH+.5,t),cold=kick(t,TL,1.8)*ss(TL-.1,TL,t);
  glow(cN,CX,LY,130*br,"255,227,0",(.24+.18*warm)*pa*(1-.5*cold));glow(cN,CX,LY,130*br,"190,204,228",.3*cold*pa);
  glow(cN,CX,LY,40*br,"255,250,225",.95*pa);
  cN.fillStyle=`rgba(255,255,255,${pa})`;cN.beginPath();cN.arc(CX,LY,8.5,0,6.2832);cN.fill();
  ring(cN,CX,LY,25*br,"255,255,255",.35*pa,1.4);
  if(t>TL){const d=t-TL;ring(cN,CX,LY,200-d*300,"200,212,232",.45*ss(0,.1,d)*(1-ss(.35,.55,d)),1.6)}
  if(t>TOK){const d=t-TOK;ring(cN,CX,LY,28+d*200,"255,255,255",.4*Math.exp(-d*2.6),1.4)}
}
const st={t:0};tl.to(st,{t:DUR,duration:DUR,ease:"none",onUpdate:()=>render(st.t)},0);render(0);
"""


def build(name="s2_heavenhell", cue="s2_heavenhell"):
    c = Cue(cue); dur = c.dur
    lab = times(c, "the buddhist perspective")            # THE BUDDHIST PERSPECTIVE, each word on its own time
    t_acc = c.at("according", after=0)
    t_we = c.at("we have"); t_h = c.at("heaven"); t_l = c.at("hell"); t_ok = c.at("okay")
    T = dict(TWE=t_we, TH=t_h, TL=t_l, TOK=t_ok)

    js = JSR
    for k, v in dict(CX=CX, LY=LY, SUNY=SUNY, RY=RY, OX=OX, OY=OY, CVW=CVW, CVH=CVH, DUR=f"{dur:.3f}",
                     MOT=json.dumps(parts(5, 46, 110, 842, (.16, .3), (1, 2.8))),
                     EMB=json.dumps(parts(9, 44, 140, 812, (.18, .34), (1.4, 3.2))),
                     PUF=json.dumps(parts(13, 30, 150, 800, (.06, .11), (50, 95))),
                     **{k: f"{v:.3f}" for k, v in T.items()}).items():
        js = js.replace(f"__{k}__", str(v))

    cvs = lambda idn, blur: (f'<canvas id="{idn}" width="{CVW}" height="{CVH}" class="a" '
                             f'style="left:{-OX}px;top:{-OY}px;width:{CVW}px;height:{CVH}px;{blur}"></canvas>')
    sh = "text-shadow:0 4px 22px rgba(0,0,0,.65),0 1px 3px rgba(0,0,0,.6);"
    box = lambda idn, top, inner, extra="", cls="": (f'<div class="a {cls}" id="{idn}" style="left:{L}px;top:{top}px;width:{WD}px;'
                                                     f'text-align:center;white-space:nowrap;{extra}">{inner}</div>')
    dsh = "stroke-dasharray:1 1;stroke-dashoffset:1"
    # ---- heaven line art: rays, sun rings, two cloud banks (each a dark fill + a drawn yellow outline)
    rays = ""
    for k in range(16):
        a = math.radians(k * 22.5 - 90); r0, r1 = 94, (182 if k % 2 == 0 else 140)
        rays += (f'<path class="ln d" pathLength="1" d="M{CX + r0 * math.cos(a):.1f} {SUNY + r0 * math.sin(a):.1f}L{CX + r1 * math.cos(a):.1f} {SUNY + r1 * math.sin(a):.1f}" '
                 f'stroke="{Y}" stroke-width="{2 if k % 2 == 0 else 1.5}" opacity="{.9 if k % 2 == 0 else .6}" style="{dsh}"/>')
    cbk = cloud(84, 520, 872, [.7, 1, 1.35, 1.05, .8], 26, 3)
    cfr = cloud(404, 870, 906, [.75, 1.2, 1.4, 1, .7], 24, 8)
    cloud_g = lambda idn, d, op: (f'<g id="{idn}"><path id="{idn}f" d="{d}" style="fill:rgba(12,11,6,.9);opacity:0"/>'
                                  f'<path class="ln d" pathLength="1" d="{d}" stroke="{Y}" stroke-width="2.2" opacity="{op}" style="{dsh}"/></g>')
    heaven_svg = (f'<svg class="a" id="hsvg" style="left:0;top:0;width:1080px;height:1920px;filter:drop-shadow(0 0 5px rgba(255,227,0,.55))" viewBox="0 0 1080 1920">'
                  f'<g id="rays">{rays}</g>'
                  f'<circle id="sr1" class="ln d" pathLength="1" cx="{CX}" cy="{SUNY}" r="54" stroke="{Y}" stroke-width="2" style="{dsh}"/>'
                  f'<g id="sr2"><circle cx="{CX}" cy="{SUNY}" r="74" fill="none" stroke="{Y}" stroke-width="2" stroke-linecap="round" stroke-dasharray="1.5 12" opacity=".7"/></g>'
                  + cloud_g("cb", cbk, .75) + cloud_g("cf", cfr, 1) + '</svg>')
    # ---- hell line art: a back ridge (dim) and a front ridge with a dark fill fading downward
    rb, rf = ridge(96, 856, RY - 6, 46, 21), ridge(64, 888, RY + 18, 34, 4)
    hell_svg = (f'<svg class="a" id="lsvg" style="left:0;top:0;width:1080px;height:1920px" viewBox="0 0 1080 1920">'
                f'<defs><linearGradient id="rgf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#040405" stop-opacity=".96"/>'
                f'<stop offset=".7" stop-color="#040405" stop-opacity=".75"/><stop offset="1" stop-color="#040405" stop-opacity="0"/></linearGradient></defs>'
                f'<path id="rbk" class="ln d" pathLength="1" d="{rb}" stroke="#9AA3B2" stroke-width="1.5" opacity=".45" style="{dsh}"/>'
                f'<path id="rff" d="{rf} L888 1392 L64 1392 Z" fill="url(#rgf)" style="opacity:0"/>'
                f'<path id="rfr" class="ln d" pathLength="1" d="{rf}" stroke="#C4CCD8" stroke-width="1.8" opacity=".7" style="{dsh};filter:drop-shadow(0 -2px 6px rgba(255,120,40,.45))"/>'
                '</svg>')
    axis = (f'<svg class="a" id="axis" style="left:0;top:0;width:1080px;height:1920px" viewBox="0 0 1080 1920">'
            f'<path d="M{CX} {LY - 30}V{LY - 200}M{CX} {LY + 30}V{LY + 200}" stroke="#FFFFFF" stroke-width="2" stroke-dasharray="3 11" opacity=".22"/></svg>')
    WR = 100; wheel = (f'<circle class="ln d" pathLength="1" cx="0" cy="0" r="{WR}" stroke="{Y}" stroke-width="2.2" style="{dsh}"/>'
                       f'<circle class="ln d" pathLength="1" cx="0" cy="0" r="{WR - 13}" stroke="{Y}" stroke-width="1.4" opacity=".7" style="{dsh}"/>'
                       f'<circle class="ln d" pathLength="1" cx="0" cy="0" r="19" stroke="{Y}" stroke-width="1.8" style="{dsh}"/>')
    for k in range(8):
        a = math.radians(k * 45 + 22.5); ca, sa = math.cos(a), math.sin(a)
        wheel += (f'<path class="ln sp" pathLength="1" d="M{19 * ca:.1f} {19 * sa:.1f}L{(WR - 13) * ca:.1f} {(WR - 13) * sa:.1f}" stroke="{Y}" stroke-width="1.8" style="{dsh}"/>'
                  f'<circle class="kn" cx="{(WR + 9) * ca:.1f}" cy="{(WR + 9) * sa:.1f}" r="4.5" fill="{Y}" opacity="0"/>')
    wheel_svg = (f'<svg class="a" id="wh" viewBox="-130 -130 260 260" style="left:{CX - 130}px;top:{LY - 130}px;width:260px;height:260px;'
                 f'filter:drop-shadow(0 0 6px rgba(255,227,0,.6))"><g id="whr">{wheel}</g></svg>')
    labw = " ".join(f'<span class="lw" style="display:inline-block">{escape(w)}</span>' for w in ("THE", "BUDDHIST", "PERSPECTIVE"))
    body = [amb_html(CX, 900, 1500),
            pdust("far", 11, 150, 2.6, .32, .8, 2.2),
            cvs("cS", ""), f'<div class="fs" id="soft">{cvs("cF", "filter:blur(7px)")}</div>',
            axis, heaven_svg, hell_svg, wheel_svg,
            f'<div class="a" id="dv" style="left:{L}px;top:{LY - 1}px;width:{WD}px;height:2px;transform-origin:50% 50%;'
            'background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.6) 22%,rgba(255,255,255,.8) 50%,rgba(255,255,255,.6) 78%,rgba(255,255,255,0))"></div>',
            f'<div class="a" id="dvw" style="left:{L + 60}px;top:{LY - 1}px;width:{WD - 120}px;height:2px;opacity:0;box-shadow:0 -5px 16px rgba(255,227,0,.45)"></div>',
            f'<div class="a" id="dvc" style="left:{L + 60}px;top:{LY - 1}px;width:{WD - 120}px;height:2px;opacity:0;box-shadow:0 6px 16px rgba(160,176,204,.35)"></div>',
            cvs("cN", ""),
            f'<div class="fs" id="labw">',
            box("lab", LAB0, labw, f"font-size:34px;line-height:1;color:{Y};{sh}", "mm"),
            f'<div class="rule" id="lr" style="left:{CX - 60}px;top:{LAB0 + 48}px;width:120px;transform-origin:50% 50%"></div>',
            '</div>',
            box("hv", 400, "HEAVEN", f"font-size:118px;color:{Y};text-shadow:0 0 38px rgba(255,227,0,.35),0 4px 22px rgba(0,0,0,.6)", "ar"),
            box("hl", 1390, "HELL", "font-size:118px;color:#DCE1EA;text-shadow:0 0 30px rgba(255,110,30,.22),0 4px 22px rgba(0,0,0,.7)", "ar"),
            pdust("near", 37, 16, 3.5, .45, 2.5, 4.5)]
    body = f'<div class="fs" id="pcam" style="transform-origin:{CX}px {LY}px">{"".join(body)}</div>'

    so = f'svgOrigin:"{CX} {SUNY}"'
    jsl = [js, f'push("#pcam",{dur:.2f},1,1.03);', ambient(dur, (1, 1)),
           f'tl.fromTo("#far",{{x:20,y:12}},{{x:-30,y:-16,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#near",{{x:80,y:30}},{{x:-120,y:-40,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#soft",{{x:-8}},{{x:8,duration:{dur:.2f},ease:"sine.inOut"}},0);',
           # horizon line from the point outward, the faint axis (two directions)
           f'tl.fromTo("#dv",{{scaleX:0,opacity:.2}},{{scaleX:1,opacity:1,duration:1.2,ease:"expo.out"}},{t_acc:.3f});',
           f'tl.fromTo("#axis",{{opacity:0}},{{opacity:1,duration:.9}},{t_acc + .7:.3f});tl.to("#axis",{{opacity:0,duration:.5}},{t_h - .3:.3f});',
           f'tl.fromTo("#axis path",{{strokeDashoffset:0}},{{strokeDashoffset:-28,duration:{dur:.2f},ease:"none"}},0);',
           # THE BUDDHIST PERSPECTIVE, word by word, then up to the top on "we have"
           words_on("#lab .lw", lab, .06, .6, 26, 12), f'tl.fromTo("#lr",{{scaleX:0}},{{scaleX:1,duration:.7,ease:"expo.out"}},{lab[2]:.3f});',
           f'tl.to("#labw",{{y:{318 - LAB0},duration:.8,ease:"expo.inOut"}},{t_we - .05:.3f});',
           # the dharma wheel (the Buddhist view) turns around the point, then folds into it on "we have"
           f'draw("#wh circle.d",{lab[1] - .06:.3f},1.0);',
           f'tl.fromTo("#wh .sp",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:.5,ease:"power2.out",stagger:.06}},{lab[2] - .1:.3f});',
           f'tl.fromTo("#wh .kn",{{opacity:0}},{{opacity:.9,duration:.3,stagger:.06}},{lab[2] + .1:.3f});',
           f'tl.fromTo("#whr",{{rotation:0,svgOrigin:"0 0"}},{{rotation:70,svgOrigin:"0 0",duration:{t_we + .6:.2f},ease:"none"}},0);',
           f'tl.to("#wh",{{scale:.12,opacity:0,rotation:60,duration:.6,ease:"power3.in"}},{t_we - .1:.3f});',
           # HEAVEN: rays, sun rings and clouds draw; the word blooms on "heaven"
           f'tl.set(["#sr2"],{{opacity:0}},0);tl.to("#sr2",{{opacity:1,duration:.8}},{t_h - .1:.3f});',
           f'draw("#sr1",{t_h - .1:.3f},.9);',
           f'tl.fromTo("#rays .d",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:.7,ease:"power2.out",stagger:.025}},{t_h - .08:.3f});',
           f'draw("#cb .d",{t_h - .02:.3f},1.1);draw("#cf .d",{t_h + .08:.3f},1.1);',
           f'tl.to(["#cbf","#cff"],{{opacity:1,duration:.8}},{t_h:.3f});',
           f'tl.fromTo("#hv",{{opacity:0,scale:1.16,filter:"blur(16px)",transformOrigin:"50% 55%"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.8,ease:"expo.out"}},{t_h - .06:.3f});',
           f'tl.to("#dvw",{{opacity:1,duration:.8}},{t_h:.3f});',
           f'tl.fromTo("#rays",{{rotation:0,{so}}},{{rotation:10,{so},duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#sr2",{{rotation:0,{so}}},{{rotation:30,{so},duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#cb",{{x:-10}},{{x:12,duration:{dur:.2f},ease:"sine.inOut"}},0);',
           f'tl.fromTo("#cf",{{x:10}},{{x:-12,duration:{dur:.2f},ease:"sine.inOut"}},0);',
           # HELL: ridges draw, the dark fill and smoulder come up; the word rises on "hell"
           f'draw("#rbk",{t_l - .05:.3f},1.1);draw("#rfr",{t_l:.3f},1.0);tl.to("#rff",{{opacity:1,duration:.7}},{t_l:.3f});',
           f'tl.fromTo("#hl",{{opacity:0,y:56,filter:"blur(14px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.75,ease:"expo.out"}},{t_l - .06:.3f});',
           f'tl.to("#dvc",{{opacity:1,duration:.8}},{t_l:.3f});',
           # both words keep breathing to the end
           f'tl.fromTo("#hv",{{y:0}},{{y:-6,duration:{dur - t_h:.2f},ease:"sine.inOut",immediateRender:false}},{t_h + .7:.3f});',
           f'tl.fromTo("#hl",{{y:0}},{{y:5,duration:{max(dur - t_l - .7, .3):.2f},ease:"sine.inOut",immediateRender:false}},{t_l + .7:.3f});',
           ]
    write(name, body, "\n".join(x for x in jsl if x), dur)
    print("beats", {k: round(v, 2) for k, v in T.items()}, "label", lab, "dur", dur)


if __name__ == "__main__":
    assert PORTRAIT and SAFE_CENTER, "run with GFX_PORTRAIT=1 GFX_SAFE_CENTER=1"
    build(); render("s2_heavenhell"); print(stills("s2_heavenhell", 8))
