#!/bin/zsh
set -e
cd /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work
P=~/.ai-video-editor/venv/bin/python; FF=~/.local/bin/ffmpeg
find full/shots -name "*.part*" -delete
$P render_full.py 0 2 > full/render_g0.log 2>&1 & $P render_full.py 1 2 > full/render_g1.log 2>&1; wait
grep -h WORKER-DONE full/render_g*.log
echo "== montage words"; rm -f hook2/mg/*.mov
$P hook4.py mg 2>&1 | tail -3; $P hook4.py comp 2>&1 | grep -vE "Broken pipe|muxing|trailer|closing file|submitting" | tail -3
echo "== chunk 2"; rm -f full/asm/body_02.mp4
$P full_assemble.py chunk2 > full/asm_v2i2.log 2>&1; tail -2 full/asm_v2i2.log
echo "== join"; $P full_assemble.py join | tail -2
$FF -v error -y -i full/asm/FINAL_4K.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset medium -crf 19 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart full/asm/PREVIEW_1080p.mp4
$FF -hide_banner -nostats -i full/asm/PREVIEW_1080p.mp4 -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2> full/qa/scan.txt || true
$FF -hide_banner -nostats -i full/asm/FINAL_4K.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > full/qa/loud.txt || true
echo FINISH-V2I2-DONE
