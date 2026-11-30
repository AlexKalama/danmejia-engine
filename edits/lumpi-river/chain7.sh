until grep -q CHAIN6-END concat6.log 2>/dev/null; do sleep 15; done
V=~/.ai-video-editor/venv/bin/python
$V assemble2.py "/Users/aktorking/Downloads/danmejia-engine/out/2026-11-08/pending/LUANG-PI-RIVER-LEVELS-OF-SAMADHI/LUANG PI RIVER THE 3 LEVELS OF SAMADHI.mp4" --stage body > asm7.log 2>&1
$V assemble2.py "/Users/aktorking/Downloads/danmejia-engine/out/2026-11-08/pending/LUANG-PI-RIVER-LEVELS-OF-SAMADHI/LUANG PI RIVER THE 3 LEVELS OF SAMADHI.mp4" --stage final >> asm7.log 2>&1
echo CHAIN7-END >> asm7.log
