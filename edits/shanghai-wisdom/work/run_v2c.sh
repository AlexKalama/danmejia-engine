#!/bin/zsh
cd /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work
rm -f full/render_0.log full/render_1.log
/Users/aktorking/.ai-video-editor/venv/bin/python render_full.py 0 2 > full/render_0.log 2>&1 &
/Users/aktorking/.ai-video-editor/venv/bin/python render_full.py 1 2 > full/render_1.log 2>&1 &
./finish_v2c.sh > full/finish_v2c.log 2>&1
