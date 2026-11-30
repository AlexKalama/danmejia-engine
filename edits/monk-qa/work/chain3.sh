#!/bin/zsh
cd ~/Downloads/danmejia-engine/edits/monk-qa
until grep -q CHAIN-DONE work/chain2.log; do sleep 15; done
P=~/.ai-video-editor/venv/bin/python
for N in n5 n6; do
  echo "== $N"; (cd gfx && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 PATH=$HOME/.local/bin:$PATH $P gen.py $N 2>&1 | tail -1)
  $P build.py $N pic asm 2>&1 | grep -v "  shot" | tail -2
done
echo CHAIN3-DONE
