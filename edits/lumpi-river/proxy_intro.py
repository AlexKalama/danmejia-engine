import subprocess
R = "/Users/aktorking/Documents/DAN FREE MIND HUB/CLAUDE EDIT RAW FILES/IMG_5375 ✅.MOV"; FF = "/Users/aktorking/.local/bin/ffmpeg"
VF = "fps=30,scale=2560:1440:flags=lanczos,zscale=t=linear:npl=600,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,hue=h=8:s=0.88,eq=gamma=0.98"
subprocess.run([FF, "-v", "error", "-y", "-ss", "0", "-t", "41", "-i", R, "-map", "0:v:0", "-vf", VF, "-frames:v", "1200", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", "-an", "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-threads", "8", "-pix_fmt", "yuv420p", "pchunk/intro.mp4"], check=True)
open("pchunk/list2.txt", "w").write("file 'intro.mp4'\n" + "".join(f"file 'c{i:02d}.mp4'\n" for i in range(10)))
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "pchunk/list2.txt", "-c", "copy", "proxy2.mp4"], check=True)
print("PROXY2-DONE")
