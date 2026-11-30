"""EDL -> picture shots (360 reframes + Storyblocks B-roll), each a frame-exact 3840x2160 29.97 clip in sample/shots/."""
import json, os
FPS = 30000 / 1001
FOV = {"WIDE": 104, "MEDIUM": 88, "MEDIUM+": 81, "CLOSE+": 80, "CLOSE": 74}
def head(f): return .36 + (104 - f) / (104 - 74) * .04      # 104 -> .36, 74 -> .40
E = json.load(open("sample/edl.json"))["segs"]; BR = {m["key"]: m for m in json.load(open("../broll/manifest.json"))}
os.makedirs("sample/shots", exist_ok=True)
shots = []
def add(pic, clip, a, n, t0):
    if n <= 0: return
    if pic[0] == "same":
        p = shots[-1]; p["n"] += n; return
    sh = dict(t0=round(t0, 4), n=n, clip=clip, a=a)
    if pic[0] == "dan":
        f0, f1 = FOV[pic[1]], FOV[pic[2]]; sh.update(mode="dan", fov0=f0, fov1=f1, head0=head(f0), head1=head(f1), ease=(0.05, 1.0))
        if len(pic) > 3: sh.update(pic[3])
    elif pic[0] == "reveal":
        sh.update(mode="dan", fov0=100, fov1=96, head0=.36, head1=.36, dyaw0=pic[1], dyaw1=0, ease=(0.0, 0.85))
    elif pic[0] == "scen":
        sh.update(mode="fixed", yaw0=pic[1], yaw1=pic[2], pitch=2.0, fov0=pic[3], fov1=pic[3] - 4, ease=(0, 1))
    elif pic[0] == "broll":
        m = BR[pic[1]]; sh.update(mode="broll", src=m["file"], ss=pic[2], src_fps=m["fps"])
        if pic[1] == "pudong_skyline_day": sh["grade"] = ",eq=contrast=1.12:gamma=0.95:saturation=1.08,colorbalance=gm=-0.05:gh=-0.03:bh=0.02"
    shots.append(sh)
for sg in E:
    if "split" in sg:
        ts, pic2 = sg["split"]; n1 = int(round((ts - sg["a"]) * FPS))
        add(sg["pic"], sg["clip"], sg["a"], n1, sg["t0"]); add(pic2, sg["clip"], sg["a"] + n1 / FPS, sg["n"] - n1, sg["t0"] + n1 / FPS)
    else: add(sg["pic"], sg["clip"], sg["a"], sg["n"], sg["t0"])
# a 'same' shot keeps running on its own clock: its raw time continues from where it began (B-roll style)
for i, sh in enumerate(shots): sh["file"] = f"sample/shots/{i:02d}.mp4"
json.dump(shots, open("sample/shots.json", "w"), indent=1)
for i, sh in enumerate(shots): print(i, sh["mode"], sh["clip"], round(sh["a"], 2), sh["n"], round(sh["n"] / FPS, 2), sh.get("fov0"), sh.get("fov1"))
print("frames", sum(s["n"] for s in shots))
