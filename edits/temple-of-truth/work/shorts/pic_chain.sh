#!/bin/zsh
# pic_chain.sh <log> N... : edl,voice,shots,render for each Short (picture + voice only)
cd "${DAN_WORK:-$(cd "$(dirname "$0")/.." && pwd)}"; export PATH=$HOME/.local/bin:$PATH; P=~/.ai-video-editor/venv/bin/python; LOG=$1; shift
for n in "$@"; do
  mkdir -p shorts/s$n; echo "=== S$n $(date +%H:%M) free $(df -g ~ | tail -1 | awk '{print $4}') GB" >> $LOG
  if $P shorts/tb.py $n edl,voice,shots,render > shorts/s$n/pic.log 2>&1; then echo "S$n PIC OK $(date +%H:%M)" >> $LOG; else echo "S$n PIC FAILED: $(tail -2 shorts/s$n/pic.log | tr '\n' ' ')" >> $LOG; fi
done
echo CHAIN-DONE >> $LOG
