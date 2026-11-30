#!/bin/zsh
# chain.sh <log> <N:stages> ...   runs Shorts one after another; a failure is logged and the chain moves on
cd /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work
LOG=$1; shift
for job in "$@"; do
  n=${job%%:*}; st=${job#*:}
  echo "=== S$n $st $(date +%H:%M)" >> $LOG
  if shorts/run_s.sh $n $st >> shorts/s$n/build_all.log 2>&1; then echo "S$n OK $(date +%H:%M)" >> $LOG; else echo "S$n FAILED $(date +%H:%M)" >> $LOG; fi
done
echo CHAIN-DONE >> $LOG
