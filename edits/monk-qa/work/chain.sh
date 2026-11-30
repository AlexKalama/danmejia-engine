#!/bin/zsh
cd ~/Downloads/danmejia-engine/edits/monk-qa
P=~/.ai-video-editor/venv/bin/python
$P build.py n1 caps asm 2>&1 | tail -1
for N in n2 n3 n4 n5 n6 n7; do
  echo "== $N"
  (cd gfx && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 PATH=$HOME/.local/bin:$PATH $P gen.py $N 2>&1 | tail -2)
  $P build.py $N caps pic 2>&1 | grep -v "  shot" | tail -2
  $P giant.py $N 2>&1 | grep -E "giant:|opener|Error|Trace" | tail -3
  $P build.py $N mix asm 2>&1 | tail -2
done
echo CHAIN-DONE
