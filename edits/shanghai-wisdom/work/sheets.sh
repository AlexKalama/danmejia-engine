#!/bin/bash
cd "/Users/aktorking/Documents/DAN FREE MIND HUB/CLAUDE EDIT RAW FILES/Shanghai Wisdom - Yuyuan Garden and The Bund/RAW 360 insv"
for f in *.insv; do
  n=${f:0:2}; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  args=(); flt=""; k=0
  for i in 0 1 2 3 4 5; do
    t=$(python3 -c "print(round($d*($i+0.5)/6,1))")
    ffmpeg -v error -y -ss $t -i "$f" -filter_complex "[0:v:0]scale=200:200[a];[0:v:1]scale=200:200[b];[a][b]hstack,drawtext=fontfile=/System/Library/Fonts/Supplemental/Arial.ttf:text='$n  ${t}s':x=6:y=6:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.6" -frames:v 1 /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/t_${n}_$i.png
  done
  ffmpeg -v error -y -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/t_${n}_0.png -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/t_${n}_1.png -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/t_${n}_2.png -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/t_${n}_3.png -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/t_${n}_4.png -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/t_${n}_5.png -filter_complex "hstack=6" /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/row_$n.png
  echo row $n
done
ffmpeg -v error -y -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/row_01.png -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/row_02.png -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/row_03.png -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/row_04.png -filter_complex vstack=4 /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/day1.png
ffmpeg -v error -y -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/row_05.png -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/row_06.png -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/row_07.png -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/row_08.png -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/row_09.png -filter_complex vstack=5 /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/day2a.png
ffmpeg -v error -y -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/row_10.png -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/row_11.png -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/row_12.png -i /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/row_13.png -filter_complex vstack=4 /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/sheets/day2b.png
echo SHEETS DONE
