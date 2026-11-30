"""PORTRAIT (9:16) explainer for Short s2 (Luang Pi Peem), cue "s2_reap":
"It's something that's reasonable, because you reap what you sow, okay."  (Whisper wrote "leave": we show REAP)
Calm botanical line art on the black paper:
  SOMETHING THAT'S REASONABLE (small tracked label, word by word)
  a single seed drops into a soil line, roots and a sprout with two seed leaves grow while he says "reasonable";
  a faint dotted circle foreshadows the loop on "because";
  YOU reap (YU white + BH yellow) lands on "you reap", the plant warms;
  WHAT YOU SOW. lands word by word while the sprout opens into a small glowing lotus-like bloom,
  and a two-part arrow loop (seed -> plant on the left, plant -> seed on the right) draws closed around them,
  then a comet keeps travelling the loop to the end.
Layout in the safe box x 64-888 / y 288-1600 (centre x 476); GFX_SAFE_CENTER scales it to x 192-888.
Run: cd gfx2 && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 PATH=$HOME/.local/bin:$PATH /Users/aktorking/.ai-video-editor/venv/bin/python g_s2_reap.py"""
import sys, json, random, math; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

CX, CY, R = 476, 1000, 245                        # loop centre / radius
SOIL, SEEDY, BLOOMY = 1120, 1138, 856              # soil line, seed centre, bloom core
OX, OY, CVW, CVH = 220, 100, 1400, 2400
L, WD = 64, 824
A1, A2 = (100, 250), (280, 440)
K = 1.25                                           # the whole diagram (svg + canvases) is drawn 1.25x about (CX, CY)                    # loop arcs in degrees (90 = bottom, the seed; 270 = top, the plant)


def pdust(idn, seed, n, blur, op, rmin, rmax):
    r = random.Random(seed)
    c = "".join(f'<circle cx="{r.uniform(-180, 1130):.0f}" cy="{r.uniform(-80, 2240):.0f}" r="{r.uniform(rmin, rmax):.1f}" '
                f'fill="{"#FFFFFF" if r.random() > .3 else Y}" opacity="{r.uniform(.25, 1) * op:.2f}"/>' for _ in range(n))
    return (f'<div class="fs" id="{idn}" style="filter:blur({blur}px)"><svg class="a" style="left:-180px;top:-80px;width:1310px;height:2320px" '
            f'viewBox="-180 -80 1310 2320">{c}</svg></div>')


def P(a, r=R):
    a = math.radians(a); return CX + r * math.cos(a), CY + r * math.sin(a)


