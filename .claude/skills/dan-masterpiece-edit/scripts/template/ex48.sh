# 48 kHz 24-bit stereo voice of every clip -> audio48/NN.wav (both mics of the Insta360, untouched)
# PROJECT: the .insv files must be renamed NN_<anything>.insv (01, 02, ... in shooting order = the order of the FlowState export)
set -e
cd "$(dirname "$0")"; eval "$(python3 proj.py --sh)"
mkdir -p audio48
R="$PJ_RAW_DIR"
for f in "$R"/*.insv; do n=$(basename "$f" | cut -c1-2); [ -f audio48/$n.wav ] || "$PJ_FFMPEG" -nostdin -loglevel error -i "$f" -map 0:a:0 -c:a pcm_s24le audio48/$n.wav; done
echo EX-DONE
