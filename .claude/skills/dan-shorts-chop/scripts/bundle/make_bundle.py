"""make_bundle.py: write ONE render bundle for one piece, exactly as deploy/CONTRACTS.md defines it (VPS side; renders nothing).

  python3 make_bundle.py --work <prepared piece work folder> --self <edit-name> --recipe <skill> --format 9x16|16x9 \
      --source-id <uuid> --piece-id <uuid> [--job-id <uuid>] \
      --input sources/<source_id>/original.mp4=in/original.mp4 [--input <r2_key>=<bundle path> ...] \
      --entry "<shell lines run inside work/>" --final <path of the finished video, relative to work/> \
      [--thumb-at <s>] [--qa "<qa_generic.py flags>"] [--extra-qa <json relative to work/> ...] [--timeout 3600] \
      [--out bundles]

Writes <out>/<job_id>/ (job.json, render.sh, lib/, work/) and <out>/<job_id>.tar.gz (the R2 object bundles/<job_id>.tar.gz).
- work/ is a copy of --work with every Mac path relocated (lib/relocate.py tokens): library/ -> /assets, the HUB -> /assets/hub,
  other edits' textures -> /assets/edits/<name>, engine code -> @@ENGINE@@, the edit itself -> @@WORK@@. Inputs the worker downloads
  land at <bundle>/in/...; scripts reference them as @@BUNDLE@@/in/<file>.
- render.sh installs lib/ffmpeg_shim.sh as ffmpeg (bundle bin/ and $HOME/.local/bin/), so every encode follows $DAN_VENC, resolves the
  tokens, runs --entry in work/, then writes out/video.mp4, out/thumb.jpg (1080x1920 or 1280x720) and out/qa.json (qa_generic.py
  plus the recipe's own QA files). It exits 0 when the outputs exist; QA failure is reported in qa.json ("pass": false), not by the exit code.
- Prints any Mac path still left in work/ (fix the script before uploading: a worker cannot read /Users)."""
import argparse, json, os, shutil, subprocess, sys, tarfile, uuid

HERE = os.path.dirname(os.path.abspath(__file__))

RENDER = r"""#!/usr/bin/env bash
# Dan Autopilot render bundle - recipe {recipe}, piece {piece_id}, job {job_id}. Written by make_bundle.py; runs on the GPU worker.
# Every encode goes through bin/ffmpeg (lib/ffmpeg_shim.sh), which follows $DAN_VENC (libx264 default, h264_nvenc on the 5090).
set -euo pipefail
B="$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)"; cd "$B"
export DAN_VENC="${{DAN_VENC:-libx264}}" DAN_ENGINE="${{DAN_ENGINE:-/opt/dan-engine}}" DAN_WORK="$B/work" DAN_BUNDLE="$B"
REAL="$(command -v ffmpeg || true)"; [[ "$REAL" == "$B/bin/ffmpeg" ]] && REAL=""
export DAN_FFMPEG_REAL="${{DAN_FFMPEG_REAL:-$REAL}}"
mkdir -p "$B/bin" "$B/out" "$HOME/.local/bin"
cp "$B/lib/ffmpeg_shim.sh" "$B/bin/ffmpeg"; chmod +x "$B/bin/ffmpeg"
ln -sf "$(command -v ffprobe)" "$B/bin/ffprobe"
ln -sf "$B/bin/ffmpeg" "$HOME/.local/bin/ffmpeg"; ln -sf "$B/bin/ffprobe" "$HOME/.local/bin/ffprobe"
export PATH="$B/bin:$PATH"
python3 "$B/lib/relocate.py" resolve "$B/work" WORK="$B/work" ENGINE="$DAN_ENGINE" BIN="$B/bin" HOME="$HOME" BUNDLE="$B"
echo "[bundle] {recipe} {piece_id} DAN_VENC=$DAN_VENC start $(date -u +%FT%TZ)"

# ---------------------------------------------------------------- the edit (from the skill's recipe)
cd "$B/work"
{entry}

# ---------------------------------------------------------------- outputs (deploy/CONTRACTS.md)
cd "$B"
test -s "work/{final}" || {{ echo "[bundle] final video missing: work/{final}" >&2; exit 2; }}
cp "work/{final}" out/video.mp4
ffmpeg -v error -y -ss {thumb_at} -i out/video.mp4 -frames:v 1 -vf "{thumb_vf}" -q:v 2 out/thumb.jpg
python3 lib/qa_generic.py out/video.mp4 --format {fmt} {qa} --extra {extra} > out/qa.json || true
python3 -c "import json;q=json.load(open('out/qa.json'));print('[bundle] qa pass', q['pass'], q['fail'])"
echo "[bundle] done $(date -u +%FT%TZ)"
"""


