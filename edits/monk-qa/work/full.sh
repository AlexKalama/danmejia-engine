#!/bin/zsh
# full.sh nN ... : scenes -> question scene -> captions -> picture -> exact-words opener -> mix -> assemble, one Short after another
cd ~/Downloads/danmejia-engine/edits/monk-qa
P=~/.ai-video-editor/venv/bin/python
for N in "$@"; do
  echo "== $N $(date +%T)"
  (cd gfx && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 PATH=$HOME/.local/bin:$PATH $P scenes2.py $N 2>&1 | grep -E "render|Error|Trace|not found" )
  $P qscene.py $N 2>&1 | grep -E "qscene:|Error|Trace"
  $P build.py $N caps pic 2>&1 | grep -v "  shot" | tail -3
  $P giant.py $N 2>&1 | grep -E "giant:|Error|Trace|not found" | tail -2
  [ -f $N/work/bam.json ] && $P bam.py $N 2>&1 | tail -1
  $P build.py $N mix asm 2>&1 | tail -3
done
echo FULL-DONE
