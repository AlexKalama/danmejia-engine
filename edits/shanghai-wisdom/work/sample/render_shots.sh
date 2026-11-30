cd /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work
P=~/.ai-video-editor/venv/bin/python
$P reframe.py sample/shots.json 0 2 4 6 8 10 12 14 > sample/w0.log 2>&1 &
$P reframe.py sample/shots.json 1 3 5 7 9 11 13 15 > sample/w1.log 2>&1 &
wait
$P sample_assemble.py > sample/asm.log 2>&1
echo ALL-DONE >> sample/asm.log
