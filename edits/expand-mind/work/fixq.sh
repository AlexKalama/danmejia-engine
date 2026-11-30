#!/bin/zsh
# fixq.sh nN : re-render only the question scene, then re-mix and re-assemble (after a build of nN has finished)
cd ~/Downloads/danmejia-engine/edits/monk-qa; P=~/.ai-video-editor/venv/bin/python
while ps -axo command | grep -v grep | grep -q "full.sh n"; do sleep 15; done
for N in "$@"; do $P qscene.py $N 2>&1 | grep -E "qscene:|Error"; $P build.py $N mix asm 2>&1 | tail -2; done
echo FIXQ-DONE
