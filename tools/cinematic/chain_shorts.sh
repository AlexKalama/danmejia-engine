#!/bin/zsh
set -e
cd /Users/aktorking/Downloads/danmejia-engine/edits/lumpi-river
V=~/.ai-video-editor/venv/bin/python
for s in "$@"; do $V shorts_render.py $s mg base > shorts/$s.log 2>&1; $V shorts_render.py $s words >> shorts/$s.log 2>&1; $V shorts_render.py $s final >> shorts/$s.log 2>&1; echo "$s END"; done
