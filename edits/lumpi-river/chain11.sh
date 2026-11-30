#!/bin/zsh
# aborts on the first error; the delivered file is only replaced once the new render is the full length
set -e
cd /Users/aktorking/Downloads/danmejia-engine/edits/lumpi-river
V=~/.ai-video-editor/venv/bin/python
CAND="$PWD/mix2/final_candidate.mp4"
FINAL="/Users/aktorking/Downloads/danmejia-engine/out/2026-11-08/pending/LUANG-PI-RIVER-LEVELS-OF-SAMADHI/LUANG PI RIVER THE 3 LEVELS OF SAMADHI.mp4"
$V render2.py fx > fx11.log 2>&1
$V render2.py concat > concat11.log 2>&1
grep -q "bad pieces" concat11.log && { grep "bad pieces" concat11.log | grep -q "bad pieces: \[\]" || { echo CHAIN-FAILED bad pieces >> asm11.log; exit 1; } }
$V hook3.py > hook11.log 2>&1
$V assemble2.py "$CAND" --stage body > asm11.log 2>&1
$V assemble2.py "$CAND" --stage final >> asm11.log 2>&1
D=$(~/.local/bin/ffprobe -v error -show_entries format=duration -of csv=p=0 "$CAND")
if (( D > 870 && D < 890 )); then mv -f "$CAND" "$FINAL"; echo "ALL11-END ok $D" >> asm11.log; else echo "CHAIN-FAILED duration $D" >> asm11.log; exit 1; fi
