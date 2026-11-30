#!/bin/zsh
cd /Users/aktorking/Downloads/danmejia-engine/edits/temple-of-truth/work
P=~/.ai-video-editor/venv/bin/python
for n in 1 2 3 4 5 6 8 10 11 14 16; do
  $P shorts/tb.py $n shots > /dev/null 2>&1
  python3 - $n <<'P2'
import json,sys
n=sys.argv[1]; strip=lambda L:[{k:v for k,v in x.items() if k!='file_out'} for x in L]
a=strip(json.load(open(f'shorts/s{n}/shots_r1.json'))); b=strip(json.load(open(f'shorts/s{n}/shots.json')))
print(f'S{n}', 'SAME' if a==b else f'CHANGED ({len(a)} -> {len(b)} shots)', flush=True)
P2
done
echo DIFF-DONE
