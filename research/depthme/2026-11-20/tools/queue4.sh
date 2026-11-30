#!/bin/bash
# runs teardown_one.sh for every "handle platform" line of queue.txt not yet in done.txt; re-reads the queue each loop
R=/Users/aktorking/Downloads/danmejia-engine/research/depthme/2026-11-20
touch $R/done4.txt
while true; do
  next=$(grep -v -x -F -f $R/done4.txt $R/queue4.txt | head -1)
  [ -z "$next" ] && break
  echo "=== $next $(date +%H:%M)"
  $R/tools/teardown_one.sh $next; rc=$?
  echo "$next" >> $R/done4.txt
  [ $rc -eq 4 ] && { echo "stopped on 429"; break; }
done
echo QUEUE-EMPTY
