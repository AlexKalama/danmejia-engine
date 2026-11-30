"""Graphic beats for the full body, in the approved sample look (YU-Helvetica caps + Bodoni-H yellow, soft shadow patch,
giant Archivo words with ink texture and glow) plus clean cards with in-house icons for the practical tips.
Every element is its own layer (cropped PNG + position) so elements arrive one by one on the spoken words.
Out: full/gfx/*.png, full/gfx.json [{png, x, y, t0, t1, fin, fout, rise, (xe, ye) motion expressions}]"""
import json, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import full_plan as F, proj
W, H = 3840, 2160; SS = 3          # icons are drawn at 3x and downsampled for clean edges
FD = proj.fonts_dir + "/"
os.makedirs("full/gfx", exist_ok=True)
Y = (255, 227, 0, 255); WH = (250, 246, 235, 255); INK = (14, 14, 16, 255); DIM = (250, 246, 235, 150)
def font(name, size): return ImageFont.truetype(FD + name, size)
def archivo(size):
    f = ImageFont.truetype(FD + "Archivo.ttf", size); f.set_variation_by_axes([900, 125]); return f
HB = lambda s: font("YUHelveticaBold.ttf", s); BD = lambda s: font("BodoniHBoldItalic.ttf", s)
OUT = []
def layer(name, img, t0, t1, fin=.32, fout=.3, rise=26, pad=0, **kw):
    """crop to content, save, register"""
    bb = img.getbbox()
    if bb is None: return
    x0, y0 = max(bb[0] - pad, 0), max(bb[1] - pad, 0); x1, y1 = min(bb[2] + pad, W), min(bb[3] + pad, H)
    img.crop((x0, y0, x1, y1)).save(f"full/gfx/{name}.png")
    OUT.append(dict(png=f"full/gfx/{name}.png", x=x0, y=y0, t0=round(t0, 3), t1=round(t1, 3), fin=fin, fout=fout, rise=rise, **kw))
