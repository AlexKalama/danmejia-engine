"""r5: R4 master video = [pre + chunks < k] [chunk k] [chunks > k + end]. Cut R4 at the old chunk-k bounds (chunk starts are IDR frames),
put the new chunk k between, mux the new mix -> FINAL_4K.mp4. Frame counts asserted at every step."""
import json, os, subprocess, sys, proj
FF, FP = proj.ffmpeg, proj.ffprobe; A = "full/asm/"; k = int(sys.argv[1])
def run(*a): subprocess.run([FF, "-v", "error", "-y", *map(str, a)], check=True)
def frames(p): return int(subprocess.run([FP, "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().split(",")[0])
TL = json.load(open("full/timeline.json")); PREF = TL["NH"] + TL["NW"] + TL["NT"]
O = json.load(open("full/bak_round4_out/chunks.json"))
R4 = "/Users/aktorking/Downloads/danmejia-engine/out/2026-11-25/pending/TEMPLE-OF-TRUTH-R4/HOW TO STOP RUNNING FROM ANXIETY - Temple of Truth R4 (4K).mp4"
f1, f2 = PREF + O[k][0], PREF + O[k][1]; NR4 = frames(R4); print("R4", NR4, "cut at", f1, f2)
run("-i", R4, "-map", "0:v", "-c", "copy", "-f", "segment", "-segment_frames", f"{f1},{f2}", "-reset_timestamps", "1", A + "r5_part%d.mp4")
n0, n1, n2 = frames(A + "r5_part0.mp4"), frames(A + "r5_part1.mp4"), frames(A + "r5_part2.mp4"); print("parts", n0, n1, n2)
assert (n0, n1, n2) == (f1, f2 - f1, NR4 - f2), "R4 did not split on the chunk bounds"
os.remove(A + "r5_part1.mp4"); nk = frames(A + f"body_{k:02d}.mp4")
open(A + "r5_all.txt", "w").write("".join(f"file '{os.path.abspath(A + p)}'\n" for p in ["r5_part0.mp4", f"body_{k:02d}.mp4", "r5_part2.mp4"]))
if os.path.exists(A + "FINAL_4K.mp4"): os.remove(A + "FINAL_4K.mp4")        # the R4 name only; its delivered hard link stays
if os.path.exists(A + "PREVIEW_1080p.mp4"): os.remove(A + "PREVIEW_1080p.mp4")
run("-f", "concat", "-safe", "0", "-i", A + "r5_all.txt", "-i", "full/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
    "-shortest", "-movflags", "+faststart", A + "FINAL_4K.mp4")
N = TL["NH"] + TL["NW"] + TL["NT"] + TL["NB"] + TL["NE"]; n = frames(A + "FINAL_4K.mp4"); print("final frames", n, "/", N, "(chunk", nk, ")")
assert n == N == n0 + nk + n2
print("final ok")
