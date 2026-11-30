"""PORTRAIT (9:16) explainer for Short s4 (Luang Pi Peem), cue "s4_letgo":
"At the beginning, let go of your thoughts, let go of your emotion, moreover let go of your body, okay.
 Surrender to this world."
Calm, sacred line art on the black paper:
  AT THE BEGINNING (small tracked label) lands first; two open palms (lotus hands, wrists together) draw in fine white
  line at the bottom of the box, three soft glowing orbs rest above them (a thought cloud with a brain wave, a heart
  with a pulse, a standing body), all breathing from frame 0;
  LET GO (BH yellow) lands on the first "let go"; on each "let go of your ..." its orb lifts, loosens and floats up
  toward its word, dissolving into fine particles on the noun; THOUGHTS / EMOTION / BODY (YU white) land on their
  spoken word and get a thin yellow strike as they are released ("moreover" makes the last orb glow);
  on "surrender" the palms glow warm, a fan of soft rays and a bloom open above them and surrender. (BH yellow) lands
  in the light, TO THIS WORLD on "this world". Everything keeps breathing to the end.
Layout in the safe box x 64-888 / y 288-1600 (centre x 476); GFX_SAFE_CENTER scales it to x 192-888.
Run: cd gfx2 && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 PATH=$HOME/.local/bin:$PATH /Users/aktorking/.ai-video-editor/venv/bin/python g_s4_letgo.py"""
import sys, json, random, math; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

CX = 476
OX, OY, CVW, CVH = 220, 100, 1400, 2400            # canvases cover the full frame after the safe-centre scale
L, WD = 64, 824
WY, HROT, HS = 1342, -14, 1.4                      # wrist line y, hand tilt (deg), hand scale
ORBS = [(300, 936), (476, 872), (652, 936)]        # resting orb centres (thoughts, emotion, body)
WORDX = [236, 476, 716]                            # where each orb drifts toward (its word in the row)
ORB_R = 84
ROWY = 574                                         # word row top
SURY = 742                                         # surrender. top


def pdust(idn, seed, n, blur, op, rmin, rmax):
    r = random.Random(seed)
    c = "".join(f'<circle cx="{r.uniform(-180, 1130):.0f}" cy="{r.uniform(-80, 2240):.0f}" r="{r.uniform(rmin, rmax):.1f}" '
                f'fill="{"#FFFFFF" if r.random() > .3 else Y}" opacity="{r.uniform(.25, 1) * op:.2f}"/>' for _ in range(n))
    return (f'<div class="fs" id="{idn}" style="filter:blur({blur}px)"><svg class="a" style="left:-180px;top:-80px;width:1310px;height:2320px" '
            f'viewBox="-180 -80 1310 2320">{c}</svg></div>')


def hand_d():
    """one open hand, palm to the viewer, fingers up, pinky on +x, thumb on -x, wrist centre at the origin"""
    F = [(45, -106, -156, 10.5, 5), (22, -120, -190, 11, 2), (-2, -124, -202, 11.5, 0), (-26, -118, -186, 11, -4)]
    s = [f"M40 0 C44 -40 50 -78 {F[0][0] + F[0][3]} {F[0][1]}"]
    for i, (bx, by, ty, w, dx) in enumerate(F):
        tx = bx + dx
        s.append(f"L{tx + w} {ty} A{w} {w} 0 0 0 {tx - w} {ty}")
        if i + 1 < len(F):
            nb = F[i + 1]
            s.append(f"L{bx - w} {by - 6} Q{(bx - w + nb[0] + nb[3]) / 2} {max(by, nb[1]) + 6} {nb[0] + nb[3]} {nb[1] - 6}")
        else:
            s.append(f"L{bx - w} {by + 8}")
    # thumb: web, inner side up-left, round tip, outer side down into the heel of the hand
    tc, r = (-84, -116), 11
    v = (-26, -46); n = math.hypot(*v); u = (v[0] / n, v[1] / n); p = (-u[1], u[0])
    if p[0] < 0: p = (-p[0], -p[1])
    a = (tc[0] + p[0] * r, tc[1] + p[1] * r); b = (tc[0] - p[0] * r, tc[1] - p[1] * r)
    s.append(f"Q-44 -80 -56 -88 L{a[0]:.1f} {a[1]:.1f} A{r} {r} 0 0 0 {b[0]:.1f} {b[1]:.1f}")
    s.append("C-86 -90 -72 -66 -63 -50 C-54 -32 -46 -16 -42 0")
    return " ".join(s)


