#!/bin/zsh
# chain_all.sh <log> N1 N2 ... : full build + QA of each Short in turn; shot files are deleted once its base.mp4 passed (disk)
cd "${DAN_WORK:-$(cd "$(dirname "$0")/.." && pwd)}"
export PATH=$HOME/.local/bin:$PATH; P=~/.ai-video-editor/venv/bin/python; LOG=$1; shift
for n in "$@"; do
  echo "=== S$n $(date +%H:%M) free $(df -g ~ | tail -1 | awk '{print $4}') GB" >> $LOG
  mkdir -p shorts/s$n
  if $P shorts/tb.py $n edl,voice,shots,render,caps,giant,mix,asm > shorts/s$n/build.log 2>&1; then
    zsh shorts/qa.sh $n >> shorts/s$n/build.log 2>&1; $P shorts/qa2.py $n >> shorts/s$n/build.log 2>&1; $P shorts/stills.py $n >> shorts/s$n/build.log 2>&1
    $P -c "import json,os;[os.remove(s['file_out']) for s in json.load(open('shorts/s$n/shots.json')) if os.path.exists(s['file_out'])]"
    echo "S$n OK $(date +%H:%M)" >> $LOG
  else echo "S$n FAILED $(date +%H:%M): $(tail -2 shorts/s$n/build.log | tr '\n' ' ')" >> $LOG; fi
done
echo CHAIN-DONE >> $LOG