def canvas(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def tracked(d, xy, text, f, fill, track=0.0):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + track * f.size
    return x
def shadowed(img, patch=True, strength=.55, blur=14):
    """the sample's soft shadow + a soft dark patch so type reads on bright sky"""
    a = img.split()[3]; sh = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * strength)
    m = np.array(sh)
    if patch and img.getbbox():
        bb = img.getbbox(); p = Image.new("L", (W, H), 0)
        ImageDraw.Draw(p).rounded_rectangle([bb[0] - 90, bb[1] - 70, bb[2] + 110, bb[3] + 70], radius=80, fill=120)
        m = np.maximum(m, np.array(p.filter(ImageFilter.GaussianBlur(60))))
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0)); base.putalpha(Image.fromarray(m)); base.alpha_composite(img); return base
def panel(box, radius=56, alpha=158):
    """dark glass card: soft shadow, translucent near-black fill, hairline border, faint top sheen"""
    x0, y0, x1, y1 = box; img = canvas()
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 24, x1, y1 + 24], radius=radius, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(46)); s = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s.putalpha(sh); img.alpha_composite(s)
    big = Image.new("RGBA", ((x1 - x0) * SS, (y1 - y0) * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    d.rounded_rectangle([0, 0, big.width - 1, big.height - 1], radius=radius * SS, fill=(16, 16, 19, alpha), outline=(255, 255, 255, 40), width=2 * SS)
    sheen = Image.new("L", big.size, 0); ImageDraw.Draw(sheen).rounded_rectangle([2 * SS, 2 * SS, big.width - 2 * SS, big.height // 3], radius=radius * SS, fill=14)
    big.alpha_composite(Image.merge("RGBA", (sheen.point(lambda v: 255), sheen.point(lambda v: 255), sheen.point(lambda v: 255), sheen)))
    img.alpha_composite(big.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0)); return img

# ------------------------------------------------------------------ icons (yellow rounded tile, near-black glyph)
def tile(size=150, glyph="pin", bg=Y, fg=INK):
    S = size * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * .26), fill=bg)
    c = S / 2; u = S / 100; lw = int(7 * u)
    if glyph == "pin":
        d.ellipse([c - 22 * u, 22 * u, c + 22 * u, 66 * u], fill=fg); d.polygon([(c - 19 * u, 55 * u), (c + 19 * u, 55 * u), (c, 82 * u)], fill=fg)
        d.ellipse([c - 8 * u, 36 * u, c + 8 * u, 52 * u], fill=bg)
    elif glyph == "card":
        d.rounded_rectangle([18 * u, 28 * u, 82 * u, 72 * u], radius=int(7 * u), outline=fg, width=lw); d.rectangle([18 * u, 38 * u, 82 * u, 47 * u], fill=fg)
        d.rounded_rectangle([28 * u, 56 * u, 46 * u, 62 * u], radius=int(3 * u), fill=fg)
    elif glyph == "shield":
        pts = [(c, 16 * u), (78 * u, 28 * u), (76 * u, 54 * u), (c, 86 * u), (24 * u, 54 * u), (22 * u, 28 * u)]
        d.polygon(pts, fill=fg); d.line([(37 * u, 51 * u), (47 * u, 61 * u), (65 * u, 40 * u)], fill=bg, width=lw, joint="curve")
    elif glyph == "id":
        d.rounded_rectangle([16 * u, 26 * u, 84 * u, 74 * u], radius=int(7 * u), outline=fg, width=lw)
        d.ellipse([27 * u, 36 * u, 43 * u, 52 * u], fill=fg); d.pieslice([23 * u, 50 * u, 47 * u, 74 * u], 180, 360, fill=fg)
        for yy in (40, 50, 60): d.rounded_rectangle([53 * u, (yy - 2.5) * u, 74 * u, (yy + 2.5) * u], radius=int(2 * u), fill=fg)
    elif glyph == "qr":
        for (x, y) in ((22, 22), (58, 22), (22, 58)):
            d.rounded_rectangle([x * u, y * u, (x + 20) * u, (y + 20) * u], radius=int(4 * u), outline=fg, width=int(6 * u)); d.rectangle([(x + 7) * u, (y + 7) * u, (x + 13) * u, (y + 13) * u], fill=fg)
        for (x, y) in ((60, 60), (70, 70), (60, 74), (74, 60)): d.rectangle([x * u, y * u, (x + 7) * u, (y + 7) * u], fill=fg)
    elif glyph == "bulb":
        d.ellipse([30 * u, 16 * u, 70 * u, 58 * u], fill=fg); d.polygon([(36 * u, 50 * u), (64 * u, 50 * u), (58 * u, 68 * u), (42 * u, 68 * u)], fill=fg)
        d.rounded_rectangle([41 * u, 71 * u, 59 * u, 77 * u], radius=int(3 * u), fill=fg); d.rounded_rectangle([44 * u, 80 * u, 56 * u, 85 * u], radius=int(3 * u), fill=fg)
    elif glyph == "split":
        d.ellipse([16 * u, 30 * u, 54 * u, 68 * u], outline=fg, width=lw); d.ellipse([46 * u, 30 * u, 84 * u, 68 * u], outline=fg, width=lw)
    elif glyph == "check":
        d.line([(28 * u, 52 * u), (43 * u, 67 * u), (73 * u, 34 * u)], fill=fg, width=int(10 * u), joint="curve")
    elif glyph == "cross":
        d.line([(32 * u, 32 * u), (68 * u, 68 * u)], fill=fg, width=int(10 * u)); d.line([(68 * u, 32 * u), (32 * u, 68 * u)], fill=fg, width=int(10 * u))
    elif glyph == "chat":
        d.rounded_rectangle([18 * u, 22 * u, 82 * u, 66 * u], radius=int(16 * u), fill=fg); d.polygon([(32 * u, 62 * u), (30 * u, 82 * u), (50 * u, 64 * u)], fill=fg)
        for x in (36, 50, 64): d.ellipse([(x - 4.5) * u, 40 * u, (x + 4.5) * u, 49 * u], fill=bg)
    elif glyph == "plane":
        d.polygon([(c, 12 * u), (c + 7 * u, 22 * u), (c + 7 * u, 42 * u), (88 * u, 60 * u), (88 * u, 68 * u), (c + 7 * u, 58 * u), (c + 6 * u, 76 * u),
                   (c + 16 * u, 84 * u), (c + 16 * u, 90 * u), (c, 86 * u), (c - 16 * u, 90 * u), (c - 16 * u, 84 * u), (c - 6 * u, 76 * u), (c - 7 * u, 58 * u),
                   (12 * u, 68 * u), (12 * u, 60 * u), (c - 7 * u, 42 * u), (c - 7 * u, 22 * u)], fill=fg)
    return im.resize((size, size), Image.LANCZOS)
def num(size, k):
    S = size * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse([0, 0, S - 1, S - 1], fill=Y)
    f = HB(int(S * .55)); t = str(k); b = d.textbbox((0, 0), t, font=f); d.text(((S - (b[2] - b[0])) / 2 - b[0], (S - (b[3] - b[1])) / 2 - b[1]), t, font=f, fill=INK)
    return im.resize((size, size), Image.LANCZOS)

def stamp(name, big, small, t0, t1, big_size=118):
    img = canvas(); d = ImageDraw.Draw(img)
    tracked(d, (180, 150), big, HB(big_size), WH, -0.01); d.text((186, 150 + big_size + 22), small, font=BD(92), fill=Y)
    layer(name, shadowed(img), t0, t1, .35, .35, 30)
def giant(name, setup, words, t_setup, t_word, t1, X0=230, MAXW=1500, setup_size=138, y_setup=640):
    """set-up line in Bodoni, then the giant yellow word (stacked if two), ink texture + glow; left half"""
    img = canvas(); d = ImageDraw.Draw(img); d.text((X0 + 6, y_setup), setup, font=BD(setup_size), fill=WH)
    sh = img.split()[3].filter(ImageFilter.GaussianBlur(12)).point(lambda v: v * .5); s = canvas(); s.putalpha(sh); s.alpha_composite(img)
    layer(name + "_setup", s, t_setup, t1, .22, .25, 40)
    sz = 420; dd = ImageDraw.Draw(canvas())
    while True:
        f = archivo(sz); wmax = max(dd.textbbox((0, 0), w, font=f)[2] - dd.textbbox((0, 0), w, font=f)[0] for w in words)
        if wmax <= MAXW or sz < 80: break
        sz -= 6
    hgt = dd.textbbox((0, 0), "H", font=f)[3] - dd.textbbox((0, 0), "H", font=f)[1]
    word = canvas(); dw = ImageDraw.Draw(word); y = y_setup + setup_size + 50
    for w in words:
        b = dw.textbbox((0, 0), w, font=f); dw.text((X0 - b[0], y - b[1]), w, font=f, fill=Y); y += hgt + 54
    wa = np.array(word).astype(np.float32); rng = np.random.default_rng(len(name))
    ink = np.clip(1 - (rng.random(wa.shape[:2]) < .03) * rng.random(wa.shape[:2]) * .85, 0, 1)
    ink = np.array(Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))) / 255.
    wa[..., 3] *= ink; word = Image.fromarray(wa.astype(np.uint8))
    glow = word.split()[3].filter(ImageFilter.GaussianBlur(36)).point(lambda v: v * .4); gl = Image.new("RGBA", (W, H), (255, 214, 0, 0)); gl.putalpha(glow)
    out = canvas(); out.alpha_composite(gl); out.alpha_composite(word)
    layer(name + "_word", out, t_word, t1, .2, .25, 60)
