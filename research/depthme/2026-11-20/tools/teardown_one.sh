#!/bin/bash
# teardown_one.sh <handle> <platform> [top] [control]  -- the dan-niche-research step 2-4 pipeline for one creator, then frees disk.
set -u
cd /Users/aktorking/Downloads/danmejia-engine
h=$1; plat=$2; top=${3:-6}; ctl=${4:-3}
CT=vendor/ai-video-editor/plugins/creator-teardown/skills/creator-teardown/scripts
P=~/.ai-video-editor/venv/bin/python; S=.claude/skills/dan-niche-research/scripts
slug=$(echo "$h" | tr 'A-Z' 'a-z' | sed 's/^@//')
avail=$(df -k . | tail -1 | awk '{print $4}')
if [ "$avail" -lt 300000 ]; then echo "SKIP $h: under 300 MB free"; exit 3; fi
[ -f creator-teardowns/$slug/videos.json ] || python3 $CT/fetch.py list $h --platform $plat --limit 40 >/dev/null 2>&1
python3 $CT/run.py $CT/visual.py download $h --top $top --control $ctl 2>&1 | tail -2
if grep -rqs "429" creator-teardowns/$slug/*.log 2>/dev/null; then echo "429 seen, stopping"; exit 4; fi
python3 $CT/fetch.py transcribe $h --top $top --control $ctl 2>&1 | tail -1
python3 $CT/metrics.py $h 2>&1 | tail -1
python3 $CT/run.py $CT/visual.py measure $h 2>&1 | tail -1
python3 $CT/run.py $CT/look.py measure $h 2>&1 | tail -1
python3 $CT/run.py $CT/gemini.py look $h 2>&1 | tail -1
python3 $CT/run.py $CT/graphics.py measure $h 2>&1 | tail -1
python3 $CT/run.py $CT/sound.py measure $h 2>&1 | tail -1
$P $S/soundtrack.py measure $h 2>&1 | tail -1
$P $S/transitions.py measure $h 2>&1 | tail -1
python3 $CT/run.py $CT/gemini.py kinds $h 2>&1 | tail -1
python3 $CT/run.py $CT/report.py build $h 2>&1 | tail -1
rm -f creator-teardowns/$slug/video/*.mp4
echo "DONE $h  free: $(df -h . | tail -1 | awk '{print $4}')"
