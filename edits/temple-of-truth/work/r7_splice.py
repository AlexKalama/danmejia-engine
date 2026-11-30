"""r7: new hook only. FINAL = new full/asm/hook.mp4 + the R6 master from its old hook end (frame 314, an IDR: welcome clip start), stream copy,
+ the new mix. R6's delivered file is only read. Frame counts asserted."""
import json, os, subprocess, proj
FF, FP = proj.ffmpeg, proj.ffprobe; A = "full/asm/"
def frames(p): return int(subprocess.run([FP, "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().split(",")[0])
R6 = "/Users/aktorking/Downloads/danmejia-engine/out/2026-11-26/pending/TEMPLE-OF-TRUTH-R6/HOW TO STOP RUNNING FROM ANXIETY - Temple of Truth R6 (4K).mp4"
OLD = json.load(open("full/bak_r7_in/timeline.json")); TL = json.load(open("full/timeline.json"))
n6, nh = frames(R6), frames(A + "hook.mp4"); assert nh == TL["NH"], (nh, TL["NH"])
open(A + "r7_all.txt", "w").write(f"file '{os.path.abspath(A + 'hook.mp4')}'\nfile '{R6}'\ninpoint {OLD['NH'] / 30:.6f}\n")
out = A + "FINAL_4K_r7.mp4"
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", A + "r7_all.txt", "-i", "full/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out], check=True)
N = TL["NH"] + TL["NW"] + TL["NT"] + TL["NB"] + TL["NE"]; n = frames(out); print("final frames", n, "/", N, "(R6", n6, "hook", nh, ")")
assert n == N == nh + n6 - OLD["NH"]
if os.path.exists(A + "FINAL_4K.mp4"): os.remove(A + "FINAL_4K.mp4")       # the R6 name only; its delivered hard link stays
os.replace(out, A + "FINAL_4K.mp4"); print("final ok")