def dim(name, t0, t1):
    g = np.zeros((H, W, 4), np.uint8); xs = np.arange(W) / W; al = np.clip((0.62 - xs) / 0.62, 0, 1) ** 1.4 * 175
    g[..., 3] = al[None, :].astype(np.uint8); Image.fromarray(g).save(f"full/gfx/{name}.png")
    OUT.append(dict(png=f"full/gfx/{name}.png", x=0, y=0, t0=round(t0, 3), t1=round(t1, 3), fin=.4, fout=.35, rise=0))

B = F.beats(); at = F.at; S = F.SEGS
# PROJECT: everything below is the Shanghai v1 still-layer graphics (text, icons, timings). v1 only: full_assemble.py now composes mg2_build.py beats
# ---------------------------------------------------------------- the sample beats (approved), same timings logic
stamp("loc_bund", "THE BUND", "last morning in Shanghai", 0.35, 3.3)
img = canvas(); d = ImageDraw.Draw(img); d.text((180, 1380), "DAN MEJIA", font=HB(96), fill=WH); d.text((186, 1498), "Shanghai, China", font=BD(76), fill=Y)
img = shadowed(img); ImageDraw.Draw(img).rectangle([150, 1388, 162, 1590], fill=Y); layer("name", img, S[1]["t0"] + .25, S[1]["t0"] + 3.7, .35, .35, 30)
c0, c1 = F.tl("05", 22.90), F.tl("05", 25.55)
dim("dim_checkout", c0 - .25, c1); giant("checkout", "everything has a", ["CHECKOUT", "DATE"], c0, c0, c1)
w0, _ = F.tag("walk"); stamp("loc_walk", "WALKING TO PUDONG", "through the Bund", w0 + .3, w0 + 3.4, 104)

