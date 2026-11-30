#!/bin/zsh
# Temple of Truth round 2: after the shot render + hook4 -> captions, mix, assembly, preview, QA, delivery
set -e; setopt pipefail
cd "$(dirname "$0")"; eval "$(python3 proj.py --sh)"; P="$PJ_PYTHON"; FF="$PJ_FFMPEG"
until [ $(grep -h -c SOME-DONE render_full_0.log render_full_1.log render_fill_0.log render_fill_1.log 2>/dev/null | paste -sd+ - | bc) -ge 4 ]; do
  pgrep -f render_some >/dev/null || { echo "RENDER-STOPPED"; exit 1; }; sleep 30; done
echo "== shot check"
$P - <<'PY'
import json, subprocess, proj
S = json.load(open("full/shots.json")); bad = []
for s in S:
    r = subprocess.run([proj.ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate,nb_frames", "-of", "csv=p=0", s["file_out"]], capture_output=True, text=True).stdout.strip().rstrip(",")
    if r != f"30/1,{s['n']}": bad.append((s["file_out"], r, s["n"]))
print("shot check", len(S), "bad", bad); assert not bad
PY
echo "== captions"; $P full_caps.py | tail -1
echo "== mix"; $P full_audio.py | tail -3
echo "== welcome / title / end"; $P full_assemble.py welcome | tail -1; $P full_assemble.py title | tail -1; $P full_assemble.py end | tail -1
echo "== body"; rm -f full/asm/body_*.mp4 full/asm/range_*.mp4
$P full_assemble.py chunk999 | tail -1
N=$($P -c "import json; print(len(json.load(open('full/asm/chunks.json'))))")
EV=$($P -c "print(','.join(str(i) for i in range($N) if i % 2 == 0))"); OD=$($P -c "print(','.join(str(i) for i in range($N) if i % 2 == 1))")
$P full_assemble.py chunk$EV > full/asm_even.log 2>&1 &
$P full_assemble.py chunk$OD > full/asm_odd.log 2>&1 &
wait
tail -2 full/asm_even.log full/asm_odd.log
echo "== wait hook"; while pgrep -f "hook4.py" >/dev/null; do sleep 30; done
grep -q "hook frames" hook4.log || { echo "HOOK-FAILED"; tail -5 hook4.log; exit 1; }
echo "== join"; $P full_assemble.py join | tail -2
$FF -v error -y -i full/asm/FINAL_4K.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset medium -crf 19 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart full/asm/PREVIEW_1080p.mp4
mkdir -p full/qa
$FF -hide_banner -nostats -i full/asm/PREVIEW_1080p.mp4 -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2> full/qa/scan.txt || true
$FF -hide_banner -nostats -i full/asm/FINAL_4K.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > full/qa/loud.txt || true
$FF -v error -y -i full/asm/PREVIEW_1080p.mp4 -vf "select='not(mod(n\,900))',scale=480:270,tile=6x9" -frames:v 1 full/qa/sheet.jpg || true
mkdir -p full/bak_round2 && cp full/asm/chunks.json full/edl.json full/shots.json full/bak_round2/
D="$PJ_DELIVER_DIR"; mkdir -p "$D"
cp full/asm/FINAL_4K.mp4 "$D/HOW TO STOP RUNNING FROM ANXIETY - Temple of Truth (4K).mp4"
cp full/asm/PREVIEW_1080p.mp4 "$D/HOW TO STOP RUNNING FROM ANXIETY - Temple of Truth (1080p preview).mp4"
rm -f full/asm/video.mp4
df -h ~ | tail -1
echo FINISH-TEMPLE-DONE
