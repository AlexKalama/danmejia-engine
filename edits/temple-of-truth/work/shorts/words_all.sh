#!/bin/zsh
cd /Users/aktorking/Downloads/danmejia-engine/edits/temple-of-truth/work
export PATH=$HOME/.local/bin:$PATH; P=~/.ai-video-editor/venv/bin/python
for n in $(seq 1 16); do $P shorts/tb.py $n words 2>&1 | grep -v Warn | grep -E "caption words|onsets|Error|Traceback|assert" ; done
echo WORDS-DONE
