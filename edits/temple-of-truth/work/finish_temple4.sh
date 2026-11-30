#!/bin/zsh
# r4 chain: captions + mix -> wait shots -> body chunks -> wait hook -> join -> preview -> QA -> deliver (hard links) -> tidy
set -e; setopt pipefail nullglob
cd "$(dirname "$0")"; eval "$(python3 proj.py --sh)"; P="$PJ_PYTHON"; FF="$PJ_FFMPEG"
echo "== wait shots (transcription runs after them)"; while pgrep -f "render_full.py" >/dev/null; do sleep 60; done
echo "== transcription"; $P full_tx.py > full_tx_r4.log 2>&1
$P splice_check.py > full/qa/splice_check_r4.txt 2>&1 || true
echo "== captions"; $P full_caps.py | tail -1
echo "== mix"; $P full_audio.py | grep -E "transitions|I:|Peak|LRA" || true
$P make_manifest.py | tail -1
echo "== wait shots"; while pgrep -f "render_full.py" >/dev/null; do sleep 60; done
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
echo "== wait hook"; while pgrep -f "hook4.py" >/dev/null; do sleep 30; done
grep -q "HOOK-R4-DONE" hook4_r4.log || { echo "HOOK-FAILED"; tail -5 hook4_r3.log; exit 1; }
echo "== join"; rm -f full/asm/FINAL_4K.mp4 full/asm/PREVIEW_1080p.mp4   # unlink r3 (its delivered hard link survives)
$P full_assemble.py join | tail -2
$FF -v error -y -i full/asm/FINAL_4K.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset medium -crf 19 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart full/asm/PREVIEW_1080p.mp4
mkdir -p full/qa
$FF -hide_banner -nostats -i full/asm/PREVIEW_1080p.mp4 -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2> full/qa/scan.txt || true
$FF -hide_banner -nostats -i full/asm/FINAL_4K.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > full/qa/loud.txt || true
$FF -v error -y -i full/asm/PREVIEW_1080p.mp4 -vf "select='not(mod(n\,900))',scale=480:270,tile=6x9" -frames:v 1 full/qa/sheet.jpg || true
mkdir -p full/bak_round4_out && cp full/asm/chunks.json full/edl.json full/shots.json full/bak_round4_out/
D=/Users/aktorking/Downloads/danmejia-engine/out/2026-11-25/pending/TEMPLE-OF-TRUTH-R4; mkdir -p "$D"
ln -f full/asm/FINAL_4K.mp4 "$D/HOW TO STOP RUNNING FROM ANXIETY - Temple of Truth R4 (4K).mp4"
ln -f full/asm/PREVIEW_1080p.mp4 "$D/HOW TO STOP RUNNING FROM ANXIETY - Temple of Truth R4 (1080p preview).mp4"
rm -f full/asm/video.mp4 full/asm/body_*.mp4
df -h ~ | tail -1
echo FINISH-TEMPLE4-DONE
