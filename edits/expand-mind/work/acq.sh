#!/bin/zsh
cd /Users/aktorking/Downloads/danmejia-engine/edits/expand-mind
while pgrep -f "python[^ ]* work/autocut.py" >/dev/null; do sleep 10; done
for J in s4/ac1.json s5/ac1.json; do /Users/aktorking/.ai-video-editor/venv/bin/python work/autocut.py $J > ${J%.json}.log 2>&1; done
echo ACQ-DONE > work/acq.done
