import json, os, sys
from faster_whisper import WhisperModel
P='/Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work'
m=WhisperModel("large-v3",device="cpu",compute_type="int8",cpu_threads=6)
PROMPT=("Dan Mejia, a travel and meditation creator, walks through Shanghai, China: the Bund, Huangpu River, Pudong, "
        "the Bund Sightseeing Tunnel, the Oriental Pearl Tower, Yuyuan Garden, Waibaidu Bridge. Apps: Alipay, DiDi, Amap, Meituan, Uber, Grab. "
        "Um, uh, you know, like, yeah. Chongqing, Miami, Dallas, yuan.")
for n in sys.argv[1:]:
    out=f'{P}/tx2/{n}.json'
    if os.path.exists(out): continue
    segs,_=m.transcribe(f'{P}/audio/{n}.wav',word_timestamps=True,vad_filter=False,language="en",beam_size=5,
                        condition_on_previous_text=False,initial_prompt=PROMPT)
    rows=[{"s":s.start,"e":s.end,"t":s.text.strip(),"w":[[w.start,w.end,w.word,round(w.probability,3)] for w in s.words]} for s in segs]
    json.dump(rows,open(out,'w'))
    open(f'{P}/tx2/{n}.txt','w').write('\n'.join(f"[{r['s']:6.1f}-{r['e']:6.1f}] {r['t']}" for r in rows))
    print('done',n,flush=True)
print('ALL DONE')
