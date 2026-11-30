"""normalize.py: give every seg/ file identical stream tags (SAR 1:1, limited range, bt709) in place, then concat body.mp4.
Mixed tags made the 4K assembly stop mid-film (2026-11-19)."""
import json, subprocess, os
FF = os.path.expanduser("~/.local/bin/ffmpeg"); S = json.load(open("shots.json"))
BSF = "h264_metadata=sample_aspect_ratio=1/1:video_full_range_flag=0:colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1"
for s in S:
    f = f"seg/{s['id']}.mp4"; t = f"seg/_tmp.mp4"
    subprocess.run([FF, "-v", "error", "-y", "-i", f, "-c", "copy", "-bsf:v", BSF, t], check=True); os.replace(t, f)
open("seg/list.txt", "w").write("".join(f"file '{s['id']}.mp4'\n" for s in S))
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "seg/list.txt", "-c", "copy", "body.mp4"], check=True)
n = subprocess.run([os.path.expanduser("~/.local/bin/ffprobe"), "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", "body.mp4"], capture_output=True, text=True).stdout.strip()
print("normalized", len(S), "segments; body decodes", n, "frames, expected", S[-1]["f1"])
