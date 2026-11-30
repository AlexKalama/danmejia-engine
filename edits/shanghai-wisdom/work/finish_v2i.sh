#!/bin/zsh
# v2i: new hook line 2 ("you get to do things"), body opener centred, Alipay counter on Dan - rebuild hook, mix, chunks 0 + 2
set -e
cd /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work
P=~/.ai-video-editor/venv/bin/python; FF=~/.local/bin/ffmpeg
find full/shots -name "*.part*" -delete
$P render_full.py 0 1 > full/render_f.log 2>&1; grep -h WORKER-DONE full/render_f.log
$P - <<'PY'
import json, subprocess
S = json.load(open("full/shots.json")); bad = []
for s in S:
    r = subprocess.run(["/Users/aktorking/.local/bin/ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate,nb_frames", "-of", "csv=p=0", s["file_out"]], capture_output=True, text=True).stdout.strip()
    if r != f"30/1,{s['n']}": bad.append((s["file_out"], r, s["n"]))
print("shot check", len(S), "bad", bad); assert not bad
PY
echo "== montage"; $P full_hook.py; rm -rf hook2/matte_cache hook2/mg/*.mov
$P hook4.py all 2>&1 | grep -vE "Broken pipe|muxing|trailer|closing file|submitting" | tail -8
echo "== mix"; $P full_audio.py | tail -3
echo "== body chunks 0 + 2"; $P full_assemble.py chunk999 | tail -1
$P - <<'PY'
import json
a = json.load(open("full/bak_v2i/chunks.json")); b = json.load(open("full/asm/chunks.json"))
assert a == b, (a, b); print("chunks unchanged; rebuilding 0 and 2")
PY
rm -f full/asm/body_00.mp4 full/asm/body_02.mp4
$P full_assemble.py chunk0,2 > full/asm_v2i.log 2>&1; tail -3 full/asm_v2i.log
echo "== join"; $P full_assemble.py join | tail -2
$FF -v error -y -i full/asm/FINAL_4K.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset medium -crf 19 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart full/asm/PREVIEW_1080p.mp4
$FF -hide_banner -nostats -i full/asm/PREVIEW_1080p.mp4 -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2> full/qa/scan.txt || true
$FF -hide_banner -nostats -i full/asm/FINAL_4K.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > full/qa/loud.txt || true
echo FINISH-V2I-DONE
