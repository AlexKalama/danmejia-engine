#!/bin/zsh
# fix_chain.sh <log> N:stages ... : one Short after another with its own stages
cd "${DAN_WORK:-$(cd "$(dirname "$0")/.." && pwd)}"; export PATH=$HOME/.local/bin:$PATH; P=~/.ai-video-editor/venv/bin/python; LOG=$1; shift
for it in "$@"; do
  n=${it%%:*}; st=${it#*:}; echo "=== S$n $st $(date +%H:%M) free $(df -g ~ | tail -1 | awk '{print $4}') GB" >> $LOG
  if $P shorts/tb.py $n $st > shorts/s$n/fix.log 2>&1; then echo "S$n OK $(date +%H:%M)" >> $LOG; else echo "S$n FAILED: $(tail -2 shorts/s$n/fix.log | tr '\n' ' ')" >> $LOG; fi
done
echo CHAIN-DONE >> $LOG
