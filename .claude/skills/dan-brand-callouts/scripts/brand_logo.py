"""brand_logo.py: get a brand's REAL logo once and cache it in library/brands/ (never drawn, never generated).

  brand_logo.py get "Uber" ["Alipay" ...] [--refresh]   fetch what is missing
  brand_logo.py list                            what is cached, and from where

Sources, in order (stop at the first that works):
  1. a local file named in brands.json (`local`, e.g. Dan's own DepthMe logo)
  2. Simple Icons (CC0 copies of the brands' own glyphs + their hex), https://cdn.jsdelivr.net/npm/simple-icons@13.21.0:
     one consistent app-icon look for every chip
  3. media-use `resolve --type logo` (theSVG official marks -> GitHub org avatar -> favicon), through the HyperFrames CLI
  4. nothing: the callout shows the name only (a text chip). Never an AI-made or hand-drawn "logo".
Writes library/brands/<slug>.svg|png and library/brands/index.json {slug: {name, file, source, hex, mono, ratio}}.
`mono` = a one-colour glyph (Simple Icons): the callout puts it white on a tile of the brand colour, the way app icons look.
A wide wordmark (ratio > 1.6, e.g. theSVG's Uber) sits on a dark tile at its own colours."""
import json, os, re, shutil, subprocess, sys, tempfile, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
OUT = ROOT / "library" / "brands"
SI = "https://cdn.jsdelivr.net/npm/simple-icons@13.21.0"
HF = [str(Path.home() / ".npm/_npx/702923228c2ce1e6/node_modules/.bin/hyperframes"), "hyperframes"]


def slug(name): return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def brands():
    return {b["name"].lower(): b for b in json.load(open(HERE / "brands.json"))["brands"]}


def index():
    p = OUT / "index.json"
    return json.load(open(p)) if p.exists() else {}


def ratio_of(svg):
    m = re.search(r'viewBox="\s*[-\d.]+\s+[-\d.]+\s+([\d.]+)\s+([\d.]+)', svg)
    return round(float(m.group(1)) / float(m.group(2)), 2) if m else 1.0


def via_media_use(entity, name):
    hf = next((h for h in HF if shutil.which(h) or os.path.exists(h)), None)
    if not hf or not entity: return None
    with tempfile.TemporaryDirectory() as d:
        try:
            r = subprocess.run([hf, "media-use", "resolve", "--type", "logo", "--entity", entity, "--intent", f"{name} logo", "--project", d],
                               capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            return None
        hit = re.search(r"→\s*(\S+)", r.stdout + r.stderr)
        if not hit: return None
        f = Path(d) / hit.group(1)
        if not f.exists(): return None
        dst = OUT / f"{slug(name)}{f.suffix}"; shutil.copy(f, dst)
        return dict(file=str(dst.relative_to(ROOT)), source="media-use (theSVG / avatar / favicon)", mono=False,
                    ratio=ratio_of(dst.read_text(errors="ignore")) if dst.suffix == ".svg" else 1.0)


_SIDATA = None


def via_simple_icons(si, name):
    global _SIDATA
    if not si: return None
    try:
        svg = urllib.request.urlopen(f"{SI}/icons/{si}.svg", timeout=30).read().decode()
        if _SIDATA is None:
            d = json.loads(urllib.request.urlopen(f"{SI}/_data/simple-icons.json", timeout=60).read()); _SIDATA = d.get("icons", d)
    except Exception:
        return None
    hexc = next((x["hex"] for x in _SIDATA if x.get("slug") == si or slug(x["title"]).replace("-", "") == si), None)
    dst = OUT / f"{slug(name)}.svg"; dst.write_text(svg)
    return dict(file=str(dst.relative_to(ROOT)), source="Simple Icons (CC0)", mono=True, hex=f"#{hexc}" if hexc else "#111111", ratio=1.0)


def get(names):
    OUT.mkdir(parents=True, exist_ok=True); B = brands(); I = index()
    for n in names:
        b = B.get(n.lower())
        if not b: print(f"  {n}: not in brands.json (add it first)"); continue
        s = slug(b["name"])
        c = I.get(s)
        if c and c.get("file") and (ROOT / c["file"]).exists() and "--refresh" not in sys.argv:
            print(f"  {b['name']}: cached ({c['source']})"); continue
        r = None
        if b.get("local") and (ROOT / b["local"]).exists(): r = dict(file=b["local"], source="local", mono=False, ratio=1.0)
        # app-icon glyphs first (one consistent look), the official full mark second, else a text chip
        order = [lambda: via_media_use(b.get("entity"), b["name"]), lambda: via_simple_icons(b.get("si"), b["name"])]
        if b.get("prefer") != "mark": order.reverse()
        for f_ in order:
            r = r or f_()
        I[s] = dict(name=b["name"], **(r or dict(file=None, source="none: text chip")))
        print(f"  {b['name']}: {I[s]['source']}" + (f" -> {I[s]['file']}" if I[s].get("file") else ""), flush=True)
    json.dump(I, open(OUT / "index.json", "w"), indent=1)


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("get", "list"): raise SystemExit(__doc__)
    if sys.argv[1] == "get": get([a for a in sys.argv[2:] if not a.startswith("--")])
    else:
        for s, v in index().items(): print(f"{v['name']:16s} {v['source']:36s} {v.get('file')}")


if __name__ == "__main__":
    main()