# ---------------------------------------------------------------- 30 days / 15 days / 1 week
t0, t1, _ = B["days"]; dim("dim_days", t0 - .2, t1)
for k, (txt, ph) in enumerate([("30 DAYS", "30 days here"), ("15 DAYS", "15 days here"), ("1 WEEK", "one week here")]):
    img = canvas(); d = ImageDraw.Draw(img); tracked(d, (230, 640 + k * 230), txt, HB(190), WH if k < 2 else Y, -0.01)
    layer(f"days{k}", shadowed(img, False), at("05", ph, 35) - .05, t1, .22, .3, 34)
img = canvas(); d = ImageDraw.Draw(img); d.text((236, 500), "limited time", font=BD(110), fill=Y); layer("days_h", shadowed(img, False), t0 - .1, t1, .25, .3, 24)

# ---------------------------------------------------------------- route card
t0, t1, _ = B["route"]; X0, Y0 = 200, 470; PW, PH = 1480, 1080
layer("route_panel", panel((X0, Y0, X0 + PW, Y0 + PH)), t0, t1, .35, .3, 30, pad=80)
img = canvas(); d = ImageDraw.Draw(img); tracked(d, (X0 + 90, Y0 + 80), "THE ROUTE", HB(54), DIM, .12); layer("route_h", img, t0 + .1, t1, .3, .3, 20)
stops = [("THE BUND", "where I start", "so right now I'm walking", 19), ("SIGHTSEEING TUNNEL", "under the Huangpu River", "to a tunnel", 20), ("PUDONG", "the skyline side", "to the other side", 21)]
for k, (a_, b_, ph, hint) in enumerate(stops):
    yy = Y0 + 230 + k * 280; t = max(at("06", ph, hint), t0 + .25 + .35 * k)
    img = canvas(); img.alpha_composite(tile(150, "pin"), (X0 + 90, yy)); d = ImageDraw.Draw(img)
    d.text((X0 + 290, yy + 4), a_, font=HB(76), fill=WH); d.text((X0 + 292, yy + 92), b_, font=BD(58), fill=Y)
    layer(f"route{k}", img, t, t1, .28, .3, 22)
    if k:
        img = canvas(); d = ImageDraw.Draw(img); x = X0 + 165
        for yy2 in range(int(yy - 280 + 165), int(yy - 15), 26): d.rounded_rectangle([x - 4, yy2, x + 4, yy2 + 12], radius=4, fill=(255, 227, 0, 200))
        layer(f"route_l{k}", img, t - .15, t1, .3, .3, 0)