CREASE = ["M-30 -66 C-6 -74 18 -82 44 -96", "M-46 -50 C-26 -40 -10 -44 2 -64"]


def wpt(x, y, mir=False):
    """local hand point -> layout point (left hand; mir = the right hand)"""
    a = math.radians(HROT)
    X = (x * math.cos(a) - y * math.sin(a)) * HS; Yy = (x * math.sin(a) + y * math.cos(a)) * HS
    px, py = WX + X, WY + Yy
    return ((2 * CX - px) if mir else px), py


# inner wrist (40, 0) sits just left of the centre line
_a = math.radians(HROT)
WX = CX - 6 - 40 * math.cos(_a) * HS

ICON = {
    "thought": '<path class="ln d" pathLength="1" d="M15 30C9 30 7 24 11 21C10 15 17 12 21 15C23 10 31 10 33 15C38 13 43 18 40 23C43 27 40 32 35 31C32 35 25 35 23 31C20 33 16 32 15 30Z"/>'
               '<circle class="ln d" pathLength="1" cx="12" cy="37" r="2.4"/><circle class="ln d" pathLength="1" cx="7.5" cy="42" r="1.4"/>'
               '<path class="ln d" pathLength="1" d="M16.5 23.5q2.6-3 5.2 0t5.2 0t5.2 0"/>',
    "emotion": '<path class="ln d" pathLength="1" d="M24 38C24 38 9 29 9 19C9 13.5 13 10 17.5 10C20.5 10 23 12 24 14.5C25 12 27.5 10 30.5 10C35 10 39 13.5 39 19C39 29 24 38 24 38Z"/>'
               '<path class="ln d" pathLength="1" d="M6 23H15.5L18.5 18L22 29L25.5 20L27.5 23H42"/>',
    "body": '<circle class="ln d" pathLength="1" cx="24" cy="9.5" r="4.4"/>'
            '<path class="ln d" pathLength="1" d="M18.5 42V31L15 30L16.5 21C17 18 19.5 16.5 24 16.5C28.5 16.5 31 18 31.5 21L33 30L29.5 31V42"/>'
            '<path class="ln d" pathLength="1" d="M24 30.5V42"/>',
}

