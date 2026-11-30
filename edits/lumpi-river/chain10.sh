V=~/.ai-video-editor/venv/bin/python
$V render2.py fx > fx10.log 2>&1
$V render2.py concat > concat10.log 2>&1
$V hook3.py > hook10.log 2>&1
$V assemble2.py "/Users/aktorking/Downloads/danmejia-engine/out/2026-11-08/pending/LUANG-PI-RIVER-LEVELS-OF-SAMADHI/LUANG PI RIVER THE 3 LEVELS OF SAMADHI.mp4" --stage body > asm10.log 2>&1
$V assemble2.py "/Users/aktorking/Downloads/danmejia-engine/out/2026-11-08/pending/LUANG-PI-RIVER-LEVELS-OF-SAMADHI/LUANG PI RIVER THE 3 LEVELS OF SAMADHI.mp4" --stage final >> asm10.log 2>&1
echo ALL10-END >> asm10.log
