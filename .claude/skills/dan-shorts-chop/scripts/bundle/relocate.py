"""Make Mac-built Dan edit scripts runnable inside a render bundle (deploy/CONTRACTS.md: assets under /assets mirroring library/).

Two steps, so the bundle can be written on the VPS and run on any worker:
  python3 relocate.py tokens <dir> --self <edit-name>     (VPS, when the bundle is written)
      rewrites Mac paths in every text file under <dir> to fixed container paths or @@TOKENS@@
  python3 relocate.py resolve <dir> WORK=... ENGINE=... BIN=... HOME=...   (worker, first line of render.sh)
      replaces the tokens with this worker's real paths
  python3 relocate.py check <dir>                          lists any Mac path left (exit 1 if one is found)

Mapping (longest first). <self> is the edit folder being bundled; it becomes the bundle's work/ folder.
  /Users/aktorking/Downloads/danmejia-engine/edits/<self>[/work]  -> @@WORK@@
  /Users/aktorking/Downloads/danmejia-engine/library               -> /assets                 (contract)
  /Users/aktorking/Downloads/danmejia-engine/edits/<other>         -> /assets/edits/<other>   (textures/models other edits own, e.g. lumpi-river/mg/tex)
  "../<other edit>/"  (relative, from an edit folder)              -> "/assets/edits/<other>/"
  /Users/aktorking/Downloads/danmejia-engine                       -> @@ENGINE@@              (code checkout on the worker: tools/, vendor/)
  /Users/aktorking/Documents/DAN FREE MIND HUB                      -> /assets/hub             (DAN SOUNDTRAX, DAN ESSENTIALS, SFX packs, DAN BROLL)
  /Users/aktorking/.npm/_npx/<hash>/node_modules/.bin/hyperframes  -> hyperframes
  /Users/aktorking/.ai-video-editor/venv/bin/python[3], ~/.ai-video-editor/venv/bin/python[3] -> python3
  /Users/aktorking/.local/bin/                                      -> @@BIN@@/
  /Users/aktorking                                                  -> @@HOME@@
~/.local/bin/ffmpeg and Path.home()/".local/bin" forms need no rewrite: render.sh links $HOME/.local/bin/ff* to the bundle's bin/."""
import os, re, sys

ENG = "/Users/aktorking/Downloads/danmejia-engine"; HUB = "/Users/aktorking/Documents/DAN FREE MIND HUB"; HOMEP = "/Users/aktorking"
TEXT = (".py", ".sh", ".cjs", ".js", ".mjs", ".json", ".html", ".ass", ".md", ".txt", ".tmpl")


def files(d):
    for r, _, fs in os.walk(d):
        for f in fs:
            p = os.path.join(r, f)
            if p.endswith(TEXT) and os.path.getsize(p) < 20_000_000: yield p


def tokens(s, self_):
    edits = set(os.listdir(ENG + "/edits")) if os.path.isdir(ENG + "/edits") else set()
    s = re.sub(re.escape(f"{ENG}/edits/{self_}") + r"(/work)?", "@@WORK@@", s)
    s = s.replace(ENG + "/library", "/assets")
    s = s.replace(ENG + "/edits/", "/assets/edits/")
    s = re.sub(r"""(["'])\.\./([A-Za-z0-9_.-]+)/""", lambda m: f"{m.group(1)}/assets/edits/{m.group(2)}/" if m.group(2) in edits and m.group(2) != self_ else m.group(0), s)
    s = s.replace(ENG, "@@ENGINE@@").replace(HUB, "/assets/hub")
    s = re.sub(re.escape(HOMEP) + r"/\.npm/_npx/[0-9a-f]+/node_modules/\.bin/hyperframes", "hyperframes", s)
    s = re.sub(r"(" + re.escape(HOMEP) + r"|~|\$HOME)/\.ai-video-editor/venv/bin/python3?", "python3", s)
    s = s.replace(HOMEP + "/.local/bin/", "@@BIN@@/").replace(HOMEP, "@@HOME@@")
    return s


def main():
    mode, d = sys.argv[1], sys.argv[2]
    if mode == "tokens":
        self_ = sys.argv[sys.argv.index("--self") + 1]; n = 0
        for p in files(d):
            s = open(p, encoding="utf-8", errors="surrogateescape").read(); t = tokens(s, self_)
            if t != s: open(p, "w", encoding="utf-8", errors="surrogateescape").write(t); n += 1
        print("relocated", n, "files")
    elif mode == "resolve":
        kv = dict(a.split("=", 1) for a in sys.argv[3:]); n = 0
        for p in files(d):
            s = open(p, encoding="utf-8", errors="surrogateescape").read(); t = s
            for k, v in kv.items(): t = t.replace(f"@@{k}@@", v)
            if t != s: open(p, "w", encoding="utf-8", errors="surrogateescape").write(t); n += 1
        print("resolved", n, "files")
    elif mode == "check":
        bad = [(p, i + 1, l.strip()[:140]) for p in files(d) for i, l in enumerate(open(p, encoding="utf-8", errors="replace")) if "/Users/" in l]
        for b in bad: print(*b, sep=": ")
        print(len(bad), "Mac paths left"); sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