JSR = r"""
const CX=__CX__,OX=__OX__,OY=__OY__,CVW=__CVW__,CVH=__CVH__,DUR=__DUR__,ORBS=__ORBS__,WORDX=__WORDX__,ORB_R=__ORB_R__;
const REL=__REL__,DIS=__DIS__,TIN=__TIN__,TMORE=__TMORE__,TSUR=__TSUR__,TWORLD=__TWORLD__,PY=__PY__;
const cv=id=>document.getElementById(id).getContext("2d");
const cS=cv("cS"),cP=cv("cP"),cF=cv("cF");
const wipeC=c=>{c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,CVW,CVH);c.setTransform(1,0,0,1,OX,OY)};
const cl=(x,a,b)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)};
const kick=(t,t0,k)=>t<t0?0:Math.exp(-(t-t0)*k);
const eo=p=>1-Math.pow(1-p,3);
function glow(c,x,y,r,col,a){if(a<=0.003||r<=0)return;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(1,`rgba(${col},0)`);
  c.fillStyle=g;c.beginPath();c.arc(x,y,r,0,6.2832);c.fill()}
function ring(c,x,y,r,col,a,w){if(a<=0.003||r<=0)return;c.strokeStyle=`rgba(${col},${a})`;c.lineWidth=w;c.beginPath();c.arc(x,y,r,0,6.2832);c.stroke()}
let sd=23;const rnd=()=>{sd|=0;sd=sd+0x6D2B79F5|0;let q=Math.imul(sd^sd>>>15,1|sd);q=q+Math.imul(q^q>>>7,61|q)^q;return((q^q>>>14)>>>0)/4294967296};
// the orbs' path: a resting bob, then (from "let go") a slow rise toward the word, drifting and loosening
function orb(k,t){const [x0,y0]=ORBS[k],bob=7*Math.sin(t*1.55+k*2.1),sway=5*Math.sin(t*1.1+k*1.3);
  const p=eo(cl((t-REL[k])/1.9,0,1));
  return {x:x0+(WORDX[k]-x0)*.62*p+sway*(1+3*p),y:y0+bob*(1-p)-205*p,p}}
// dissolve particles, seeded per orb (spawn on the orb's path, drift up and out, fade)
const PS=[0,1,2].map(k=>{const a=[];for(let i=0;i<120;i++){const u=rnd();a.push({t0:DIS[k]-.25+u*1.05,ang:rnd()*6.2832,rr:rnd()*ORB_R*.95,
  vx:(rnd()-.5)*90,vy:-(40+rnd()*120),life:.9+rnd()*1.3,r:.8+rnd()*2.2,w:rnd()>.4,ph:rnd()*6.28})}return a});
// a light trail of a few motes while each orb rises
const TR=[0,1,2].map(k=>{const a=[];for(let i=0;i<26;i++)a.push({t0:REL[k]+rnd()*(DIS[k]-REL[k]+.4),dx:(rnd()-.5)*50,vy:-(20+rnd()*40),life:.8+rnd()*.8,r:.7+rnd()*1.4});return a});
const OB=[0,1,2].map(k=>document.getElementById("o"+k)),RG=[0,1,2].map(k=>document.getElementById("r"+k));
// rays fan out of the palms after "surrender"
const RAYS=[];for(let i=0;i<17;i++)RAYS.push({a:-90+(i-8)*9.5+(rnd()-.5)*3,L:(i%2?520:700)*(.85+.3*rnd()),hw:i%2?.012:.019,ph:rnd()*6.28});
function render(t){
  const br=1+.035*Math.sin(t*1.7),sr=ss(TSUR-.1,TSUR+1.3,t),sk=kick(t,TSUR,1.8)*ss(TSUR-.1,TSUR,t),wk=kick(t,TWORLD,2.2)*ss(TWORLD-.1,TWORLD,t);
  // ---- background light: a slow warm glow that drifts over the orbs from frame 0, then the surrender bloom + rays
  wipeC(cS);
  {const pre=ss(0,1.2,t)*(1-.4*sr);glow(cS,CX+70*Math.sin(t*.8),900+40*Math.cos(t*.6),(360+60*Math.sin(t*.9))*br,"255,214,90",.13*pre);}
  glow(cS,CX,PY,260*br,"255,214,90",.08*ss(0,1.2,t)+.18*sr+.12*sk);
  if(sr>.005){glow(cS,CX,880,(460+80*sr)*br,"255,206,60",.17*sr+.08*sk);glow(cS,CX,960,300*br,"255,236,150",.16*sr+.1*sk+.06*wk);
    cS.save();cS.globalCompositeOperation="lighter";const ox=CX,oy=PY-20;
    for(const q of RAYS){const an=(q.a+3*Math.sin(t*.35+q.ph))*Math.PI/180,Lr=q.L*(.25+.75*eo(cl((t-TSUR+.05)/1.4,0,1)))*(1+.06*Math.sin(t*1.2+q.ph));
      const x0=ox+Math.cos(an)*70,y0=oy+Math.sin(an)*70,x1=ox+Math.cos(an)*Lr,y1=oy+Math.sin(an)*Lr;
      const g=cS.createLinearGradient(x0,y0,x1,y1);g.addColorStop(0,`rgba(255,227,110,${(.15+.07*sk)*sr})`);g.addColorStop(1,"rgba(255,227,110,0)");
      cS.fillStyle=g;cS.beginPath();cS.moveTo(x0,y0);cS.lineTo(ox+Math.cos(an-q.hw)*Lr,oy+Math.sin(an-q.hw)*Lr);cS.lineTo(ox+Math.cos(an+q.hw)*Lr,oy+Math.sin(an+q.hw)*Lr);cS.closePath();cS.fill()}
    cS.restore()}
  // ---- the orbs (DOM), driven here so their path and the particles stay in step
  for(let k=0;k<3;k++){const o=orb(k,t),fin=ss(TIN[k],TIN[k]+.7,t),gone=ss(DIS[k]-.12,DIS[k]+.62,t),more=k==2?kick(t,TMORE,1.4)*ss(TMORE-.1,TMORE,t):0;
    const sc=(1+.03*Math.sin(t*1.9+k))*(.7+.3*fin)*(1+.22*gone)*(1+.06*more);
    OB[k].style.transform=`translate(${o.x-ORBS[k][0]}px,${o.y-ORBS[k][1]}px) scale(${sc})`;
    OB[k].style.opacity=(fin*(1-gone)).toFixed(3);OB[k].style.filter=`blur(${(10*(1-fin)+9*gone).toFixed(2)}px) brightness(${(1+.5*more+.35*o.p).toFixed(3)})`;
    RG[k].style.transform=`rotate(${(t*(k%2?-14:16)+k*40).toFixed(2)}deg) scale(${(1+.35*o.p).toFixed(3)})`;RG[k].style.opacity=(1-.8*o.p).toFixed(3)}
  // ---- particles: rising trails + the dissolve (crisp layer, plus a soft blurred copy for the bloom)
  wipeC(cP);wipeC(cF);
  cP.save();cP.globalCompositeOperation="lighter";cF.save();cF.globalCompositeOperation="lighter";
  for(let k=0;k<3;k++){
    for(const q of TR[k]){const d=t-q.t0;if(d<0||d>q.life)continue;const o=orb(k,q.t0),a=Math.sin(Math.PI*d/q.life)*.7;
      const x=o.x+q.dx,y=o.y+ORB_R*.4+q.vy*d;cP.fillStyle=`rgba(255,240,190,${a})`;cP.beginPath();cP.arc(x,y,q.r,0,6.2832);cP.fill()}
    for(const q of PS[k]){const d=t-q.t0;if(d<0||d>q.life)continue;const o=orb(k,q.t0),f=d/q.life,a=(1-f)*ss(0,.08,d)*(.7+.3*Math.sin(t*5+q.ph));
      const x=o.x+Math.cos(q.ang)*q.rr*(1+.8*f)+q.vx*d,y=o.y+Math.sin(q.ang)*q.rr*(1+.8*f)+q.vy*d-30*d*d;
      glow(cF,x,y,q.r*6,q.w?"255,227,90":"255,255,240",.35*a);
      cP.fillStyle=q.w?`rgba(255,236,150,${.95*a})`:`rgba(255,255,248,${.95*a})`;cP.beginPath();cP.arc(x,y,q.r*(1-.4*f),0,6.2832);cP.fill()}
    // a soft ring shed on the noun
    if(t>DIS[k]-.05){const d=t-DIS[k]+.05,o=orb(k,DIS[k]);ring(cP,o.x,o.y,ORB_R+d*200,"255,227,0",.45*Math.exp(-d*2.6),1.6)}}
  // surrender: a warm ripple out of the palms; this world: a second, wider one
  if(t>TSUR-.05){const d=t-TSUR+.05;ring(cP,CX,PY-10,40+d*300,"255,227,0",.5*Math.exp(-d*1.9),1.8)}
  if(t>TWORLD-.05){const d=t-TWORLD+.05;ring(cP,CX,PY-10,40+d*360,"255,236,150",.4*Math.exp(-d*1.8),1.5)}
  // after surrender a slow upward drift of light motes from the palms
  if(sr>.01){for(let i=0;i<34;i++){const per=2.6,ph=(i*.6180339)%1,u=((t-TSUR)/per+ph)%1;if(t-TSUR<ph*per)continue;
      const x=CX+Math.sin(i*12.9898)*170*(.4+u)+14*Math.sin(t*1.3+i),y=PY-30-u*520,a=Math.sin(Math.PI*u)*.75*sr;
      glow(cF,x,y,10,"255,227,90",.25*a);cP.fillStyle=`rgba(255,244,200,${a})`;cP.beginPath();cP.arc(x,y,1.1+(i%3)*.6,0,6.2832);cP.fill()}}
  cP.restore();cF.restore();
}
const st={t:0};tl.to(st,{t:DUR,duration:DUR,ease:"none",onUpdate:()=>render(st.t)},0);render(0);
"""


