#!/bin/zsh
cd /Users/aktorking/Downloads/danmejia-engine/edits/expand-mind
until [ -f work/acq.done ]; do sleep 10; done
/Users/aktorking/.ai-video-editor/venv/bin/python work/autocut.py s6/ac1.json > s6/ac1.log 2>&1
echo done > work/acq2.done
