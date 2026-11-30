"""Proves the DAN_VENC switch keeps the Mac's libx264 commands byte-identical.

    python3 deploy/runpod/tests/test_venc.py          (from the repo root; no ffmpeg needed)

1. Source: every edited tool, with its one venc import line removed and every `*x264(...)` unwrapped,
   parses to exactly the same AST as the untouched copy in tests/venc_baseline/.
2. Args: with DAN_VENC unset (and =libx264) every x264(...) call returns its args unchanged.
3. Shell: recut_short.sh's ffmpeg argv, old vs new, printed by a stub ffmpeg, are identical.
4. NVENC: every call maps to h264_nvenc with no -crf left; Shorts finals carry level 4.2 + 14M.
"""
import ast
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = Path(__file__).resolve().parent / "venc_baseline"
sys.path.insert(0, str(ROOT / "tools"))
import venc  # noqa: E402

FAILS = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        FAILS.append(msg)


def is_x264(n):
    return isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "x264"


class Unwrap(ast.NodeTransformer):
    def _splice(self, items):
        out = []
        for e in items:
            if isinstance(e, ast.Starred) and is_x264(e.value):
                out += e.value.args
            else:
                out.append(e)
        return out

    def visit_List(self, n):
        self.generic_visit(n); n.elts = self._splice(n.elts); return n

    def visit_Tuple(self, n):
        self.generic_visit(n); n.elts = self._splice(n.elts); return n

    def visit_Call(self, n):
        self.generic_visit(n); n.args = self._splice(n.args); return n


def x264_calls(tree):
    return [n for n in ast.walk(tree) if is_x264(n)]


def main():
    os.environ.pop("DAN_VENC", None)
    pairs = sorted(p.relative_to(BASE) for p in BASE.rglob("*.py"))
    total_calls = 0
    for rel in pairs:
        old_src = (BASE / rel).read_text()
        new_src = (ROOT / "tools" / rel).read_text()
        imp = [i + 1 for i, l in enumerate(new_src.split("\n")) if "from venc import x264" in l]
        check(len(imp) == 1, f"{rel}: exactly one venc import line")
        new = ast.parse(new_src)
        new.body = [s for s in new.body if s.lineno not in imp]
        calls = x264_calls(new)
        total_calls += len(calls)
        new = Unwrap().visit(new)
        check(ast.dump(new) == ast.dump(ast.parse(old_src)), f"{rel}: AST == baseline with x264() unwrapped ({len(calls)} encodes)")
        for c in x264_calls(ast.parse(new_src)):
            args = [ast.literal_eval(a) for a in c.args]
            sf = any(k.arg == "short_final" and ast.literal_eval(k.value) for k in c.keywords)
            for env in (None, "libx264"):
                if env: os.environ["DAN_VENC"] = env
                else: os.environ.pop("DAN_VENC", None)
                if venc.x264(*args, short_final=sf) != args:
                    check(False, f"{rel}:{c.lineno} DAN_VENC={env} args changed")
            os.environ["DAN_VENC"] = "h264_nvenc"
            m = venc.x264(*args, short_final=sf)
            good = "h264_nvenc" in m and "libx264" not in m and "-crf" not in m and "-cq" in m and ("yuv420p" in m or "-pix_fmt" not in args)
            if sf:
                good = good and m[m.index("-level:v") + 1] == "4.2" and m[m.index("-maxrate") + 1] == "14M"
            if not good:
                check(False, f"{rel}:{c.lineno} nvenc mapping {m}")
            os.environ.pop("DAN_VENC", None)
    check(total_calls >= 30, f"{total_calls} python encodes go through x264() with identical args under libx264")

    # shell: run old and new ffmpeg lines with a stub ffmpeg that prints its argv
    old_sh = [l for l in (BASE / "recut_short.sh").read_text().split("\n") if l.startswith("ffmpeg ") and "libx264" in l]
    new_lines = (ROOT / "tools/recut_short.sh").read_text().split("\n")
    k = next(i for i, l in enumerate(new_lines) if l.startswith("VENC=("))
    new_sh = new_lines[k:k + 3]
    stub = 'set -euo pipefail; ffmpeg(){ printf "%s\\n" "$@"; }; mv(){ :; }; E=/x/edit\n'

    def run(lines, env):
        e = {k: v for k, v in os.environ.items() if k != "DAN_VENC"}
        if env: e["DAN_VENC"] = env
        return subprocess.run(["bash", "-c", stub + "\n".join(lines)], cwd=ROOT, env=e, capture_output=True, text=True, check=True).stdout
    ref = run(old_sh, None)
    check(run(new_sh, None) == ref, "recut_short.sh: argv identical with DAN_VENC unset")
    check(run(new_sh, "libx264") == ref, "recut_short.sh: argv identical with DAN_VENC=libx264")
    nv = run(new_sh, "h264_nvenc").split("\n")
    check("h264_nvenc" in nv and "-crf" not in nv, "recut_short.sh: DAN_VENC=h264_nvenc maps to NVENC")

    # named qualities + CLI
    os.environ.pop("DAN_VENC", None)
    f = venc.venc_args("final", 30)
    check(f[:2] == ["-c:v", "libx264"] and "4.2" in f and "14M" in f and f[-2:] == ["-r", "30"], f"venc_args('final', 30) = {' '.join(f)}")
    os.environ["DAN_VENC"] = "h264_nvenc"
    fn = venc.venc_args("final")
    check(fn[1] == "h264_nvenc" and "p5" in fn and "4.2" in fn and "14M" in fn and "yuv420p" in fn, f"nvenc final = {' '.join(fn)}")
    m = venc.venc_args("master")
    check("-level" not in m and "-maxrate" not in m, "nvenc master (4K long-form) has no level cap")
    os.environ.pop("DAN_VENC", None)
    cli = subprocess.run([sys.executable, str(ROOT / "tools/venc.py"), "args", "final"], capture_output=True, text=True).stdout.split()
    check(cli == venc.venc_args("final"), "CLI `venc.py args final` == venc_args('final')")
    bad = subprocess.run([sys.executable, str(ROOT / "tools/venc.py"), "which"], env={**os.environ, "DAN_VENC": "x265"}, capture_output=True, text=True)
    check(bad.returncode != 0, "unknown DAN_VENC is rejected")

    print(f"\n{'PASS' if not FAILS else 'FAIL'}: {len(FAILS)} failures")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