def build(name="s4_letgo", cue="s4_letgo"):
    c = Cue(cue); dur = c.dur
    a0 = times(c, "at the beginning")                      # AT THE BEGINNING
    g1 = times(c, "let go of your thoughts")               # LET GO / THOUGHTS
    g2 = times(c, "let go of your emotion")                # EMOTION
    t_more = c.at("moreover")
    g3 = times(c, "let go of your body")                   # BODY
    t_ok = c.at("okay")
    t_sur = c.at("surrender")
    w3 = times(c, "to this world")                         # TO THIS WORLD (lands on "this world")
    REL = [g1[0], g2[0], g3[0]]
    DIS = [g1[4], g2[4], g3[4]]
    TIN = [.2, .45, .7]
    PY = 1190                                              # palms centre (the light source)
    T = dict(REL=REL, DIS=DIS, TIN=TIN, TMORE=t_more, TSUR=t_sur, TWORLD=w3[1])

    js = JSR
    for k, v in dict(CX=CX, OX=OX, OY=OY, CVW=CVW, CVH=CVH, DUR=f"{dur:.3f}", ORBS=json.dumps(ORBS), WORDX=json.dumps(WORDX), ORB_R=ORB_R,
                     REL=json.dumps([round(x, 3) for x in REL]), DIS=json.dumps([round(x, 3) for x in DIS]), TIN=json.dumps(TIN),
                     TMORE=f"{t_more:.3f}", TSUR=f"{t_sur:.3f}", TWORLD=f"{w3[1]:.3f}", PY=PY).items():
        js = js.replace(f"__{k}__", str(v))

    cvs = lambda idn, extra="": (f'<canvas id="{idn}" width="{CVW}" height="{CVH}" class="a" '
                                 f'style="left:{-OX}px;top:{-OY}px;width:{CVW}px;height:{CVH}px;{extra}"></canvas>')
    sh = "text-shadow:0 4px 22px rgba(0,0,0,.7),0 1px 3px rgba(0,0,0,.6);"
    box = lambda idn, top, inner, extra="", cls="": (f'<div class="a {cls}" id="{idn}" style="left:{L}px;top:{top}px;width:{WD}px;'
                                                     f'text-align:center;white-space:nowrap;{extra}">{inner}</div>')
    sp = lambda t, cls, extra="": f'<span class="{cls}" style="display:inline-block;{extra}">{escape(t)}</span>'
    dash = "stroke-dasharray:1 1;stroke-dashoffset:1"

    # ---- the hands: two open palms, wrists together, opening like a lotus; forearms fade out downwards
    WL, GL = "#F4F2EA", "#A9A69C"
    hd = hand_d()
    g_l = f'translate({WX:.1f} {WY}) rotate({HROT}) scale({HS})'
    sw = 2.6 / HS
    one = lambda: (f'<path class="ln hd wl" pathLength="1" d="{hd}" stroke="{WL}" stroke-width="{sw:.2f}" style="{dash}"/>'
                   + "".join(f'<path class="ln hc" pathLength="1" d="{cr}" stroke="{GL}" stroke-width="{1.8 / HS:.2f}" opacity=".7" style="{dash}"/>' for cr in CREASE))
    o_l, i_l = wpt(-42, 0), wpt(40, 0)
    arm = lambda p, q: f'M{p[0]:.1f} {p[1]:.1f} C{p[0] + q[0] * .3:.1f} {p[1] + 60} {p[0] + q[0]:.1f} {p[1] + 110} {p[0] + q[0] * 1.1:.1f} {1560}'
    fore = (f'<path class="ln fa" pathLength="1" d="{arm(o_l, (16, 0))}" stroke="url(#fg)" stroke-width="2.6" style="{dash}"/>'
            f'<path class="ln fa" pathLength="1" d="{arm(i_l, (2, 0))}" stroke="url(#fg)" stroke-width="2.6" style="{dash}"/>')
    hands = ('<svg class="a" id="hands" viewBox="0 0 1080 1920" style="left:0;top:0;width:1080px;height:1920px;'
             'filter:drop-shadow(0 0 5px rgba(255,255,255,.28))">'
             f'<defs><linearGradient id="fg" gradientUnits="userSpaceOnUse" x1="0" y1="{WY - 20}" x2="0" y2="1560">'
             f'<stop offset="0" stop-color="{WL}"/><stop offset="1" stop-color="{WL}" stop-opacity="0"/></linearGradient></defs>'
             f'<g id="hl"><g transform="{g_l}">{one()}</g>{fore}</g>'
             f'<g id="hr" transform="translate({2 * CX} 0) scale(-1 1)"><g transform="{g_l}">{one()}</g>{fore}</g>'
             '</svg>')

    # ---- the orbs: soft glowing sphere, a dashed ring, a line-art icon inside
    def orb_html(k, kind):
        x, y = ORBS[k]; s = 2 * ORB_R + 40
        return (f'<div class="a" id="o{k}" style="left:{x - s / 2}px;top:{y - s / 2}px;width:{s}px;height:{s}px;opacity:0">'
                f'<div class="a" style="left:20px;top:20px;width:{2 * ORB_R}px;height:{2 * ORB_R}px;border-radius:50%;'
                f'background:radial-gradient(circle at 42% 36%,rgba(255,244,200,.20),rgba(255,227,0,.07) 58%,rgba(255,227,0,.02) 72%,rgba(255,227,0,0) 73%);'
                f'box-shadow:0 0 34px rgba(255,214,90,.28),inset 0 0 22px rgba(255,227,0,.18),inset 0 0 0 1.5px rgba(255,227,0,.72)"></div>'
                f'<svg class="a" id="r{k}" viewBox="-60 -60 120 120" style="left:0;top:0;width:{s}px;height:{s}px">'
                f'<circle r="56" fill="none" stroke="#E9E4D2" stroke-width="1.3" stroke-linecap="round" stroke-dasharray="1.2 9" opacity=".55"/>'
                + "".join(f'<path d="M0 -60V-53" stroke="{Y}" stroke-width="1.6" transform="rotate({a})"/>' for a in (0, 120, 240))
                + '</svg>'
                f'<svg class="a ic" id="i{k}" viewBox="0 0 48 48" style="left:{s / 2 - 54}px;top:{s / 2 - 54}px;width:108px;height:108px;'
                f'stroke:#FFFFFF;stroke-width:1.5;filter:drop-shadow(0 0 4px rgba(255,255,255,.45))"><g style="{dash}">{ICON[kind]}</g></svg>'
                '</div>')

    row = (sp("THOUGHTS", "rw yu w", "position:relative") + sp("·", "rd y", "margin:0 22px") + sp("EMOTION", "rw yu w", "position:relative")
           + sp("·", "rd y", "margin:0 22px") + sp("BODY", "rw yu w", "position:relative"))
    body = [amb_html(CX, 880, 1500),
            pdust("far", 11, 150, 2.6, .32, .8, 2.2),
            cvs("cS"), f'<div class="fs" id="soft">{cvs("cF", "filter:blur(4px)")}</div>',
            hands, orb_html(0, "thought"), orb_html(1, "emotion"), orb_html(2, "body"),
            cvs("cP"),
            label("AT THE BEGINNING", L + 24, 318, "lab", 30, Y),
            f'<div class="rule" id="lr" style="left:{L + 24}px;top:364px;width:150px;transform-origin:left"></div>',
            '<div class="fs" id="top">',
            box("hl1", 400, sp("LET", "lw bh y") + " " + sp("GO", "lw bh y"), f"font-size:128px;line-height:1;{sh}"),
            box("row", ROWY, row, f"font-size:46px;line-height:1;{sh}"),
            '</div>',
            box("su", SURY, sp("surrender.", "bh y"), f"font-size:128px;line-height:1;text-shadow:0 4px 26px rgba(0,0,0,.85),0 1px 3px rgba(0,0,0,.7);"),
            box("tw", SURY + 152, sp("TO", "tww yu w") + " " + sp("THIS", "tww yu w") + " " + sp("WORLD", "tww yu w"),
                f"font-size:56px;line-height:1;text-shadow:0 4px 22px rgba(0,0,0,.85),0 1px 3px rgba(0,0,0,.7);"),
            '<div class="a" id="sweep" style="left:0;top:-300px;width:420px;height:2600px;opacity:0;mix-blend-mode:screen;filter:blur(36px);'
            'transform:rotate(14deg);background:linear-gradient(90deg,rgba(255,236,150,0),rgba(255,236,150,.12) 50%,rgba(255,236,150,0))"></div>',
            pdust("near", 37, 16, 3.5, .45, 2.5, 4.5)]
    body = f'<div class="fs" id="pcam" style="transform-origin:{CX}px 900px">{"".join(body)}</div>'

    strike_html = '<div class="sk" style="position:absolute;left:-6px;right:-6px;top:50%;height:3px;margin-top:-2px;background:#FFE300;box-shadow:0 0 12px rgba(255,227,0,.6);transform:scaleX(0);transform-origin:left center"></div>'
    nouns = [g1[4], g2[4], g3[4]]
    jsl = [js,
           # inject the strike bars into the three row words
           f'document.querySelectorAll("#row .rw").forEach(e=>e.insertAdjacentHTML("beforeend",{json.dumps(strike_html)}));',
           f'tl.fromTo("#pcam",{{scale:.97}},{{scale:1.03,duration:{dur:.2f},ease:"power1.out"}},0);', ambient(dur, (1, 1)),
           f'tl.fromTo("#far",{{x:20,y:12}},{{x:-30,y:-16,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#near",{{x:80,y:30}},{{x:-120,y:-40,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#soft",{{x:-6}},{{x:6,duration:{dur:.2f},ease:"sine.inOut"}},0);',
           # the hands draw from frame 0 and breathe
           'draw("#hands .hd",0.0,1.5,"sine.inOut");draw("#hands .fa",0.15,1.2,"sine.out");draw("#hands .hc",1.0,.9);',
           f'tl.fromTo("#hands",{{y:6}},{{y:-6,duration:2.6,ease:"sine.inOut",repeat:{int(dur / 2.6) + 1},yoyo:true}},0);',
           # orb icons draw as the orbs fade in (orb opacity / motion is driven in render)
           *[f'draw("#i{k} .d",{TIN[k] + .1:.3f},1.0);' for k in range(3)],
           # AT THE BEGINNING
           words_on("#lab", [a0[0]], .05, .6), f'grow("#lr",{a0[2]:.3f},.8);',
           # LET GO lands on the first "let go"; a breath on the next two
           words_on("#hl1 .lw", [g1[0], g1[1]], .06, .55, 30, 14),
           f'tl.fromTo("#hl1",{{scale:1.18,transformOrigin:"50% 60%"}},{{scale:1,duration:.85,ease:"expo.out",immediateRender:false}},{g1[1] - .06:.3f});',
           f'tl.fromTo("#hl1",{{textShadow:"0 0 0px rgba(255,227,0,0)"}},{{textShadow:"0 0 40px rgba(255,227,0,.5)",duration:.8}},{g1[1]:.3f});',
           *[f'tl.to("#hl1",{{scale:1.07,duration:.16,ease:"power2.out"}},{t - .04:.3f});tl.to("#hl1",{{scale:1,duration:.6,ease:"expo.out"}},{t + .12:.3f});'
             for t in (g2[0], g3[0])],
           # the row: each word lands on its spoken noun, then a thin strike draws and it dims as the orb dissolves
           words_on("#row .rw", nouns, .06, .55, 24, 12),
           words_on("#row .rd", [g2[4], g3[4]], .1, .5, 0, 6),
           *[f'tl.to("#row .rw:nth-of-type({2 * k + 1}) .sk",{{scaleX:1,duration:.45,ease:"expo.out"}},{nouns[k] + .38:.3f});'
             f'tl.to("#row .rw:nth-of-type({2 * k + 1})",{{opacity:.5,duration:.6,ease:"power2.out"}},{nouns[k] + .45:.3f});' for k in range(3)],
           # surrender: the top block steps back, the palms warm, surrender. lands in the light, TO THIS WORLD on "this world"
           f'tl.to("#top",{{opacity:.68,duration:.7,ease:"power2.out"}},{t_sur - .3:.3f});',
           f'tl.to("#hands .wl",{{stroke:"#FFE9A6",duration:1.0,ease:"power2.out"}},{t_sur - .1:.3f});',
           f'tl.to("#hands",{{filter:"drop-shadow(0 0 10px rgba(255,214,90,.7))",duration:1.0}},{t_sur - .1:.3f});',
           words_on("#su span", [t_sur], .06, .65, 34, 16),
           f'tl.fromTo("#su",{{scale:1.2,transformOrigin:"50% 60%"}},{{scale:1,duration:.9,ease:"expo.out",immediateRender:false}},{t_sur - .06:.3f});',
           f'tl.fromTo("#su",{{textShadow:"0 0 0px rgba(255,227,0,0),0 4px 26px rgba(0,0,0,.85)"}},{{textShadow:"0 0 40px rgba(255,227,0,.45),0 4px 26px rgba(0,0,0,.85)",duration:.8}},{t_sur:.3f});',
           f'tl.fromTo("#sweep",{{x:-600,opacity:1}},{{x:1300,opacity:1,duration:1.8,ease:"power1.inOut"}},{t_sur - .05:.3f});',
           words_on("#tw .tww", [w3[1] - .1, w3[1], w3[2]], .06, .55, 24, 12),
           ]
    write(name, body, "\n".join(x for x in jsl if x), dur)
    print("beats", {k: v for k, v in T.items()}, "dur", dur)


if __name__ == "__main__":
    assert PORTRAIT and SAFE_CENTER, "run with GFX_PORTRAIT=1 GFX_SAFE_CENTER=1"
    build(); render("s4_letgo"); print(stills("s4_letgo", 8))
