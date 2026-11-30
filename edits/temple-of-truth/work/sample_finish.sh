#!/bin/zsh
# Checkpoint A: wait for the sample shots, assemble 0..END with graphics + captions, mux the sample mix, 1080p preview, QA
cd "$(dirname "$0")"
until grep -q SOME-DONE render_sample_0.log && grep -q SOME-DONE render_sample_1.log; do
  pgrep -f render_some >/dev/null || { echo "RENDER-STOPPED"; exit 1; }; sleep 20; done
P=~/.ai-video-editor/venv/bin/python; FF=~/.local/bin/ffmpeg; END=$(cat sample_end.txt)
D=~/Downloads/danmejia-engine/out/2026-11-24/pending/TEMPLE-OF-TRUTH-SAMPLE
$P full_assemble.py range:0:$END || exit 1
R=$(ls -t full/asm/range_*.mp4 | grep -v _tmp | head -1)
$FF -v error -y -i $R -i full/sample_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart "$D/TEMPLE OF TRUTH - SAMPLE A (4K).mp4"
$FF -v error -y -i "$D/TEMPLE OF TRUTH - SAMPLE A (4K).mp4" -vf scale=1920:1080:flags=lanczos -c:v libx264 -preset medium -crf 18 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -c:a aac -b:a 256k -movflags +faststart "$D/TEMPLE OF TRUTH - SAMPLE A (1080p).mp4"
$FF -v error -y -i "$D/TEMPLE OF TRUTH - SAMPLE A (1080p).mp4" -vf "select='not(mod(n\,150))',scale=480:270,tile=6x4" -frames:v 1 qa/sample_sheet.jpg
$FF -hide_banner -i "$D/TEMPLE OF TRUTH - SAMPLE A (1080p).mp4" -vf "blackdetect=d=0.2:pix_th=0.08,freezedetect=n=0.002:d=1.2" -an -f null - 2>&1 | grep -E "black_start|freeze_start" > qa/sample_scan.txt
echo "SAMPLE-DONE scan lines: $(wc -l < qa/sample_scan.txt)"
