"""Run track.py over the whole FlowState export in parallel windows and merge -> track_all.json (what reframe.py reads).
Shanghai ran 5 windows of 280 s by hand (track_0..4.json) and concatenated them; this does the same.
usage: track_all.py [workers=5]"""
import json, os, subprocess, sys, proj
N = int(sys.argv[1]) if len(sys.argv) > 1 else 5
dur = float(subprocess.run([proj.ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", proj.export_360], capture_output=True, text=True).stdout)
step = (int(dur / N / 4) + 1) * 4.0                     # window edges on the 4 fps grid
wins = [(i * step, min((i + 1) * step, dur), str(i)) for i in range(N) if i * step < dur]
ps = [subprocess.Popen([sys.executable, "track.py", f"{a:.2f}", f"{b:.2f}", tag], stdout=open(f"track_{tag}.log", "w"), stderr=subprocess.STDOUT) for a, b, tag in wins]
for p in ps: p.wait()
bad = [w for w, p in zip(wins, ps) if p.returncode]
if bad: sys.exit(f"track windows failed: {bad} (see track_<n>.log)")
out = [r for _, _, tag in wins for r in json.load(open(f"track_{tag}.json"))]
json.dump(out, open("track_all.json", "w")); hit = sum(1 for r in out if r[1] is not None)
print("track_all", len(out), "samples,", round(100 * hit / max(len(out), 1)), "% with a face")