# ---------------------------------------------------------------- Amap card
t0, t1, _ = B["amap"]; X0, Y0 = 200, 560; PW, PH = 1480, 860
layer("amap_panel", panel((X0, Y0, X0 + PW, Y0 + PH)), t0, t1, .35, .3, 30, pad=80)
img = canvas(); d = ImageDraw.Draw(img); tracked(d, (X0 + 90, Y0 + 80), "MAPS IN CHINA", HB(54), DIM, .12); layer("amap_h", img, t0 + .1, t1, .3, .3, 20)
rows = [("cross", "GOOGLE MAPS", "doesn't work here", t0 + .25, (70, 70, 74, 255), WH), ("check", "AMAP", "works great", at("07", "Amaps really work good", 15), Y, INK),
        ("check", "ORDER UBER", "right inside Amap", at("07", "order Uber from A-Maps", 26) - .1, Y, INK)]
for k, (g, a_, b_, t, bg, fg) in enumerate(rows):
    yy = Y0 + 220 + k * 200; img = canvas(); img.alpha_composite(tile(140, g, bg=bg, fg=fg), (X0 + 90, yy)); d = ImageDraw.Draw(img)
    d.text((X0 + 280, yy + 2), a_, font=HB(72), fill=WH if k else (250, 246, 235, 170)); d.text((X0 + 282, yy + 86), b_, font=BD(54), fill=Y if k else DIM)
    layer(f"amap{k}", img, t, t1, .28, .3, 22)

# ---------------------------------------------------------------- WITCHCRAFT / GET TO / BEST FRIEND
t0, t1, _ = B["witchcraft"]; tw = at("07", "witchcraft", 155); dim("dim_witch", tw - .3, t1); giant("witch", "this is", ["WITCHCRAFT"], tw - .2, tw, t1)
t0, t1, _ = B["getto"]; tg = at("07", "get to do things", 203); dim("dim_getto", t0, t1)
giant("getto", "you don't have to.", ["GET TO"], t0 + .05, tg, t1)
t0, t1, _ = B["bestfriend"]; tb = at("12", "best friend", 81); dim("dim_bf", tb - .3, t1); giant("bestf", "your own", ["BEST", "FRIEND"], tb - .2, tb, t1)

# ---------------------------------------------------------------- Shanghai -> Dallas flight card (the plane flies the arc)
t0, t1, _ = B["dallas"]; X0, Y0 = 200, 600; PW, PH = 1480, 800
layer("fly_panel", panel((X0, Y0, X0 + PW, Y0 + PH)), t0, t1, .35, .3, 30, pad=80)
ax0, ax1, ay = X0 + 200, X0 + PW - 200, Y0 + 520; hump = 300
img = canvas(); d = ImageDraw.Draw(img)
for k in range(0, 61):
    u = k / 60; x = ax0 + (ax1 - ax0) * u; y = ay - hump * 4 * u * (1 - u)
    if k % 2 == 0: d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 227, 0, 210))
for x, lab in ((ax0, "SHANGHAI"), (ax1, "DALLAS")):
    d.ellipse([x - 22, ay - 22, x + 22, ay + 22], fill=Y); b = d.textbbox((0, 0), lab, font=HB(64)); d.text((x - (b[2] - b[0]) / 2, ay + 50), lab, font=HB(64), fill=WH)
tf = at("07", "Dallas", 125); layer("fly_arc", img, tf - .5, t1, .3, .3, 0)
img = canvas(); d = ImageDraw.Draw(img); b = d.textbbox((0, 0), "12 h", font=HB(170)); d.text(((ax0 + ax1) / 2 - (b[2] - b[0]) / 2, Y0 + 110), "12 h", font=HB(170), fill=WH)
layer("fly_12h", img, at("07", "and it's 12 hours", 126) + .2, t1, .25, .3, 30)
pl = tile(120, "plane", bg=(0, 0, 0, 0), fg=Y).rotate(-90 + 0, resample=Image.BICUBIC, expand=True); pl.save("full/gfx/fly_plane.png")
FT = 1.8; tp = tf - .2
OUT.append(dict(png="full/gfx/fly_plane.png", x=0, y=0, t0=round(tp, 3), t1=round(t1, 3), fin=.2, fout=.3, rise=0,
                arc=dict(x0=ax0 - 60, dx=ax1 - ax0, y0=ay - 60, hump=hump, tp=round(tp, 3), ft=FT)))

