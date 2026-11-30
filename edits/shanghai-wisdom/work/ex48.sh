set -e
R="/Users/aktorking/Documents/DAN FREE MIND HUB/CLAUDE EDIT RAW FILES/Shanghai Wisdom - Yuyuan Garden and The Bund/RAW 360 insv"
for f in "$R"/*.insv; do n=$(basename "$f" | cut -c1-2); [ -f audio48/$n.wav ] || ~/.local/bin/ffmpeg -nostdin -loglevel error -i "$f" -map 0:a:0 -c:a pcm_s24le audio48/$n.wav; done
echo EX-DONE
