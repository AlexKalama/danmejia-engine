#!/bin/bash
set -e
cd /Users/aktorking/Downloads/danmejia-engine/edits/awareness
PY=~/.ai-video-editor/venv/bin/python
$PY make_voice.py
$PY captions_build.py
$PY plan_shots.py | head -3
$PY montage_text.py
(cd dyn_montage && until mkdir /tmp/hf_render.lock 2>/dev/null; do sleep 5; done; npx hyperframes render --format mov -o ../montage_text.mov --quiet > ../montage_text.log 2>&1; rmdir /tmp/hf_render.lock)
rm -rf pieces; mkdir pieces
$PY render_body.py
echo BODYPLAIN-DONE
$PY assemble.py ../../out/2026-11-06-come-to-awareness-v3.mp4 --stage montage
$PY assemble.py ../../out/2026-11-06-come-to-awareness-v3.mp4 --stage body
$PY assemble.py ../../out/2026-11-06-come-to-awareness-v3.mp4 --stage final
echo V3-DONE
