#!/bin/zsh
# re-renders the one B-roll piece with the bad frames; replaces the delivered file only after a full-length check and a clean red-frame scan
set -e
cd /Users/aktorking/Downloads/danmejia-engine/edits/lumpi-river
V=~/.ai-video-editor/venv/bin/python
CAND="$PWD/mix2/final_candidate.mp4"
FINAL="/Users/aktorking/Downloads/danmejia-engine/out/2026-11-08/pending/LUANG-PI-RIVER-LEVELS-OF-SAMADHI/LUANG PI RIVER THE 3 LEVELS OF SAMADHI.mp4"
$V render2.py broll > fx12.log 2>&1
$V render2.py concat > concat12.log 2>&1
grep "bad pieces" concat12.log | grep -q "bad pieces: \[\]" || { echo CHAIN-FAILED bad pieces; exit 1; }
$V assemble2.py "$CAND" --stage body > asm12.log 2>&1
$V assemble2.py "$CAND" --stage final >> asm12.log 2>&1
D=$(~/.local/bin/ffprobe -v error -show_entries format=duration -of csv=p=0 "$CAND")
$V frame_scan.py "$CAND" > scan12.log 2>&1
cat scan12.log
grep -q "OFFLINE 0" scan12.log || { echo CHAIN-FAILED scan; exit 1; }
if (( D > 870 && D < 890 )); then mv -f "$CAND" "$FINAL"; echo "ALL12-END ok $D"; else echo "CHAIN-FAILED duration $D"; exit 1; fi
