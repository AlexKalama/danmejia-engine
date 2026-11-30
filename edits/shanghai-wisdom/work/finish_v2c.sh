#!/bin/zsh
# Shanghai v2c: wait for shots, verify every shot (exists, 30/1, frame count), rebuild all body chunks, join, preview, QA, copy to pending.
set -e
cd /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work
P=~/.ai-video-editor/venv/bin/python; FF=~/.local/bin/ffmpeg
while true; do
  d=$(cat full/render_0.log full/render_1.log 2>/dev/null | grep -c WORKER-DONE || true)
  [ "$d" -ge 2 ] && break
  pgrep -f "render_full.py" >/dev/null || { echo "render workers died"; exit 1; }
  sleep 30
done
$P - <<'PY'
import json, subprocess
S = json.load(open("full/shots.json")); bad = []
for s in S:
    r = subprocess.run(["/Users/aktorking/.local/bin/ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate,nb_frames", "-of", "csv=p=0", s["file_out"]], capture_output=True, text=True).stdout.strip()
    if r != f"30/1,{s['n']}": bad.append((s["file_out"], r, s["n"]))
print("shot check", len(S), "bad", bad); assert not bad
PY
rm -f full/asm/body_*.mp4
echo "== chunks"; $P full_assemble.py chunk999 | tail -1
N=$($P -c "import json; print(len(json.load(open('full/asm/chunks.json'))))")
EV=$($P -c "print(','.join(str(i) for i in range($N) if i % 2 == 0))"); OD=$($P -c "print(','.join(str(i) for i in range($N) if i % 2 == 1))")
$P full_assemble.py chunk$EV > full/asm_even3.log 2>&1 &
$P full_assemble.py chunk$OD > full/asm_odd3.log 2>&1 &
wait
tail -3 full/asm_even3.log full/asm_odd3.log
echo "== join"; $P full_assemble.py join | tail -2
$FF -v error -y -i full/asm/FINAL_4K.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset medium -crf 19 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart full/asm/PREVIEW_1080p.mp4
$FF -hide_banner -nostats -i full/asm/PREVIEW_1080p.mp4 -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2> full/qa/scan.txt || true
$FF -hide_banner -nostats -i full/asm/FINAL_4K.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > full/qa/loud.txt || true
echo FINISH-V2C-DONE
