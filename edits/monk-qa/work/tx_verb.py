"""verbatim pass: large-v3, no VAD, disfluency prompt, so stutters and fillers show up with word times"""
import sys, json
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
P = "Umm, so, so I, I was, uh, like, the the, you know, I mean, ehh, hmm. Yeah, um, it's, it's like..."
for n in sys.argv[1:]:
    t0 = json.load(open(f"{n}/cut.json"))["t0"]
    segs, _ = m.transcribe(f"{n}/src16.wav", language="en", word_timestamps=True, vad_filter=False, beam_size=5,
                           initial_prompt=P, condition_on_previous_text=False)
    W = []
    for s in segs:
        for w in s.words: W.append(dict(w=w.word.strip(), s=round(w.start + t0, 3), e=round(w.end + t0, 3), p=round(w.probability, 2)))
    json.dump(W, open(f"{n}/words_verb.json", "w"))
    print(n, len(W), "words", flush=True)
print("VERB-DONE")
