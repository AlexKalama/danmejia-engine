#!/bin/zsh
set -e
cd /Users/aktorking/Downloads/danmejia-engine/edits/lumpi-river
V=~/.ai-video-editor/venv/bin/python
rm mg/vs1w0.mov mg/vs1w1.mov mg/vs2w0.mov mg/vs2w1.mov mg/vs5w0.mov mg/vs5w1.mov
($V shorts_render.py s2 mg words final > shorts/s2.log 2>&1; echo "s2 END $?") &
A=$!
($V shorts_render.py s1 mg base words final > shorts/s1.log 2>&1; echo "s1 END $?") &
B=$!
($V shorts_render.py s5 mg base words final > shorts/s5.log 2>&1; echo "s5 END $?") &
C=$!
wait $A $B $C
echo REDO-DONE
