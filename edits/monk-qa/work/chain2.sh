#!/bin/zsh
cd ~/Downloads/danmejia-engine/edits/monk-qa
P=~/.ai-video-editor/venv/bin/python
G() { (cd gfx && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 PATH=$HOME/.local/bin:$PATH $P gen.py $1 2>&1 | tail -1) }
for N in n2 n3 n4 n7; do
  echo "== $N"; G $N
  $P build.py $N caps pic 2>&1 | grep -v "  shot" | tail -1
  $P giant.py $N 2>&1 | grep -E "giant:|Error|Trace" | tail -2
  $P build.py $N mix asm 2>&1 | tail -2
done
for N in n5 n6; do
  echo "== $N"
  $P giant.py $N 2>&1 | grep -E "giant:|Error|Trace" | tail -2
  $P build.py $N asm 2>&1 | tail -1
done
echo CHAIN-DONE
