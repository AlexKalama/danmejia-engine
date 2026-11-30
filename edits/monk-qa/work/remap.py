"""remap.py nN : after a re-cut, move every output time in nN/plan.py (SHOTS, SFX, HIDE, GFX t0/t1, GIANT end, BAM_T) from the old cut
(work/spans_v1.json) to the new one (spans.json): old output -> source -> new output. Writes plan.py (old kept as work/plan_v1.py)."""
import sys, re, json, shutil; sys.path.insert(0, "."); import mq
N = sys.argv[1]; S0 = json.load(open(f"{N}/work/spans_v1.json")); S1 = mq.spans(N)
def src(t):
    base = 0.0
    for a, b in S0:
        if t <= base + (b - a) + 1e-6: return a + t - base
        base += b - a
    return S0[-1][1] + (t - base)
end1 = sum(b - a for a, b in S1)
def new(t):
    if t <= 1e-6: return 0.0
    s = src(t); v = mq.o(S1, s)
    return round(min(v, end1), 2)
txt = open(f"{N}/plan.py").read(); shutil.copy(f"{N}/plan.py", f"{N}/work/plan_v1.py")
out = []
for line in txt.split("\n"):
    st = line.strip()
    if re.match(r"\(\s*[\d.]+\s*,\s*\"(clv|ire|broll|gfx)", st):
        line = re.sub(r"\(\s*([\d.]+)", lambda m: "(" + f"{new(float(m.group(1))):.2f}", line, count=1)
    elif st.startswith(("SFX", "(")) and ".wav" in line or ".mp3" in line:
        line = re.sub(r"\((\s*)([\d.]+)(\s*),(\s*\")", lambda m: f"({m.group(1)}{new(float(m.group(2))):.2f}{m.group(3)},{m.group(4)}", line)
    if st.startswith(("GFX", "HIDE", "GIANT", "BAM_T")):
        line = re.sub(r"(t0=|t1=|end=)([\d.]+)", lambda m: m.group(1) + f"{new(float(m.group(2))):.2f}", line)
        if st.startswith(("HIDE", "BAM_T")): line = re.sub(r"(?<![\w.])(\d+\.\d+)", lambda m: f"{new(float(m.group(1))):.2f}", line)
    out.append(line)
open(f"{N}/plan.py", "w").write("\n".join(out))
print(f"{N}: remapped; body {end1:.2f}s")
