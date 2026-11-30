#!/bin/zsh
# queue.sh nN ... : wait until no Short is building (FULL-DONE in every running log), then build these
cd ~/Downloads/danmejia-engine/edits/monk-qa
while ps -axo command | grep -v grep | grep -q "^/bin/zsh work/full.sh\|^zsh work/full.sh\|full.sh n"; do sleep 15; done
exec work/full.sh "$@"
