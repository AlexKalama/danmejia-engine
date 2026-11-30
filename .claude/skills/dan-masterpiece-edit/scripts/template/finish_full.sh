#!/bin/zsh
# First full build, edit -> delivery (the Shanghai v2e run order + finish.sh delivery). Intake (ex48, prep_audio, align_export,
# tx2, clean, dereverb_clips, track_all, tx_local) must be done; full_edl/full_plan/full_hook/mg2 beats written for this video.
set -e; setopt pipefail          # a failing python step stops the run even when piped into tail
cd "$(dirname "$0")"; eval "$(python3 proj.py --sh)"
P="$PJ_PYTHON"; FF="$PJ_FFMPEG"
echo "== edit"; $P full_edl.py | tail -1; $P full_shots.py | tail -1
[ -f shop_track.py ] && grep -q '"trk"' full/shots.json && $P shop_track.py | tail -1 || true
echo "== shots"; find full/shots -name "*.part*" -delete
$P render_full.py 0 2 > full/render_0.log 2>&1 &
$P render_full.py 1 2 > full/render_1.log 2>&1 &
wait
grep -h WORKER-DONE full/render_0.log full/render_1.log
$P - <<'PY'
import json, subprocess, proj
S = json.load(open("full/shots.json")); bad = []
for s in S:
    r = subprocess.run([proj.ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate,nb_frames", "-of", "csv=p=0", s["file_out"]], capture_output=True, text=True).stdout.strip()
    if r != f"30/1,{s['n']}": bad.append((s["file_out"], r, s["n"]))
print("shot check", len(S), "bad", bad); assert not bad
PY
$P qa_sheet.py > full/qa.log 2>&1 &
echo "== graphics"; $P mg2_build.py --render 2>&1 | grep -E "^render" | tail -30
echo "== montage"; $P full_hook.py; rm -rf hook2/matte_cache hook2/mg/*.mov
$P hook4.py all 2>&1 | grep -vE "Broken pipe|muxing|trailer|closing file|submitting" | tail -8
echo "== voice"; $P full_voice.py | tail -2; $P splice_check.py > full/splice_check.txt 2>&1 || true
$P full_tx.py > full/tx.log 2>&1; $P full_caps.py | tail -1
echo "== mix"; $P full_audio.py | tail -3
echo "== welcome / title / end"; $P full_assemble.py welcome | tail -1; $P full_assemble.py title | tail -1; $P full_assemble.py end | tail -1
echo "== body"; rm -f full/asm/body_*.mp4
$P full_assemble.py chunk999 | tail -1
N=$($P -c "import json; print(len(json.load(open('full/asm/chunks.json'))))")
EV=$($P -c "print(','.join(str(i) for i in range($N) if i % 2 == 0))"); OD=$($P -c "print(','.join(str(i) for i in range($N) if i % 2 == 1))")
$P full_assemble.py chunk$EV > full/asm_even.log 2>&1 &
$P full_assemble.py chunk$OD > full/asm_odd.log 2>&1 &
wait
tail -2 full/asm_even.log full/asm_odd.log
echo "== join"; $P full_assemble.py join | tail -2
$FF -v error -y -i full/asm/FINAL_4K.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset medium -crf 19 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart full/asm/PREVIEW_1080p.mp4
$FF -hide_banner -nostats -i full/asm/PREVIEW_1080p.mp4 -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2> full/qa/scan.txt || true
$FF -hide_banner -nostats -i full/asm/FINAL_4K.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > full/qa/loud.txt || true
mkdir -p full/bak_first && cp full/asm/chunks.json full/bak_first/      # baseline for incremental rounds (finish_v2j.sh pattern)
D="$PJ_DELIVER_DIR"; mkdir -p "$D"
cp full/asm/FINAL_4K.mp4 "$D/$PJ_DELIVER_TITLE (4K).mp4"
cp full/asm/PREVIEW_1080p.mp4 "$D/$PJ_DELIVER_TITLE (1080p preview).mp4"
echo FINISH-FULL-DONE
