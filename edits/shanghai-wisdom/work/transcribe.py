import json, os, sys
from faster_whisper import WhisperModel
P='/Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work'
m=WhisperModel("small.en",device="cpu",compute_type="int8")
for f in sorted(os.listdir(P+'/audio')):
    n=f[:2]; out=f'{P}/transcripts/{n}.json'
    if os.path.exists(out): continue
    segs,_=m.transcribe(f'{P}/audio/{f}',word_timestamps=True,vad_filter=True)
    rows=[{"s":s.start,"e":s.end,"t":s.text.strip(),"w":[[w.start,w.end,w.word] for w in s.words]} for s in segs]
    json.dump(rows,open(out,'w'))
    open(f'{P}/transcripts/{n}.txt','w').write('\n'.join(f"[{r['s']:6.1f}-{r['e']:6.1f}] {r['t']}" for r in rows))
    print('done',n,len(rows),flush=True)
print('ALL DONE')
