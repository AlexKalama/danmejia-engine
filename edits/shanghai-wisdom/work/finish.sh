#!/bin/zsh
# after the body chunks: join + mux, QA scans, 1080p preview, deliver to the pending folder
cd /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work
P=~/.ai-video-editor/venv/bin/python; FF=~/.local/bin/ffmpeg
$P full_assemble.py join || exit 1
$FF -v error -y -i full/asm/FINAL_4K.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset slow -crf 19 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart full/asm/PREVIEW_1080p.mp4 || exit 1
$FF -hide_banner -i full/asm/PREVIEW_1080p.mp4 -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2> full/qa/scan.txt
$FF -hide_banner -i full/asm/FINAL_4K.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > full/qa/loud.txt
D=/Users/aktorking/Downloads/danmejia-engine/out/2026-11-15/pending/SHANGHAI-WISDOM; mkdir -p $D
cp full/asm/FINAL_4K.mp4 "$D/Everything Has a Checkout Date - Shanghai (4K).mp4"
cp full/asm/PREVIEW_1080p.mp4 "$D/Everything Has a Checkout Date - Shanghai (1080p preview).mp4"
echo FINISH-DONE
