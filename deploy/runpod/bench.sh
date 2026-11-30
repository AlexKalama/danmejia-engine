#!/usr/bin/env bash
# Speed table for the GPU worker: one real Short and one 4K long-form encode, seconds per stage.
#
#   bash deploy/runpod/bench.sh [source.mp4]          run here (Mac: libx264) or on any box with the image
#   as a render bundle on the RunPod endpoint         (README "First step: the 5090 benchmark"):
#       bundle = this file as bench.sh + deploy/runpod/sample/bundle/captions.ass, entry "bench.sh",
#       input in/original.mp4 = a real Dan source, output out/bench.json
#
# Env: BENCH_SECONDS (default 60) length of the Short and of the 4K encode; DAN_VENC as usual.
# Stages: short_prep (decode+reframe 9:16, inter quality), short_final (captions + final encode, level 4.2/14M),
# short_thumb, long_4k_encode (3840x2160 master), transcribe (faster-whisper on the Short's audio), and when
# DAN_VENC=h264_nvenc also short_final_x264 (same encode on the CPU) + VMAF of both, to tune DAN_NVENC_CQ_OFFSET.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOLS="${DAN_TOOLS:-$(cd "$HERE/../.." 2>/dev/null && pwd)/tools}"
[[ -f "$TOOLS/venc.py" ]] || TOOLS=/opt/dan-engine/tools
VENC_PY="$TOOLS/venc.py"
SEC="${BENCH_SECONDS:-60}"
SRC="${1:-in/original.mp4}"
CAPS="captions.ass"; [[ -f "$CAPS" ]] || CAPS="$HERE/sample/bundle/captions.ass"
OUT="${BENCH_OUT:-out}"; mkdir -p "$OUT"
T="$(mktemp -d "${TMPDIR:-/tmp}/dan-bench.XXXXXX")"; trap 'rm -rf "$T"' EXIT
ENC="$(python3 "$VENC_PY" which)"
FF=(ffmpeg -v error -y -hide_banner)
NV=()  # NVDEC decode on the GPU box
[[ "$ENC" == h264_nvenc ]] && NV=(-hwaccel cuda)

if [[ ! -f "$SRC" ]]; then
  echo "no source at $SRC: using a generated test pattern (not representative of real footage)"
  SRC="$T/gen.mp4"
  "${FF[@]}" -f lavfi -i "testsrc2=size=1920x1080:rate=30" -f lavfi -i "anoisesrc=d=$SEC:a=0.1" -t "$SEC" \
    -c:v libx264 -preset ultrafast -crf 16 -pix_fmt yuv420p -c:a aac "$SRC"
fi

