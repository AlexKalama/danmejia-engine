#!/bin/bash
# waits for the two in-flight teardowns, then starts queue4
while pgrep -f "teardown_one.sh (therapytothepoint|innertune)" >/dev/null; do sleep 15; done
exec /Users/aktorking/Downloads/danmejia-engine/research/depthme/2026-11-20/tools/queue4.sh
