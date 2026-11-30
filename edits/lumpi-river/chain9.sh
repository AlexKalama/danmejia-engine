V=~/.ai-video-editor/venv/bin/python
$V mg_build.py mg/spec.json --render all > mg/render9.log 2>&1
$V render2.py talk > talk9.log 2>&1
$V render2.py broll > broll9.log 2>&1
$V render2.py fx > fx9.log 2>&1
$V render2.py concat > concat9.log 2>&1
echo CHAIN9-END >> concat9.log
$V assemble2.py "/Users/aktorking/Downloads/danmejia-engine/out/2026-11-08/pending/LUANG-PI-RIVER-LEVELS-OF-SAMADHI/LUANG PI RIVER THE 3 LEVELS OF SAMADHI.mp4" --stage body > asm9.log 2>&1
$V assemble2.py "/Users/aktorking/Downloads/danmejia-engine/out/2026-11-08/pending/LUANG-PI-RIVER-LEVELS-OF-SAMADHI/LUANG PI RIVER THE 3 LEVELS OF SAMADHI.mp4" --stage final >> asm9.log 2>&1
echo ALL9-END >> asm9.log