# repeat the 10 s sample captions across the whole Short
python3 - "$CAPS" "$SEC" "$T/caps.ass" <<'PY'
import re, sys
src, sec, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
head, ev = open(src).read().split("[Events]")
lines = [l for l in ev.splitlines() if l.startswith("Dialogue:")]
fmt = "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"
ts = lambda s: "%d:%02d:%05.2f" % (s // 3600, s % 3600 // 60, s % 60)
sec_of = lambda t: (lambda h, m, s: int(h) * 3600 + int(m) * 60 + float(s))(*t.split(":"))
res, k = [], 0
while k * 10 < sec:
    for l in lines:
        p = l.split(",", 9); a, b = sec_of(p[1]) + 10 * k, sec_of(p[2]) + 10 * k
        if a < sec: p[1], p[2] = ts(a), ts(min(b, sec)); res.append(",".join(p))
    k += 1
open(out, "w").write(head + "[Events]\n" + fmt + "\n" + "\n".join(res) + "\n")
PY

declare -a NAMES=() SECS=()
stage() {  # stage <name> <cmd...>
  local name="$1"; shift; echo "::stage $name"
  local t0; t0=$(python3 -c 'import time;print(time.time())')
  "$@"
  local dt; dt=$(python3 -c "import time;print(round(time.time()-$t0,2))")
  NAMES+=("$name"); SECS+=("$dt"); echo "  $name: $dt s"
}
FONTS="${DAN_ASSETS:-$(cd "$TOOLS/.." && pwd)/library}/fonts"
[[ -d "$FONTS" ]] || FONTS=/assets/fonts

stage short_prep "${FF[@]}" ${NV[@]+"${NV[@]}"} -i "$SRC" -t "$SEC" \
  -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30" \
  $(python3 "$VENC_PY" args inter) -c:a aac -b:a 192k -ar 48000 "$T/prep.mp4"
stage short_final "${FF[@]}" -i "$T/prep.mp4" -vf "ass=$T/caps.ass:fontsdir=$FONTS" \
  $(python3 "$VENC_PY" args final --fps 30) -c:a aac -b:a 192k -movflags +faststart "$OUT/short.mp4"
stage short_thumb "${FF[@]}" -ss 1.5 -i "$OUT/short.mp4" -frames:v 1 -q:v 3 "$OUT/short_thumb.jpg"
stage long_4k_encode "${FF[@]}" ${NV[@]+"${NV[@]}"} -i "$SRC" -t "$SEC" -vf "scale=3840:2160:flags=lanczos,fps=30,format=yuv420p" \
  $(python3 "$VENC_PY" args master) -c:a aac -b:a 256k -movflags +faststart "$T/long4k.mp4"
if python3 -c "import faster_whisper" 2>/dev/null; then
  stage transcribe python3 - "$T/prep.mp4" "$OUT/short_transcript.json" <<'PY'
import json, os, subprocess, sys
from faster_whisper import WhisperModel
import ctranslate2
cuda = ctranslate2.get_cuda_device_count() > 0
d = os.environ.get("DAN_WHISPER_DIR", "/models/faster-whisper-large-v3")
name = d if os.path.isdir(d) else os.environ.get("DAN_WHISPER_MODEL", "large-v3")
wav = sys.argv[1] + ".16k.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sys.argv[1], "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
m = WhisperModel(name, device="cuda" if cuda else "cpu", compute_type="float16" if cuda else "int8")
segs, info = m.transcribe(wav, word_timestamps=True, vad_filter=True)
json.dump([{"s": s.start, "e": s.end, "t": s.text} for s in segs], open(sys.argv[2], "w"))
print("  whisper", name, "cuda" if cuda else "cpu")
PY
fi

VMAF=()
if [[ "$ENC" == h264_nvenc ]]; then
  stage short_final_x264 env DAN_VENC=libx264 "${FF[@]}" -i "$T/prep.mp4" -vf "ass=$T/caps.ass:fontsdir=$FONTS" \
    $(DAN_VENC=libx264 python3 "$VENC_PY" args final --fps 30) -an "$T/short_x264.mp4"
  "${FF[@]}" -i "$T/prep.mp4" -vf "ass=$T/caps.ass:fontsdir=$FONTS" -c:v ffv1 -an "$T/ref.mkv"
  for f in "$OUT/short.mp4" "$T/short_x264.mp4"; do
    v=$(ffmpeg -hide_banner -i "$f" -i "$T/ref.mkv" -lavfi "[0:v][1:v]libvmaf=n_threads=16" -f null - 2>&1 | grep -oE "VMAF score: [0-9.]+" | grep -oE "[0-9.]+$" || echo "n/a")
    VMAF+=("$(basename "$f")=$v")
  done
fi

python3 - "$OUT/bench.json" "$ENC" "$SEC" "${#NAMES[@]}" "${NAMES[@]}" "${SECS[@]}" "${VMAF[@]+"${VMAF[@]}"}" <<'PY'
import json, platform, subprocess, sys
out, enc, sec, n = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
names, secs, vm = sys.argv[5:5 + n], [float(x) for x in sys.argv[5 + n:5 + 2 * n]], sys.argv[5 + 2 * n:]
gpu = subprocess.run(["bash", "-c", "nvidia-smi --query-gpu=name,driver_version --format=csv,noheader 2>/dev/null || sysctl -n machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
res = {"encoder": enc, "machine": gpu or platform.machine(), "seconds_of_video": sec,
       "stages": dict(zip(names, secs)), "x_realtime": {k: round(sec / v, 2) for k, v in zip(names, secs) if v},
       "vmaf_vs_lossless_ref": dict(x.split("=", 1) for x in vm)}
json.dump(res, open(out, "w"), indent=1)
print(f"\n| stage ({enc}, {gpu}) | seconds | x realtime |\n|---|---:|---:|")
for k, v in zip(names, secs):
    print(f"| {k} | {v} | {round(sec / v, 1) if v else '-'} |")
print(f"| total | {round(sum(secs), 2)} | |")
for x in vm:
    print("VMAF", x)
PY