# ---------------------------------------------------------------- Alipay 3 steps + the 3 % note
t0, t1, _ = B["alipay"]; X0, Y0 = 200, 470; PW, PH = 1480, 1060
layer("pay_panel", panel((X0, Y0, X0 + PW, Y0 + PH)), t0, t1, .35, .3, 30, pad=80)
img = canvas(); d = ImageDraw.Draw(img); tracked(d, (X0 + 90, Y0 + 80), "PAYING IN CHINA", HB(54), DIM, .12); layer("pay_h", img, t0 + .1, t1, .3, .3, 20)
steps = [("card", "ADD YOUR CARD", "to Alipay, US or foreign", "credit card into Alipay", 64), ("shield", "VERIFY", "with the code they send you", "two-step verification", 70),
         ("id", "UPLOAD YOUR ID", "a photo is enough", "put your ID", 75)]
for k, (g, a_, b_, ph, hint) in enumerate(steps):
    yy = Y0 + 230 + k * 270; t = max(at("08", ph, hint) - .1, t0 + .3)
    img = canvas(); img.alpha_composite(tile(150, g), (X0 + 90, yy)); d = ImageDraw.Draw(img)
    d.text((X0 + 290, yy + 4), a_, font=HB(76), fill=WH); d.text((X0 + 292, yy + 92), b_, font=BD(58), fill=Y)
    layer(f"pay{k}", img, t, t1, .28, .3, 22)
t0, t1, _ = B["fee3"]; X0, Y0 = 200, 760; PW, PH = 1180, 520
layer("fee_panel", panel((X0, Y0, X0 + PW, Y0 + PH)), t0, t1, .35, .3, 30, pad=80)
img = canvas(); d = ImageDraw.Draw(img); d.text((X0 + 90, Y0 + 70), "~3%", font=archivo(230), fill=Y); d.text((X0 + 96, Y0 + 345), "fee on foreign cards", font=BD(66), fill=WH)
layer("fee", img, t0 + .15, t1, .25, .3, 30)

# ---------------------------------------------------------------- tip of the day
t0, t1, _ = B["tip"]; X0, Y0 = 200, 470; PW, PH = 1480, 1060
layer("tip_panel", panel((X0, Y0, X0 + PW, Y0 + PH)), t0, t1, .35, .3, 30, pad=80)
img = canvas(); img.alpha_composite(tile(130, "bulb"), (X0 + 90, Y0 + 80)); d = ImageDraw.Draw(img); tracked(d, (X0 + 260, Y0 + 112), "TIP OF THE DAY", HB(64), Y, .1)
layer("tip_h", img, t0 + .1, t1, .3, .3, 20)
img = canvas(); d = ImageDraw.Draw(img); d.text((X0 + 90, Y0 + 300), "UNDER 200 YUAN", font=HB(92), fill=WH); d.text((X0 + 92, Y0 + 410), "no fee", font=BD(66), fill=Y)
layer("tip1", img, at("08", "anything below 200 yuan", 129) - .1, t1, .28, .3, 22)
img = canvas(); d = ImageDraw.Draw(img); d.text((X0 + 90, Y0 + 540), "OVER 200 YUAN", font=HB(92), fill=WH); d.text((X0 + 92, Y0 + 650), "about $30 and up: they charge a fee", font=BD(66), fill=Y)
layer("tip2", img, at("08", "anything above 200 yuan", 131) - .1, t1, .28, .3, 22)
img = canvas(); img.alpha_composite(tile(130, "split"), (X0 + 90, Y0 + 800)); d = ImageDraw.Draw(img); d.text((X0 + 260, Y0 + 822), "SPLIT THE PAYMENT", font=HB(84), fill=Y)
layer("tip3", img, at("08", "split the payments", 135) - .1, t1, .28, .3, 22)

