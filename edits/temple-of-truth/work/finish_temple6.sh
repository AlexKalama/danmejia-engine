#!/bin/zsh
# r6 chain (Dan 2026-11-26: wider framing, no half faces, brighter roofs, caption spellings, 1:40 Ash, 8:20 no blur):
# shots already rendered -> orphan cleanup -> body chunks -> join -> preview -> QA -> deliver (hard links) -> tidy
set -e; setopt pipefail nullglob
cd "$(dirname "$0")"; eval "$(python3 proj.py --sh)"; P="$PJ_PYTHON"; FF="$PJ_FFMPEG"
$P -c "
import json,os; S=json.load(open('full/shots.json')); m=[s['file_out'] for s in S if not os.path.exists(s['file_out'])]
print('missing shots', len(m)); assert not m, m[:5]"
$P -c "
import json,os; keep={os.path.basename(s['file_out']) for s in json.load(open('full/shots.json'))}; gone=[f for f in os.listdir('full/shots') if f.endswith('.mp4') and f not in keep]
[os.remove('full/shots/'+f) for f in gone]; print('removed orphan shots', len(gone))"
df -h ~ | tail -1
echo "== body"; rm -f full/asm/body_*.mp4 full/asm/range_*.mp4
$P full_assemble.py chunk999 | tail -1
N=$($P -c "import json; print(len(json.load(open('full/asm/chunks.json'))))")
EV=$($P -c "print(','.join(str(i) for i in range($N) if i % 2 == 0))"); OD=$($P -c "print(','.join(str(i) for i in range($N) if i % 2 == 1))")
$P full_assemble.py chunk$EV > full/asm_even.log 2>&1 &
$P full_assemble.py chunk$OD > full/asm_odd.log 2>&1 &
wait
tail -2 full/asm_even.log full/asm_odd.log
df -h ~ | tail -1
echo "== join"; rm -f full/asm/FINAL_4K.mp4 full/asm/PREVIEW_1080p.mp4   # unlink r5 (its delivered hard link survives)
$P full_assemble.py join | tail -2
$FF -v error -y -i full/asm/FINAL_4K.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset medium -crf 19 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart full/asm/PREVIEW_1080p.mp4
mkdir -p full/qa
$FF -hide_banner -nostats -i full/asm/PREVIEW_1080p.mp4 -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2> full/qa/scan_r6.txt || true
$FF -hide_banner -nostats -i full/asm/FINAL_4K.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > full/qa/loud_r6.txt || true
$FF -v error -y -i full/asm/PREVIEW_1080p.mp4 -vf "select='not(mod(n\,900))',scale=480:270,tile=6x9" -frames:v 1 full/qa/sheet_r6.jpg || true
mkdir -p full/bak_round6_out && cp full/asm/chunks.json full/edl.json full/shots.json full/subs_body.json full/bak_round6_out/
D=/Users/aktorking/Downloads/danmejia-engine/out/2026-11-26/pending/TEMPLE-OF-TRUTH-R6; mkdir -p "$D"
ln -f full/asm/FINAL_4K.mp4 "$D/HOW TO STOP RUNNING FROM ANXIETY - Temple of Truth R6 (4K).mp4"
ln -f full/asm/PREVIEW_1080p.mp4 "$D/HOW TO STOP RUNNING FROM ANXIETY - Temple of Truth R6 (1080p preview).mp4"
rm -f full/asm/video.mp4 full/asm/body_*.mp4
df -h ~ | tail -1
echo FINISH-TEMPLE6-DONE