def main():
    ap = argparse.ArgumentParser()
    for k in ("--work", "--self", "--recipe", "--format", "--source-id", "--piece-id", "--entry", "--final"): ap.add_argument(k, required=True)
    ap.add_argument("--job-id", default=None); ap.add_argument("--input", action="append", default=[]); ap.add_argument("--thumb-at", default="1.0")
    ap.add_argument("--qa", default=""); ap.add_argument("--extra-qa", action="append", default=[]); ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--out", default="bundles")
    a = ap.parse_args()
    job = a.job_id or str(uuid.uuid4()); B = os.path.join(a.out, job)
    if os.path.exists(B): shutil.rmtree(B)
    os.makedirs(os.path.join(B, "lib")); os.makedirs(os.path.join(B, "in"))
    shutil.copytree(a.work, os.path.join(B, "work"), symlinks=False, ignore=shutil.ignore_patterns("__pycache__", "*.part.mp4", "bak_*", "*.log"))
    for f in ("relocate.py", "ffmpeg_shim.sh", "qa_generic.py"): shutil.copy(os.path.join(HERE, f), os.path.join(B, "lib", f))
    subprocess.run([sys.executable, os.path.join(B, "lib/relocate.py"), "tokens", os.path.join(B, "work"), "--self", a.self], check=True)
    thumb_vf = "scale=1080:1920:flags=lanczos" if a.format == "9x16" else "scale=1280:720:flags=lanczos"
    extra = " ".join(f'"work/{x}"' for x in a.extra_qa)
    open(os.path.join(B, "render.sh"), "w").write(RENDER.format(recipe=a.recipe, piece_id=a.piece_id, job_id=job, entry=a.entry, final=a.final,
                                                                thumb_at=a.thumb_at, thumb_vf=thumb_vf, fmt=a.format, qa=a.qa, extra=extra))
    os.chmod(os.path.join(B, "render.sh"), 0o755)
    inputs = []
    for x in a.input:
        k, p = x.split("=", 1); inputs.append({"r2_key": k, "path": p})
    J = {"job_id": job, "kind": "render", "piece_id": a.piece_id, "source_id": a.source_id, "inputs": inputs, "entry": "render.sh",
         "outputs": [{"path": "out/video.mp4", "r2_key": f"pieces/{a.piece_id}/video.mp4"},
                     {"path": "out/thumb.jpg", "r2_key": f"pieces/{a.piece_id}/thumb.jpg"},
                     {"path": "out/qa.json", "r2_key": f"pieces/{a.piece_id}/qa.json"}],
         "env": {"DAN_VENC": "h264_nvenc"}, "timeout_s": a.timeout}
    json.dump(J, open(os.path.join(B, "job.json"), "w"), indent=1)
    left = subprocess.run([sys.executable, os.path.join(B, "lib/relocate.py"), "check", os.path.join(B, "work")], capture_output=True, text=True).stdout
    with tarfile.open(B + ".tar.gz", "w:gz") as t: t.add(B, arcname=".")
    mb = os.path.getsize(B + ".tar.gz") / 1e6
    print(json.dumps({"job_id": job, "bundle": B, "tar": B + ".tar.gz", "mb": round(mb, 1)}))
    print(left.strip())


if __name__ == "__main__":
    main()
