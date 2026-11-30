#!/bin/zsh
# New masterpiece project from the Shanghai template.
# usage: new_project.sh <name> <raw_insv_dir> <flowstate_export_mp4> [--root DIR] [--force]
#   creates <root>/edits/<name>/work/ (root = this engine, or DIR), copies scripts/template, writes project.json,
#   makes the folders the pipeline expects and an empty <root>/edits/<name>/broll/manifest.json.
set -e
SK="$(cd "$(dirname "$0")" && pwd)"; TPL="$SK/template"
ROOT="$(cd "$SK/../../../.." && pwd)"          # scripts -> dan-masterpiece-edit -> skills -> .claude -> engine root
FORCE=0; ARGS=()
while [ $# -gt 0 ]; do
  case "$1" in
    --root) ROOT="$2"; shift 2;;
    --force) FORCE=1; shift;;
    -h|--help) sed -n 2,5p "$0"; exit 0;;
    *) ARGS+=("$1"); shift;;
  esac
done
[ ${#ARGS[@]} -eq 3 ] || { sed -n 2,5p "$0"; exit 2; }
NAME="${ARGS[1]}"; RAW="${ARGS[2]}"; EXP="${ARGS[3]}"
[[ "$NAME" =~ ^[a-z0-9][a-z0-9-]*$ ]] || { echo "name must be lowercase letters, digits and dashes (e.g. bali-temples)"; exit 2; }
mkdir -p "$ROOT"; ROOT="$(cd "$ROOT" && pwd)"
PROJ="$ROOT/edits/$NAME"; W="$PROJ/work"
if [ -f "$W/proj.py" ] && [ $FORCE -eq 0 ]; then echo "$W already holds a project (use --force to re-copy the scripts; project.json is kept)"; exit 1; fi
[ -d "$RAW" ] || echo "WARN raw folder not found yet: $RAW"
[ -f "$EXP" ] || echo "WARN FlowState export not found yet: $EXP"

mkdir -p "$W"
rsync -a --exclude __pycache__ --exclude assets "$TPL/" "$W/"
for d in audio audio48 ref8k clean clean2 tx2 tx_local sample full full/qa full/shots full/asm full/gfx full/mg2 full/mg2/qa hook2 hook2/shots hook2/mg; do mkdir -p "$W/$d"; done
cp -n "$TPL/assets/mesh_bg.png" "$TPL/assets/card_mask.png" "$W/full/mg2/" 2>/dev/null || true      # foreshadow card (reframe.render_card)
mkdir -p "$PROJ/broll"; [ -f "$PROJ/broll/manifest.json" ] || echo "[]" > "$PROJ/broll/manifest.json"
chmod +x "$W"/*.sh

if [ ! -f "$W/project.json" ]; then
python3 - "$W" "$NAME" "$RAW" "$EXP" "$ROOT" "$TPL" <<'PY'
import json, os, sys, datetime, subprocess
w, name, raw, exp, root, tpl = sys.argv[1:]
# the template's defaults (the template folder has no project.json, so these are the shared asset paths of this machine)
cfg = json.loads(subprocess.run([sys.executable, os.path.join(tpl, "proj.py"), "--json"], capture_output=True, text=True, check=True).stdout)
ab = lambda p: os.path.abspath(os.path.expanduser(p))
cfg.update(name=name, work=".", raw_dir=ab(raw), export_360=ab(exp), ref8k_dir="ref8k",
           broll_manifest="../broll/manifest.json", sfx_paths="lib/sfx_paths.json", cinematic_tools="lib",
           deliver_dir=os.path.join(root, "out", datetime.date.today().isoformat(), "pending", name.upper()),
           deliver_title=name.replace("-", " ").title())
json.dump(cfg, open(os.path.join(w, "project.json"), "w"), indent=1)
PY
fi

cat <<EOF
New project: $W
  project.json   edit any path there (relative paths are relative to the work folder)
  broll/         $PROJ/broll/manifest.json starts empty: add stock B-roll as {key, file, fps, usable_window_s}

Next steps (cd $W; eval "\$(python3 proj.py --sh)"; P=\$PJ_PYTHON):
  0. python3 $SK/doctor.py $W/project.json
  1. intake:    ./ex48.sh && ./prep_audio.sh && \$P align_export.py      (check every corr ~1.0 in export_offsets.json)
  2. words:     \$P tx2.py 01 02 ...      (edit the PROMPT first)
  3. voice:     \$P clean.py 01 02 ... && \$P dereverb_clips.py 01 02 ...  (edit DAY/HARD, RT/DRY first)
  4. face:      \$P track_all.py 5
  5. edit:      write full_edl.py (paper edit), full_plan.py (cutaways + beats), full_hook.py (hook), mg2_build.py beats,
                full_audio.py BED/hook song, full_caps.py fixes, full_assemble.py title: every '# PROJECT:' line
  6. build:     ./finish_full.sh > full/finish_full.log 2>&1
  7. review rounds: copy finish_v2j.sh to finish_<round>.sh and rebuild only what changed
Pipeline table: $SK/README.md
EOF
