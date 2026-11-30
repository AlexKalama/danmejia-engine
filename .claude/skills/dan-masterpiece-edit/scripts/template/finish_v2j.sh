#!/bin/zsh
# Incremental re-finish after a review round (pattern of the last Shanghai round). For a first full run use finish_full.sh.
# Before editing: cp -r full/asm/chunks.json full/bak_<round>/ so unchanged body chunks are reused.
# v2j: Alipay payment = one held, stall-locked view facing away from Dan (no cuts); "So crazy, bro." restored after "Everything is clean." (12:37)
set -e
cd "$(dirname "$0")"; eval "$(python3 proj.py --sh)"
P="$PJ_PYTHON"; FF="$PJ_FFMPEG"
find full/shots -name "*.part*" -delete
$P render_full.py 0 1 > full/render_f.log 2>&1; grep -h WORKER-DONE full/render_f.log
$P - <<'PY'
import json, subprocess, proj
S = json.load(open("full/shots.json")); bad = []
for s in S:
    r = subprocess.run([proj.ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate,nb_frames", "-of", "csv=p=0", s["file_out"]], capture_output=True, text=True).stdout.strip()
    if r != f"30/1,{s['n']}": bad.append((s["file_out"], r, s["n"]))
print("shot check", len(S), "bad", bad); assert not bad
PY
echo "== cta"; $P mg2_build.py --only cta --render 2>&1 | tail -2
echo "== voice + mix"; $P full_voice.py | tail -2; $P full_audio.py | tail -3
echo "== captions (always after an EDL change)"; $P full_caps.py | tail -1
echo "== chunks"; $P full_assemble.py chunk999 | tail -1
# PROJECT: per round - bak folder of the previous chunks.json, the body time (s) after which every chunk is rebuilt, and chunks forced to rebuild ({2})
REB=$($P - <<'PY'
import json
a = json.load(open("full/bak_v2j/chunks.json")); b = json.load(open("full/asm/chunks.json"))
F = round(737.37 * 30)
reb = sorted({2} | {i for i, c in enumerate(b) if i >= len(a) or c != a[i] or c[1] > F})
assert all(b[i] == a[i] for i in range(len(b)) if i not in reb)
print(",".join(map(str, reb)))
PY
)
echo "rebuilding chunks $REB"
for i in ${(s:,:)REB}; do rm -f full/asm/body_$(printf %02d $i).mp4; done
$P full_assemble.py chunk$REB > full/asm_v2j.log 2>&1; tail -3 full/asm_v2j.log
echo "== join"; $P full_assemble.py join | tail -2
$FF -v error -y -i full/asm/FINAL_4K.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset medium -crf 19 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart full/asm/PREVIEW_1080p.mp4
$FF -hide_banner -nostats -i full/asm/PREVIEW_1080p.mp4 -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2> full/qa/scan.txt || true
$FF -hide_banner -nostats -i full/asm/FINAL_4K.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > full/qa/loud.txt || true
echo FINISH-V2J-DONE