JSR = r"""
const CX=__CX__,CY=__CY__,R=__R__,SOIL=__SOIL__,SEEDY=__SEEDY__,BLOOMY=__BLOOMY__,OX=__OX__,OY=__OY__,CVW=__CVW__,CVH=__CVH__,DUR=__DUR__;
const TLAND=__TLAND__,TGROW=__TGROW__,TREAP=__TREAP__,TBLOOM=__TBLOOM__,TA1=__TA1__,DA1=__DA1__,TA2=__TA2__,DA2=__DA2__,TOK=__TOK__;
const A1=[__A1__],A2=[__A2__],POL=__POL__;
const cv=id=>document.getElementById(id).getContext("2d");
const cS=cv("cS"),cN=cv("cN");
const K=__K__;const wipeC=c=>{c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,CVW,CVH);c.setTransform(K,0,0,K,OX+CX*(1-K),OY+CY*(1-K))};
const cl=(x,a,b)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)};
const io=p=>p<.5?2*p*p:1-Math.pow(-2*p+2,2)/2;
const kick=(t,t0,k)=>t<t0?0:Math.exp(-(t-t0)*k);
function glow(c,x,y,r,col,a){if(a<=0.003||r<=0)return;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(1,`rgba(${col},0)`);
  c.fillStyle=g;c.beginPath();c.arc(x,y,r,0,6.2832);c.fill()}
const pt=a=>[CX+R*Math.cos(a*Math.PI/180),CY+R*Math.sin(a*Math.PI/180)];
function head(c,a,e){const [x,y]=pt(a);glow(c,x,y,40,"255,227,0",.7*e);glow(c,x,y,12,"255,250,225",.95*e)}
function render(t){
  const land=ss(TLAND-.05,TLAND+.6,t),grow=ss(TGROW,TGROW+1.6,t),reap=ss(TREAP-.1,TREAP+.6,t),bl=ss(TBLOOM,TBLOOM+.9,t),br=1+.06*Math.sin(t*2.1);
  // ---- warm wash around the plant
  wipeC(cS);
  glow(cS,CX,CY,560,"255,206,60",(.05+.05*grow+.06*reap+.07*bl)*br);
  glow(cS,CX,BLOOMY,260,"255,232,140",.2*bl*br);
  cS.save();cS.translate(CX,SOIL);cS.scale(1,.18);glow(cS,0,0,380,"255,214,90",(.10*land+.06*grow)*br);cS.restore();
  // ---- crisp layer: seed glow, landing flash, bloom core, pollen, arc heads, comet
  wipeC(cN);
  if(t>TLAND-.05){const d=t-TLAND+.05;glow(cN,CX,SOIL,90+d*120,"255,236,150",.45*Math.exp(-d*3))}
  glow(cN,CX,SEEDY,46*br,"255,227,0",(.18+.22*grow+.15*reap)*ss(.12,.3,t));
  if(bl>.005){glow(cN,CX,BLOOMY,120*br,"255,227,0",.42*bl);glow(cN,CX,BLOOMY,36*br,"255,250,225",.9*bl);
    cN.fillStyle=`rgba(255,255,240,${bl})`;cN.beginPath();cN.arc(CX,BLOOMY,5.5,0,6.2832);cN.fill();
    for(const p of POL){const u=((t*p[2]+p[1])%1+1)%1,y=BLOOMY-10-u*150,x=CX+p[0]*(.3+u)+8*Math.sin(t*1.1+p[1]*9);
      const a=ss(0,.15,u)*(1-ss(.55,1,u))*bl*(.6+.4*Math.sin(t*3+p[1]*21));if(a<.01)continue;
      cN.fillStyle=`rgba(255,240,180,${a})`;cN.beginPath();cN.arc(x,y,p[3],0,6.2832);cN.fill()}}
  if(t>TBLOOM){const d=t-TBLOOM;cN.strokeStyle=`rgba(255,227,0,${.5*Math.exp(-d*2.2)})`;cN.lineWidth=2;cN.beginPath();cN.arc(CX,BLOOMY,40+d*260,0,6.2832);cN.stroke()}
  if(t>TOK){const d=t-TOK;cN.strokeStyle=`rgba(255,255,255,${.35*Math.exp(-d*2.6)})`;cN.lineWidth=1.4;cN.beginPath();cN.arc(CX,BLOOMY,30+d*200,0,6.2832);cN.stroke()}
  const p1=io(cl((t-TA1)/DA1,0,1)),p2=io(cl((t-TA2)/DA2,0,1));
  if(p1>0&&p1<1)head(cN,A1[0]+(A1[1]-A1[0])*p1,ss(0,.1,p1)*(1-ss(.9,1,p1)));
  if(p2>0&&p2<1)head(cN,A2[0]+(A2[1]-A2[0])*p2,ss(0,.1,p2)*(1-ss(.9,1,p2)));
  // the comet keeps travelling the closed loop
  const tc=TA2+DA2;if(t>tc){const e=ss(tc,tc+.4,t),a=A2[1]+(t-tc)*120;
    for(let k=0;k<7;k++){const [x,y]=pt(a-k*4.5);glow(cN,x,y,26-k*2.6,"255,227,0",.55*e*(1-k/7))}
    const [x,y]=pt(a);glow(cN,x,y,10,"255,250,225",.95*e)}
}
const st={t:0};tl.to(st,{t:DUR,duration:DUR,ease:"none",onUpdate:()=>render(st.t)},0);render(0);
"""


