#!/usr/bin/env bash
# ffmpeg shim for Dan Autopilot render bundles (deploy/CONTRACTS.md "Encoder switch").
# render.sh installs this as $B/bin/ffmpeg and $HOME/.local/bin/ffmpeg, so every encode inside the copied edit scripts
# (which call ~/.local/bin/ffmpeg or plain ffmpeg with "-c:v libx264 -crf N -preset P") follows $DAN_VENC:
#   DAN_VENC unset / libx264  -> the command runs unchanged (Mac behaviour)
#   DAN_VENC=h264_nvenc       -> -c:v libx264 becomes -c:v h264_nvenc -preset p5 -tune hq -rc vbr -cq <crf+1> -b:v 0;
#                                x264-only flags (-preset, -crf, -tune, -x264-params, -x264opts) are dropped;
#                                -maxrate/-bufsize/-profile:v/-level/-g/-pix_fmt are kept (Shorts stay level 4.2, 14M cap)
# Also drops "-hwaccel videotoolbox" (Mac only) when not on macOS. The real binary is $DAN_FFMPEG_REAL.
set -uo pipefail
REAL="${DAN_FFMPEG_REAL:-}"
if [[ -z "$REAL" || ! -x "$REAL" ]]; then
  for c in /usr/bin/ffmpeg /usr/local/bin/ffmpeg /opt/ffmpeg/bin/ffmpeg; do [[ -x "$c" ]] && REAL="$c" && break; done
fi
[[ -z "$REAL" ]] && { echo "ffmpeg_shim: no real ffmpeg (set DAN_FFMPEG_REAL)" >&2; exit 127; }

args=("$@"); out=(); x264=0; mac=0
[[ "$(uname -s)" == "Darwin" ]] && mac=1
for a in "${args[@]}"; do [[ "$a" == "libx264" ]] && x264=1; done
VENC="${DAN_VENC:-libx264}"
i=0; n=${#args[@]}; preset_done=0
while (( i < n )); do
  a="${args[$i]}"; nx="${args[$((i+1))]:-}"
  if [[ "$a" == "-hwaccel" && "$nx" == "videotoolbox" && $mac -eq 0 ]]; then i=$((i+2)); continue; fi
  if [[ $x264 -eq 1 && "$VENC" != "libx264" ]]; then
    case "$a" in
      -c:v|-vcodec|-codec:v)
        if [[ "$nx" == "libx264" ]]; then
          out+=("$a" "$VENC")
          if [[ "$VENC" == *nvenc* && $preset_done -eq 0 ]]; then out+=(-preset p5 -tune hq -rc vbr -b:v 0); preset_done=1; fi
          i=$((i+2)); continue
        fi ;;
      -preset|-tune|-x264-params|-x264opts) i=$((i+2)); continue ;;
      -crf)
        if [[ "$VENC" == *nvenc* ]]; then out+=(-cq "$(( ${nx%.*} + 1 ))"); else out+=(-q:v "$nx"); fi
        i=$((i+2)); continue ;;
    esac
  fi
  out+=("$a"); i=$((i+1))
done
exec "$REAL" "${out[@]}"
