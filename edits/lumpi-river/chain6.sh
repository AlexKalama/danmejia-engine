V=~/.ai-video-editor/venv/bin/python
$V mg_build.py mg/spec.json --render all > mg/render6.log 2>&1
$V render2.py talk > talk6.log 2>&1
$V render2.py broll > broll6.log 2>&1
$V render2.py fx > fx6.log 2>&1
$V render2.py concat > concat6.log 2>&1
echo CHAIN6-END >> concat6.log
