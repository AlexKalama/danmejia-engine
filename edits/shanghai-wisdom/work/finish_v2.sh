#!/bin/zsh
# Shanghai v2: wait for shots + montage, then mix, body chunks (2 in parallel), join, 1080p preview, QA, copy to pending.
set -e
cd /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work
P=~/.ai-video-editor/venv/bin/python; FF=~/.local/bin/ffmpeg
while true; do
  d=$(cat full/render_0.log full/render_1.log 2>/dev/null | grep -c WORKER-DONE || true)
  [ "$d" -ge 2 ] && break
  pgrep -f "render_full.py" >/dev/null || { echo "render workers died"; exit 1; }
  sleep 30
done
$P -c "
import json, os
S = json.load(open('full/shots.json')); miss = [s['file_out'] for s in S if not os.path.exists(s['file_out'])]
print('missing shots', len(miss)); assert not miss"
while ! grep -q "HOOK-DONE" hook2_comp.log 2>/dev/null; do
  grep -q "Traceback" hook2_comp.log hook2_v2b.log 2>/dev/null && { echo "montage failed"; exit 1; }
  sleep 30
done
echo "== mix"; $P full_audio.py | tail -4
echo "== chunks"; $P full_assemble.py chunk999 | tail -1
N=$($P -c "import json; print(len(json.load(open('full/asm/chunks.json'))))")
EV=$($P -c "print(','.join(str(i) for i in range($N) if i % 2 == 0))"); OD=$($P -c "print(','.join(str(i) for i in range($N) if i % 2 == 1))")
$P full_assemble.py chunk$EV > full/asm_even.log 2>&1 &
$P full_assemble.py chunk$OD > full/asm_odd.log 2>&1 &
wait
tail -2 full/asm_even.log full/asm_odd.log
echo "== join"; $P full_assemble.py join | tail -2
$FF -v error -y -i full/asm/FINAL_4K.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset slow -crf 19 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart full/asm/PREVIEW_1080p.mp4
$FF -hide_banner -i full/asm/PREVIEW_1080p.mp4 -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2> full/qa/scan.txt || true
$FF -hide_banner -i full/asm/FINAL_4K.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > full/qa/loud.txt || true
D=/Users/aktorking/Downloads/danmejia-engine/out/2026-11-16/pending/SHANGHAI-WISDOM-V2; mkdir -p $D
cp full/asm/FINAL_4K.mp4 "$D/Everything Has a Checkout Date - Shanghai v2 (4K).mp4"
cp full/asm/PREVIEW_1080p.mp4 "$D/Everything Has a Checkout Date - Shanghai v2 (1080p preview).mp4"
echo FINISH-V2-DONE
