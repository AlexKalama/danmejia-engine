#!/bin/zsh
# after.sh "<pgrep pattern to wait for>" sN stages... : wait until no matching python job runs, then rebuild.sh
cd /Users/aktorking/Downloads/danmejia-engine/edits/expand-mind
pat=$1; shift
while pgrep -f "$pat" >/dev/null; do sleep 15; done
zsh work/rebuild.sh "$@"
