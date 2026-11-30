"""Frame-exact removal of the v4 cuts from body_plain_v3.mp4 -> body_plain.mp4 (decode -> pipe -> encode; avoids ffmpeg's select/vsync frame accounting)."""
import subprocess, sys
FF = "/Users/aktorking/.local/bin/ffmpeg"
FR = [(661, 679), (1593, 1605), (20874, 20896)]
W, H = 1920, 1080; N = W * H * 3
rd = subprocess.Popen([FF, "-v", "error", "-i", "body_plain_v3.mp4", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=N * 4)
wr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-an", "body_plain_new.mp4"], stdin=subprocess.PIPE)
i = kept = 0
while True:
    b = rd.stdout.read(N)
    if len(b) < N: break
    if not any(a <= i < c for a, c in FR): wr.stdin.write(b); kept += 1
    i += 1
wr.stdin.close(); wr.wait(); rd.wait()
print("read", i, "kept", kept, "expected", i - sum(c - a for a, c in FR))
