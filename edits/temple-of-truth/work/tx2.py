"""large-v3 word times for every clip (16 kHz mono audio/NN.wav from prep_audio.sh) -> tx2/NN.json [{s,e,t,w:[[s,e,word,p]]}] + tx2/NN.txt"""
import json, os, sys, proj
from faster_whisper import WhisperModel
P=proj.work; os.makedirs(P+'/tx2', exist_ok=True)
m=WhisperModel("large-v3",device="cpu",compute_type="int8",cpu_threads=6)
# PROJECT: the prompt names the places, apps, people and filler words of this video (Whisper spells them right when it has seen them)
PROMPT=("Dan Mejia, a former Buddhist monk and meditation creator, talks with his friend Ash at a temple in Thailand: "
        "the Temple of Truth. Anxiety, panic attacks, compassion for your inner child, the five truths, mindfulness, meditation, "
        "the mind, the ego, suffering, Buddha, Dhamma, monastery. Um, uh, you know, like, yeah, bro.")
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
