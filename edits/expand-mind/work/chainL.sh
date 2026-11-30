#!/bin/zsh
# chainL.sh sN gfxfile... : like chainN but every heavy step holds work/heavy.lock (one heavy job at a time)
cd /Users/aktorking/Downloads/danmejia-engine/edits/expand-mind
N=$1; shift
lock() { until mkdir work/heavy.lock 2>/dev/null; do sleep 20; done; }
unlock() { rmdir work/heavy.lock 2>/dev/null; }
busy() { pgrep -f "python[^ ]* (work/)?(qscene|giant|build)\.py" >/dev/null || pgrep -f "rebuild.sh" >/dev/null || pgrep -f "chainN.sh" >/dev/null }
while busy; do sleep 20; done
lock; /Users/aktorking/.ai-video-editor/venv/bin/python qscene.py $N >> $N/work/build.log 2>&1; r=$?; unlock
[ $r -eq 0 ] || { echo "FAILED qscene" >> $N/work/build.log; exit 1; }
for g in "$@"; do until [ -f "$g" ]; do sleep 20; done; done
st=(pic); grep -q "^GIANT = dict" $N/plan.py && st+=(giant); st+=(caps mix asm)
lock; zsh work/rebuild.sh $N $st; unlock
