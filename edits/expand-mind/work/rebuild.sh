#!/bin/zsh
# rebuild.sh sN stages... : run build stages (and giant/qscene by name) in order, then QA
cd /Users/aktorking/Downloads/danmejia-engine/edits/expand-mind; export PATH=$HOME/.local/bin:$PATH; P=/Users/aktorking/.ai-video-editor/venv/bin/python
N=$1; shift; L=$N/work/build.log
for st in "$@"; do
  case $st in
    giant) $P giant.py $N >> $L 2>&1 || { echo "FAILED giant" >> $L; exit 1; } ;;
    qscene) $P qscene.py $N >> $L 2>&1 || { echo "FAILED qscene" >> $L; exit 1; } ;;
    *) $P build.py $N $st >> $L 2>&1 || { echo "FAILED $st" >> $L; exit 1; } ;;
  esac
done
zsh work/qa.sh $N >> $L 2>&1; echo "BUILD-DONE $N" >> $L
