"""Point a dan-text tier plan's hook (and optionally its big caps words) at exact spoken words.

Usage: python3 tools/set_hook.py <edit_dir> "<hook phrase>" [--big word1,word2] [--front]
The phrase must be spoken in the clip; the hook takes its first occurrence. Each big word takes its first
occurrence after the hook, at least 6 s apart and clear of the last 1.2 s.
"""
import json, re, sys
from pathlib import Path

edit = Path(sys.argv[1]); phrase = sys.argv[2]
big = sys.argv[sys.argv.index("--big") + 1].split(",") if "--big" in sys.argv else None
front = "--front" in sys.argv  # big words in front of the speaker (always legible)
p = edit / "dan-text/tierplan.json"
plan = json.loads(p.read_text())
words = plan["words"]
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())
seq = [norm(w) for w in phrase.split()]
tok = [norm(w["text"]) for w in words]
hit = next((i for i in range(len(tok) - len(seq) + 1) if tok[i:i + len(seq)] == seq), None)
if hit is None:
    sys.exit(f"hook phrase not found in {edit.name}: {phrase!r}")
spans = [s for s in plan["spans"] if s["tier"] != "hook"]
spans.insert(0, {"tier": "hook", "from": hit, "to": hit + len(seq) - 1, "yellow": []})
if big is not None:
    spans = [s for s in spans if s["tier"] != "big"]
    hook_end = words[hit + len(seq) - 1]["end"]; last = hook_end; dur = plan["duration"]
    for b in big:
        i = next((k for k, w in enumerate(words) if norm(w["text"]) == norm(b) and w["start"] > last + 6
                  and w["end"] < dur - 1.2), None)
        if i is None:
            print(f"  big word not placed: {b}"); continue
        spans.append({"tier": "big", "from": i, "to": i, "behind": not front}); last = words[i]["start"]
plan["spans"] = spans
p.write_text(json.dumps(plan, indent=1))
print(f"{edit.name}: hook @{words[hit]['start']:.2f}s = {' '.join(w['text'] for w in words[hit:hit + len(seq)])};",
      "big:", [words[s["from"]]["text"] for s in spans if s["tier"] == "big"])
