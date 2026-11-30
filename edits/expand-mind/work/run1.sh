#!/bin/zsh
cd /Users/aktorking/Downloads/danmejia-engine/edits/expand-mind; export PATH=$HOME/.local/bin:$PATH; P=/Users/aktorking/.ai-video-editor/venv/bin/python
N=$1; L=$N/work/build.log
while pgrep -f "python[^ ]* (work/)?(qscene|voices|giant|build)\.py" >/dev/null; do sleep 15; done
[ -f $N/work/q.mp4 ] || $P qscene.py $N >> $L 2>&1 || { echo "FAILED qscene" >> $L; exit 1; }
for st in pic; do $P build.py $N $st >> $L 2>&1 || { echo "FAILED $st" >> $L; exit 1; }; done
$P giant.py $N >> $L 2>&1 || { echo "FAILED giant" >> $L; exit 1; }
for st in caps mix asm; do $P build.py $N $st >> $L 2>&1 || { echo "FAILED $st" >> $L; exit 1; }; done
zsh work/qa.sh $N >> $L 2>&1
echo "BUILD-DONE $N" >> $L
