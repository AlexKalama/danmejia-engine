"""usage: python tools/cut_energy_check.py edits/great-wall-N  -> cuts that land INSIDE speech (cut-point energy high vs speech level): those make the audible 'glitch' (a clipped phoneme or splice mid-sound)"""
import subprocess, sys, json, numpy as np
from pathlib import Path
d = Path(sys.argv[1]); SR = 16000
raw = subprocess.run([str(Path.home() / '.local/bin/ffmpeg'), '-v', 'error', '-i', str(d / 'voice.wav'), '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768; w = int(SR * .01); n = len(x) // w
e = np.sqrt((x[:n * w].reshape(n, w) ** 2).mean(1) + 1e-12); sp = np.percentile(e, 85)
c = json.load(open(d / 'cut.json'))
bad = []
for s in c['spans'][1:]:
    i = int(round(s['t0'] * 100)); pre = e[max(i - 3, 0):i].max(); post = e[i:i + 3].max()      # 30 ms either side of the join
    first = e[i:i + 8]                                                                              # does the new span START in silence (onset after) or mid-sound?
    if pre > .30 * sp or post > .30 * sp: bad.append((round(s['t0'], 2), 'before %.2f after %.2f of speech level' % (pre / sp, post / sp)))
print(d.name, len(c['spans']) - 1, 'cuts;', len(bad), 'land inside speech:'); [print('  ', b) for b in bad]