def build(name="s2_reap", cue="s2_reap"):
    c = Cue(cue); dur = c.dur
    lab = times(c, "something that's reasonable")          # SOMETHING THAT'S REASONABLE
    t_its = c.at("it's", after=0)
    t_bec = c.at("because"); t_you = c.at("you"); t_reap = c.at("leave")    # Whisper "leave" = "reap"
    wys = times(c, "what you sow"); t_ok = c.at("okay")
    T = dict(TLAND=t_its + .5, TGROW=lab[0] + .3, TREAP=t_reap, TBLOOM=wys[2] + .05,
             TA1=wys[0], DA1=.65, TA2=wys[2] + .05, DA2=.75, TOK=t_ok)

    r = random.Random(4)
    pol = [[round(r.uniform(-60, 60), 1), round(r.random(), 3), round(r.uniform(.25, .45), 3), round(r.uniform(1, 2.2), 2)] for _ in range(16)]
    js = JSR
    for k, v in dict(CX=CX, CY=CY, R=R, SOIL=SOIL, SEEDY=SEEDY, BLOOMY=BLOOMY, OX=OX, OY=OY, CVW=CVW, CVH=CVH, DUR=f"{dur:.3f}", K=K,
                     A1=f"{A1[0]},{A1[1]}", A2=f"{A2[0]},{A2[1]}", POL=json.dumps(pol),
                     **{k: f"{v:.3f}" for k, v in T.items()}).items():
        js = js.replace(f"__{k}__", str(v))

    cvs = lambda idn, blur: (f'<canvas id="{idn}" width="{CVW}" height="{CVH}" class="a" '
                             f'style="left:{-OX}px;top:{-OY}px;width:{CVW}px;height:{CVH}px;{blur}"></canvas>')
    sh = "text-shadow:0 4px 22px rgba(0,0,0,.65),0 1px 3px rgba(0,0,0,.6);"
    box = lambda idn, top, inner, extra="", cls="": (f'<div class="a {cls}" id="{idn}" style="left:{L}px;top:{top}px;width:{WD}px;'
                                                     f'text-align:center;white-space:nowrap;{extra}">{inner}</div>')
    sp = lambda t, cls, extra="": f'<span class="{cls}" style="display:inline-block;{extra}">{escape(t)}</span>'
    dsh = "stroke-dasharray:1 1;stroke-dashoffset:1"
    ln = lambda idn, d, col, w, extra="", cls="d": (f'<path id="{idn}" class="ln {cls}" pathLength="1" d="{d}" stroke="{col}" stroke-width="{w}" '
                                                    f'style="{dsh};{extra}"/>')
    leaf = lambda idn, d, rib: (f'<g id="{idn}"><path class="lf" d="{d}" style="fill:rgba(255,227,0,.10);opacity:0"/>'
                                + ln(idn + "o", d, Y, 2.2) + ln(idn + "r", rib, Y, 1.3, "opacity:.7") + '</g>')
    WS = "#F1EDE2"
    # ---- the plant (one group, sways gently about the stem base)
    plant = (ln("rt1", f"M476 1152C474 1170 468 1186 456 1202", WS, 1.5, "opacity:.6") +
             ln("rt2", f"M477 1152C481 1172 489 1186 500 1196", WS, 1.5, "opacity:.6") +
             ln("rt3", f"M470 1180C462 1186 452 1188 442 1186", WS, 1.2, "opacity:.45") +
             ln("st1", "M476 1122C478 1095 473 1066 476 1040", WS, 2.4) +
             leaf("c1l", "M476 1042C462 1020 440 1015 422 1024C436 1044 458 1050 476 1042Z", "M476 1042Q450 1030 424 1025") +
             leaf("c1r", "M476 1042C490 1020 512 1015 530 1024C516 1044 494 1050 476 1042Z", "M476 1042Q502 1030 528 1025") +
             ln("st2", f"M476 1040C471 1000 482 940 476 {BLOOMY + 30}", WS, 2.4) +
             leaf("l2l", "M476 962C452 930 418 922 390 932C412 962 446 974 476 962Z", "M476 962Q434 944 394 933") +
             leaf("l2r", "M476 990C500 958 534 950 562 960C540 990 506 1001 476 990Z", "M476 990Q518 972 558 961") +
             # the bloom: a small lotus-like flower (centre petal, two side petals, two low outer petals)
             '<g id="bloom" style="filter:drop-shadow(0 0 7px rgba(255,227,0,.8))">' +
             ln("p1", f"M476 {BLOOMY + 30}C458 {BLOOMY + 8} 460 {BLOOMY - 22} 476 {BLOOMY - 44}C492 {BLOOMY - 22} 494 {BLOOMY + 8} 476 {BLOOMY + 30}Z", Y, 2.2, "", "d pt") +
             ln("p2", f"M476 {BLOOMY + 30}C450 {BLOOMY + 26} 430 {BLOOMY + 4} 426 {BLOOMY - 24}C450 {BLOOMY - 14} 468 {BLOOMY + 6} 476 {BLOOMY + 30}Z", Y, 2.2, "", "d pt") +
             ln("p3", f"M476 {BLOOMY + 30}C502 {BLOOMY + 26} 522 {BLOOMY + 4} 526 {BLOOMY - 24}C502 {BLOOMY - 14} 484 {BLOOMY + 6} 476 {BLOOMY + 30}Z", Y, 2.2, "", "d pt") +
             ln("p4", f"M474 {BLOOMY + 32}C446 {BLOOMY + 36} 420 {BLOOMY + 28} 404 {BLOOMY + 12}C430 {BLOOMY + 8} 456 {BLOOMY + 16} 474 {BLOOMY + 32}Z", Y, 1.8, "opacity:.75", "d pt") +
             ln("p5", f"M478 {BLOOMY + 32}C506 {BLOOMY + 36} 532 {BLOOMY + 28} 548 {BLOOMY + 12}C522 {BLOOMY + 8} 496 {BLOOMY + 16} 478 {BLOOMY + 32}Z", Y, 1.8, "opacity:.75", "d pt") +
             '</g>')
    # ---- soil texture (faint short strokes) and the seed
    rr = random.Random(12); soil = ""
    for row, y in enumerate((1158, 1192, 1224)):
        for _ in range(7 - row * 2):
            x = rr.uniform(200 + row * 50, 740 - row * 50)
            if abs(x - CX) < 40: continue
            soil += f'<path d="M{x:.0f} {y + rr.uniform(-6, 6):.0f}h{rr.uniform(10, 22):.0f}" stroke="#FFFFFF" stroke-width="1.4" stroke-linecap="round" opacity=".16"/>'
    seed = (f'<g id="seed"><ellipse cx="{CX}" cy="{SEEDY}" rx="12" ry="16" transform="rotate(18 {CX} {SEEDY})" '
            f'fill="#17140A" stroke="{Y}" stroke-width="2.4"/><path d="M{CX - 3} {SEEDY - 9}Q{CX + 4} {SEEDY} {CX + 2} {SEEDY + 10}" fill="none" stroke="{Y}" '
            f'stroke-width="1.3" opacity=".7"/></g>')
    # ---- the loop: faint dotted guide, two drawn arcs with arrowheads
    def arc(idn, a0, a1):
        (x0, y0), (x1, y1) = P(a0), P(a1)
        return ln(idn, f"M{x0:.1f} {y0:.1f}A{R} {R} 0 0 1 {x1:.1f} {y1:.1f}", Y, 3, "filter:drop-shadow(0 0 6px rgba(255,227,0,.7))")
    def arrowhead(idn, a):
        x, y = P(a); ang = math.degrees(math.atan2(math.cos(math.radians(a)), -math.sin(math.radians(a))))
        return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})"><path id="{idn}" d="M-17 -11L1 0L-17 11" fill="none" stroke="{Y}" '
                f'stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="opacity:0;filter:drop-shadow(0 0 6px rgba(255,227,0,.7))"/></g>')
    loop = (f'<circle id="guide" cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-dasharray="2 13" style="opacity:0"/>'
            + arc("a1", *A1) + arc("a2", *A2) + arrowhead("ah1", A1[1]) + arrowhead("ah2", A2[1]))
    vb = f"{CX - CX / K:.2f} {CY - CY / K:.2f} {1080 / K:.2f} {1920 / K:.2f}"
    svg = (f'<svg class="a" style="left:0;top:0;width:1080px;height:1920px" viewBox="{vb}">'
           f'<g id="soilx" style="opacity:0">{soil}</g>{loop}'
           f'<g id="plant">{plant}</g>{seed}'
           f'<ellipse id="rp1" cx="{CX}" cy="{SOIL}" rx="22" ry="5" fill="none" stroke="{Y}" stroke-width="1.6" style="opacity:0"/>'
           f'<ellipse id="rp2" cx="{CX}" cy="{SOIL}" rx="22" ry="5" fill="none" stroke="#FFFFFF" stroke-width="1.2" style="opacity:0"/></svg>')
    labw = " ".join(sp(w, "lw") for w in ("SOMETHING", "THAT'S", "REASONABLE"))
    body = [amb_html(CX, 950, 1500),
            pdust("far", 11, 150, 2.6, .32, .8, 2.2),
            cvs("cS", ""),
            f'<div class="a" id="soil" style="left:{L + 40}px;top:{CY + (SOIL - CY) * K - 1:.0f}px;width:{WD - 80}px;height:2px;transform-origin:50% 50%;'
            'background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,248,225,.7) 25%,rgba(255,248,225,.85) 50%,rgba(255,248,225,.7) 75%,rgba(255,255,255,0))"></div>',
            svg, cvs("cN", ""),
            box("lab", 314, labw, f"font-size:30px;line-height:1;color:{Y};{sh}", "mm"),
            f'<div class="rule" id="lr" style="left:{CX - 60}px;top:358px;width:120px;transform-origin:50% 50%"></div>',
            box("h1", 392, sp("YOU", "hw yu w", "font-size:100px") + sp("reap", "hw bh y", "font-size:136px;margin-left:30px"),
                f"line-height:1;{sh}"),
            box("h2", 556, sp("WHAT", "sw yu w") + " " + sp("YOU", "sw yu w") + " " + sp("SOW.", "sw yu y"), f"font-size:68px;line-height:1;{sh}"),
            pdust("near", 37, 16, 3.5, .45, 2.5, 4.5)]
    body = f'<div class="fs" id="pcam" style="transform-origin:{CX}px {CY}px">{"".join(body)}</div>'

    tg = T["TGROW"]
    jsl = [js, f'push("#pcam",{dur:.2f},1,1.03);', ambient(dur, (1, 1)),
           f'tl.fromTo("#far",{{x:20,y:12}},{{x:-30,y:-16,duration:{dur:.2f},ease:"none"}},0);',
           f'tl.fromTo("#near",{{x:80,y:30}},{{x:-120,y:-40,duration:{dur:.2f},ease:"none"}},0);',
           # soil line, then the seed drops into it
           f'tl.fromTo("#soil",{{scaleX:0,opacity:.2}},{{scaleX:1,opacity:1,duration:.9,ease:"expo.out"}},0);',
           'tl.to("#soilx",{opacity:1,duration:1.2},.3);',
           f'tl.fromTo("#seed",{{opacity:0}},{{opacity:1,duration:.15}},{t_its:.3f});',
           f'tl.fromTo("#seed",{{y:-300}},{{y:-22,duration:{T["TLAND"] - t_its:.3f},ease:"power2.in"}},{t_its:.3f});',
           f'tl.to("#seed",{{y:0,duration:.45,ease:"power2.out"}},{T["TLAND"]:.3f});',
           f'tl.fromTo(["#rp1","#rp2"],{{opacity:.9,scale:1,svgOrigin:"{CX} {SOIL}"}},{{opacity:0,scale:5.5,svgOrigin:"{CX} {SOIL}",duration:.9,ease:"expo.out",stagger:.12}},{T["TLAND"]:.3f});',
           # roots, stem and two seed leaves grow through "something that's reasonable"
           f'tl.fromTo(["#rt1","#rt2","#rt3"],{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:.8,ease:"power2.out",stagger:.15}},{tg:.3f});',
           f'draw("#st1",{tg + .15:.3f},1.1,"power2.out");',
           f'draw(["#c1lo","#c1ro"],{lab[2] + .05:.3f},.9);draw(["#c1lr","#c1rr"],{lab[2] + .4:.3f},.6);',
           f'tl.to("#c1l .lf,#c1r .lf",{{opacity:1,duration:.6}},{lab[2] + .5:.3f});',
           f'tl.fromTo(["#c1l","#c1r"],{{scale:.4,svgOrigin:"476 1042"}},{{scale:1,svgOrigin:"476 1042",duration:1.0,ease:"expo.out"}},{lab[2] + .05:.3f});',
           f'tl.fromTo("#plant",{{rotation:-1.3,svgOrigin:"476 1122"}},{{rotation:1.3,svgOrigin:"476 1122",duration:1.7,ease:"sine.inOut",repeat:4,yoyo:true}},0);',
           # label
           words_on("#lab .lw", lab, .06, .6, 22, 10), f'tl.fromTo("#lr",{{scaleX:0}},{{scaleX:1,duration:.7,ease:"expo.out"}},{lab[2]:.3f});',
           # the loop is foreshadowed on "because"
           f'tl.to("#guide",{{opacity:.22,duration:.9}},{t_bec:.3f});',
           f'tl.fromTo("#guide",{{rotation:0,svgOrigin:"{CX} {CY}"}},{{rotation:24,svgOrigin:"{CX} {CY}",duration:{dur:.2f},ease:"none"}},0);',
           # YOU reap
           words_on("#h1 .hw", [t_you, t_reap], .06, .6, 30, 14),
           f'tl.fromTo("#h1 .bh",{{scale:1.18,transformOrigin:"50% 60%"}},{{scale:1,duration:.85,ease:"expo.out",immediateRender:false}},{t_reap - .06:.3f});',
           f'tl.fromTo("#h1 .bh",{{textShadow:"0 0 0px rgba(255,227,0,0)"}},{{textShadow:"0 0 38px rgba(255,227,0,.45)",duration:.8}},{t_reap:.3f});',
           # WHAT YOU SOW. while the sprout opens into a bloom and the loop closes
           words_on("#h2 .sw", wys, .06, .55, 26, 12),
           f'draw("#st2",{wys[0] - .1:.3f},.8,"power2.out");',
           f'draw(["#l2lo","#l2ro"],{wys[0] + .15:.3f},.8);draw(["#l2lr","#l2rr"],{wys[0] + .45:.3f},.6);',
           f'tl.to("#l2l .lf,#l2r .lf",{{opacity:1,duration:.6}},{wys[0] + .5:.3f});',
           f'tl.fromTo("#l2l",{{scale:.3,svgOrigin:"476 962"}},{{scale:1,svgOrigin:"476 962",duration:1.0,ease:"expo.out"}},{wys[0] + .15:.3f});',
           f'tl.fromTo("#l2r",{{scale:.3,svgOrigin:"476 990"}},{{scale:1,svgOrigin:"476 990",duration:1.0,ease:"expo.out"}},{wys[0] + .2:.3f});',
           f'tl.fromTo("#bloom .pt",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:.7,ease:"power2.out",stagger:.07}},{T["TBLOOM"]:.3f});',
           f'tl.fromTo("#bloom",{{scale:.5,svgOrigin:"476 {BLOOMY + 30}"}},{{scale:1,svgOrigin:"476 {BLOOMY + 30}",duration:1.1,ease:"expo.out"}},{T["TBLOOM"]:.3f});',
           f'tl.fromTo("#bloom",{{scale:1}},{{scale:1.06,svgOrigin:"476 {BLOOMY + 30}",duration:{dur - T["TBLOOM"] - 1.1:.2f},ease:"sine.inOut",immediateRender:false}},{T["TBLOOM"] + 1.1:.3f});',
           f'draw("#a1",{T["TA1"]:.3f},{T["DA1"]:.2f},"power2.inOut");draw("#a2",{T["TA2"]:.3f},{T["DA2"]:.2f},"power2.inOut");',
           ]
    jsl += [f'tl.fromTo("#ah1",{{opacity:0,scale:.4,transformOrigin:"100% 50%"}},{{opacity:1,scale:1,duration:.35,ease:"back.out(2.4)"}},{T["TA1"] + T["DA1"] - .08:.3f});',
            f'tl.fromTo("#ah2",{{opacity:0,scale:.4,transformOrigin:"100% 50%"}},{{opacity:1,scale:1,duration:.35,ease:"back.out(2.4)"}},{T["TA2"] + T["DA2"] - .08:.3f});']
    write(name, body, "\n".join(x for x in jsl if x), dur)
    print("beats", {k: round(v, 2) for k, v in T.items()}, "label", lab, "what you sow", wys, "dur", dur)


if __name__ == "__main__":
    assert PORTRAIT and SAFE_CENTER, "run with GFX_PORTRAIT=1 GFX_SAFE_CENTER=1"
    build(); render("s2_reap"); print(stills("s2_reap", 8))