# ---------------------------------------------------------------- tunnel, price, tower, night, honest stamps
t0, t1, _ = B["tunnel"]; stamp("loc_tunnel", "BUND SIGHTSEEING TUNNEL", "under the Huangpu River", t0, t1, 104)
t0, t1, _ = B["price"]; X0, Y0 = 200, 700; PW, PH = 1260, 640
layer("price_panel", panel((X0, Y0, X0 + PW, Y0 + PH)), t0, t1, .35, .3, 30, pad=80)
img = canvas(); d = ImageDraw.Draw(img); d.text((X0 + 90, Y0 + 80), "¥51", font=archivo(250), fill=Y); layer("price1", img, t0 + .1, t1, .25, .3, 30)
img = canvas(); d = ImageDraw.Draw(img); d.text((X0 + 96, Y0 + 400), "about $7, one way", font=BD(80), fill=WH); layer("price2", img, at("10", "Seven dollars", 8) - .1, t1, .28, .3, 22)
t0, t1, _ = B["tower"]; stamp("loc_pudong", "PUDONG", "the other side of the river", t0, t1)
t0, t1, _ = B["night"]; stamp("loc_night", "YUYUAN GARDEN", "last night in Shanghai", t0, t1)
t0, t1, _ = B["honest"]; stamp("loc_honest", "THE HONEST TAKE", "the negatives", t0, t1)

# ---------------------------------------------------------------- 24 hours list
t0, t1, _ = B["list24"]; X0, Y0 = 200, 420; PW, PH = 1480, 1160
layer("l24_panel", panel((X0, Y0, X0 + PW, Y0 + PH)), t0, t1, .35, .3, 30, pad=80)
img = canvas(); d = ImageDraw.Draw(img); tracked(d, (X0 + 90, Y0 + 80), "24 HOURS IN SHANGHAI", HB(60), Y, .1); layer("l24_h", img, t0 + .1, t1, .3, .3, 20)
items = [("THE BUND", "in the morning", t0 + .35), ("SIGHTSEEING TUNNEL", "under the river", t0 + .75), ("ORIENTAL PEARL TOWER", "and the skyline", at("13", "going to the skyline", 40) - .1),
         ("YUYUAN GARDEN", "at night", at("13", "going to the garden", 45) - .1)]
for k, (a_, b_, t) in enumerate(items):
    yy = Y0 + 230 + k * 220; img = canvas(); img.alpha_composite(num(120, k + 1), (X0 + 90, yy)); d = ImageDraw.Draw(img)
    d.text((X0 + 260, yy - 4), a_, font=HB(72), fill=WH); d.text((X0 + 262, yy + 80), b_, font=BD(54), fill=Y)
    layer(f"l24_{k}", img, t, t1, .28, .3, 22)

# ---------------------------------------------------------------- comment CTA (above the head) and the closing line
t0, t1, _ = B["cta"]; X0, Y0 = 1920 - 760, 80; PW, PH = 1520, 330
layer("cta_panel", panel((X0, Y0, X0 + PW, Y0 + PH), radius=60), t0, t1, .35, .3, -20, pad=80)
img = canvas(); img.alpha_composite(tile(170, "chat"), (X0 + 80, Y0 + 80)); d = ImageDraw.Draw(img)
d.text((X0 + 300, Y0 + 78), "QUESTIONS ABOUT CHINA?", font=HB(80), fill=WH); d.text((X0 + 302, Y0 + 182), "ask me in the comments", font=BD(70), fill=Y)
layer("cta", img, t0 + .15, t1, .28, .3, -16)
f0, f1 = F.tag("final"); img = canvas(); d = ImageDraw.Draw(img); f = BD(170); b = d.textbbox((0, 0), "just be here.", font=f)
d.text((1920 - (b[2] - b[0]) / 2 - b[0], 900), "just be here.", font=f, fill=Y)
f2 = HB(66); txt = "EVERYTHING HAS A CHECKOUT DATE"; wtot = sum(d.textlength(ch, font=f2) + .14 * 66 for ch in txt); tracked(d, (1920 - wtot / 2, 1140), txt, f2, WH, .14)
layer("final", shadowed(img, False), f0 + .25, f1 + .5, .5, .8, 20)

json.dump(OUT, open("full/gfx.json", "w"), indent=1); print("layers", len(OUT))
