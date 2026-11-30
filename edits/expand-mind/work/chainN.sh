#!/bin/zsh
# chainN.sh sN gfxfile... : wait for any build job, run qscene, wait for the graphics, then the full build + QA
cd /Users/aktorking/Downloads/danmejia-engine/edits/expand-mind
N=$1; shift
busy() { pgrep -f "python[^ ]* (work/)?(qscene|giant|build)\.py" >/dev/null || pgrep -f "rebuild.sh" >/dev/null }
while busy; do sleep 20; done
/Users/aktorking/.ai-video-editor/venv/bin/python qscene.py $N >> $N/work/build.log 2>&1 || { echo "FAILED qscene" >> $N/work/build.log; exit 1; }
for g in "$@"; do until [ -f "$g" ]; do sleep 20; done; done
while busy; do sleep 20; done
st=(pic); grep -q "^GIANT = dict" $N/plan.py && st+=(giant); st+=(caps mix asm)
zsh work/rebuild.sh $N $st
