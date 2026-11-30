#!/usr/bin/env bash
# Stage the build-only files that live outside library/ into deploy/runpod/build-assets/ (~2 GB: BiRefNet + the HUB
# subset bundles use). Read-only on edits/, the HUB and ~/.ai-video-editor: it copies (APFS clone, no extra disk on the Mac).
#   bash deploy/runpod/stage_assets.sh
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"; OUT="$ROOT/deploy/runpod/build-assets"
E="$ROOT/edits/lumpi-river"
cp_() { mkdir -p "$(dirname "$2")"; [[ -e "$2" ]] && return 0; cp -cR "$1" "$2" 2>/dev/null || cp -R "$1" "$2"; }
need() { [[ -e "$1" ]] || { echo "missing $1"; exit 1; }; }
need "$E/models/birefnet-portrait.onnx"; need "$E/mg/tex"; need "$E/mg/chaos/tex"; need "$HOME/.ai-video-editor/models/yunet.onnx"
cp_ "$E/models/birefnet-portrait.onnx" "$OUT/models/birefnet-portrait.onnx"
cp_ "$E/mg/tex"                        "$OUT/edits/lumpi-river/mg/tex"
cp_ "$E/mg/chaos/tex"                  "$OUT/edits/lumpi-river/mg/chaos/tex"
[[ -f "$E/sfx_paths.json" ]] && cp_ "$E/sfx_paths.json" "$OUT/edits/lumpi-river/sfx_paths.json"
cp_ "$HOME/.ai-video-editor/models/yunet.onnx" "$OUT/home-models/yunet.onnx"
# the HUB folders bundles reference as /assets/hub/... (music beds, SFX packs, intros/end screens/Shorts outro, ALL BROLLS)
HUB="${DAN_HUB:-$HOME/Documents/DAN FREE MIND HUB}"
for d in "DAN SOUNDTRAX" "DAN SFX" "VIRAL SFX PACK" "ALL BROLLS"; do need "$HUB/$d"; cp_ "$HUB/$d" "$OUT/hub/$d"; done
mkdir -p "$OUT/hub/DAN ESSENTIALS"                       # small files only: not the 2.6 GB of finished edits kept there
find "$HUB/DAN ESSENTIALS" -maxdepth 1 -type f -size -40M ! -name ".DS_Store" -print0 |
  while IFS= read -r -d '' f; do cp_ "$f" "$OUT/hub/DAN ESSENTIALS/$(basename "$f")"; done
du -sh "$OUT"/*
