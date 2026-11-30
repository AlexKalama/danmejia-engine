#!/usr/bin/env bash
# Sample render bundle: burn one .ass caption onto a 10 s clip, write video + thumb + qa.
# Runs in the job folder. Env from the worker: DAN_VENC, DAN_TOOLS, DAN_ASSETS (see deploy/runpod/handler.py).
set -euo pipefail
mkdir -p out
VENC=$(python3 "$DAN_TOOLS/venc.py" args final --fps 30)   # libx264 on the Mac, h264_nvenc on the 5090
echo "encoder: $VENC"

echo "::stage captions+encode"
ffmpeg -v error -y -i in/original.mp4 -t 10 \
  -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,ass=captions.ass:fontsdir=$DAN_ASSETS/fonts" \
  $VENC -c:a aac -b:a 192k -ar 48000 -movflags +faststart out/video.mp4

echo "::stage thumb"
ffmpeg -v error -y -ss 1.5 -i out/video.mp4 -frames:v 1 -q:v 3 out/thumb.jpg

echo "::stage qa"
ffprobe -v error -show_entries stream=codec_name,profile,level,width,height,r_frame_rate,pix_fmt,bit_rate \
  -show_entries format=duration,bit_rate -of json out/video.mp4 > out/probe.json
python3 - <<'PY'
import json
p = json.load(open("out/probe.json")); v = next(s for s in p["streams"] if "width" in s)
dur = float(p["format"]["duration"]); mbps = int(v.get("bit_rate") or p["format"]["bit_rate"]) / 1e6  # video stream
checks = {"h264": v["codec_name"] == "h264", "1080x1920": (v["width"], v["height"]) == (1080, 1920),
          "30fps": v["r_frame_rate"] == "30/1", "yuv420p": v["pix_fmt"] == "yuv420p",
          "level<=4.2": int(v.get("level", 99)) <= 42, "bitrate<=14M(+vbv)": mbps <= 14.0 * 1.1, "duration~10s": abs(dur - 10) < 0.2}
json.dump({"ok": all(checks.values()), "checks": checks, "duration_s": dur, "mbps": round(mbps, 2), "video": v},
          open("out/qa.json", "w"), indent=1)
print("qa", "PASS" if all(checks.values()) else "FAIL", {k: x for k, x in checks.items() if not x})
PY
