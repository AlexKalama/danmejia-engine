"""intro.py (v2 of the book doc, Dan 2026-11-20): hook montage (3 VO lines, 6 fresh 4K shots, dynamic text, sunset flashes)
+ muted welcome clip (MEDITATION TABLE) -> intro/intro.mp4 (4K) + intro/intro.wav, then joins them in front of the 4K master.
Sound (Dan's recipe): own track for montage + welcome (SULTAN OF ABABUA, its drop lands on the welcome cut), camera click on each
sunset flash, one flare riser peaking on the cut into the welcome clip, nothing over the welcome clip, body music takes over after."""
import json, os, subprocess, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
sys.path.insert(0, HERE); import render as R
FF = os.path.expanduser("~/.local/bin/ffmpeg"); FP = os.path.expanduser("~/.local/bin/ffprobe"); SR = 48000; FPS = 30
C = "intro/clips/"; ESS = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN ESSENTIALS/"
SFX = json.load(open("../lumpi-river/sfx_paths.json")); SUN = "../lumpi-river/mg/tex/sunset.png"
MASTER = "out/WHY YOUR MIND ALWAYS WANTS MORE (4K).mp4"
SHOTS = [("m1a", 4.0, 0.00, 2.45, "in"), ("m1b", 4.3, 2.45, 5.00, "left"), ("m2a", 2.0, 5.00, 7.50, "in"),
         ("m2b", 2.0, 7.50, 10.10, "right"), ("m3a", 1.6, 10.10, 13.30, "out"), ("m3b", 6.0, 13.30, 17.00, "in")]
MD = 17.0; WD = 4.5; ID = MD + WD                     # montage, welcome, intro length
FLASH = [5.00, 10.10]
SNIP = [(643.31, 647.74, 0.30), (593.00, 597.45, 5.30), (109.59, 115.75, 10.40)]   # VO (start, end) -> montage time
MUSIC = ("/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SOUNDTRAX/SULTAN OF ABABUA.mp3", 24.6)   # drop at 41.6 = welcome cut


def video():
    ins, fc = [], []
    for k, (c, ss, a, b, mv) in enumerate(SHOTS):
        nf = round(b * FPS) - round(a * FPS); d = nf / FPS
        fps = float(eval(subprocess.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", C + c + ".mp4"], capture_output=True, text=True).stdout.strip()))
        fr = "framerate=fps=30" if abs(fps - 30) > .5 and fps < 45 else "fps=30"
        ins += ["-ss", str(ss), "-t", f"{d + 1:.2f}", "-i", C + c + ".mp4"]
        fc.append(f"[{k}:v]{fr},scale={R.RW}:{R.RH}:force_original_aspect_ratio=increase:flags=lanczos:in_range=auto:out_range=tv,format=yuv420p,"
                  f"crop={R.RW}:{R.RH},setsar=1,{R.move(mv, d, .5)},{R.GRADE},setsar=1,trim=end_frame={nf},setpts=PTS-STARTPTS[s{k}]")
    k = len(SHOTS)
    ins += ["-ss", "0", "-i", ESS + "DAN FREE MIND INTRO MEDITATION TABLE.mp4"]                       # welcome clip, muted
    fc.append(f"[{k}:v]fps=30,scale={R.RW}:{R.RH}:flags=lanczos:in_range=auto:out_range=tv,format=yuv420p,setsar=1,tpad=stop_mode=clone:stop_duration=0.2,trim=end_frame={round(WD * FPS)},setpts=PTS-STARTPTS[s{k}]")
    fc.append("".join(f"[s{i}]" for i in range(k + 1)) + f"concat=n={k + 1}:v=1:a=0,format=yuv420p[base]")
    j = k + 1
    ins += ["-i", "gfx/out/montage.mov"]
    fc.append(f"[{j}:v]scale={R.RW}:{R.RH}:flags=lanczos,format=yuva420p[txt]")
    fc.append(f"[base][txt]overlay=0:0:eof_action=pass[v0]"); last = "[v0]"; j += 1
    for i, t in enumerate(FLASH + [MD]):                              # sunset flash on each cut, the last one into the welcome clip
        ins += ["-loop", "1", "-t", "0.34", "-i", SUN]
        fc.append(f"[{j}:v]scale={R.RW}:{R.RH},format=rgba,fade=t=out:st=0:d=0.32:alpha=1,setpts=PTS-STARTPTS+{t:.3f}/TB[f{i}]")
        fc.append(f"{last}[f{i}]overlay=0:0:eof_action=pass[v{i + 1}]"); last = f"[v{i + 1}]"; j += 1
    fc.append(f"{last}fade=t=in:st=0:d=0.25,format=yuv420p[vo]")
    n = round(ID * FPS)
    subprocess.run([FF, "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(fc), "-map", "[vo]", "-frames:v", str(n), "-an", "-r", "30",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "intro/intro.mp4"], check=True)


def load(p, ss=0.0, t=None, ch=2):
    a = [FF, "-v", "error", "-ss", f"{ss:.3f}"] + (["-t", f"{t:.3f}"] if t else []) + ["-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.float32).reshape(-1, ch).copy()


def rms_db(x): return 20 * np.log10(np.sqrt((x.astype(np.float64) ** 2).mean()) + 1e-9)


def audio():
    L = int((ID + 1.0) * SR); bus = np.zeros((L, 2), np.float32)
    # voice: same level as in the finished film (gain measured on the master over a voice line)
    v0 = load("vo/voice_edit.wav", 643.31, 4.4, 1)[:, 0]; m0 = load(MASTER, 643.31, 4.4, 2).mean(1)
    gv = 10 ** ((rms_db(m0) - rms_db(v0) - .4) / 20)
    vmask = np.zeros(L, np.float32)
    for s, e, at in SNIP:
        y = load("vo/voice_edit.wav", s - .05, e - s + .35, 1)[:, 0] * gv; k = int(.015 * SR); y[:k] *= np.linspace(0, 1, k); y[-int(.08 * SR):] *= np.linspace(1, 0, int(.08 * SR))
        i0 = int((at - .05) * SR); bus[i0:i0 + len(y)] += y[:, None]; vmask[i0:i0 + len(y)] = 1
    # music: under the voice, full in the gaps and on the welcome clip, hands over to the body music after
    mu = load(MUSIC[0], MUSIC[1], ID + 1.0)
    env = np.convolve(vmask, np.ones(int(.25 * SR)) / int(.25 * SR), "same")
    duck = 1 - .62 * np.clip(env, 0, 1)
    g = np.full(L, 10 ** (-6 / 20), np.float32) * duck
    i_end = int(ID * SR); g[i_end:] *= np.linspace(1, 0, L - i_end)                     # 1 s fade as the body starts
    g[:int(.4 * SR)] *= np.linspace(0, 1, int(.4 * SR))
    bus[:len(mu)] += mu[:L] * g[:len(mu), None]

    def put(name, at, lv, before=.5, after=.6):
        p = SFX[name]; y = load(p, 0, 8)
        pk = int(np.argmax(np.convolve(np.abs(y.mean(1)), np.ones(600) / 600, "same"))); st = max(0, pk - int(before * SR))
        y = y[st:pk + int(after * SR)] * 10 ** ((lv - rms_db(y[max(0, pk - 4800):pk + 4800])) / 20)
        k = int(.01 * SR); y[:k] *= np.linspace(0, 1, k)[:, None]; y[-int(.1 * SR):] *= np.linspace(1, 0, int(.1 * SR))[:, None]
        i0 = int(at * SR) - (pk - st)
        if i0 < 0: y = y[-i0:]; i0 = 0
        bus[i0:i0 + len(y)] += y[:L - i0]
    for t in FLASH: put("camera-shutter-click.wav", t - .02, -24, .03, .3)
    put("HUD Screen - 01.wav", 2.47, -33, .05, .5); put("HUD Screen - 02.wav", 7.52, -33, .05, .5)
    put("Flare two.wav", MD, -22, 2.6, .05); put("Deep riser two.wav", MD, -26, 2.6, .05)            # peaks exactly on the welcome cut
    bus[int(MD * SR):] *= 1.0                                                                             # nothing else over the welcome clip
    bus.astype(np.float32).tofile("intro/_intro.f32")
    subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "intro/_intro.f32",
                    "-af", "alimiter=limit=0.84:attack=3:release=60", "-c:a", "pcm_s24le", "intro/intro.wav"], check=True)
    print("voice gain", round(20 * np.log10(gv), 1), "dB")


def join():
    """intro + 4K master -> v2 master. One decode/encode pass (no concat demuxer), audio: intro tail crossfades into the body mix."""
    out = "out/WHY YOUR MIND ALWAYS WANTS MORE - V2 (4K).mp4"
    fc = ("[0:v]setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0,format=yuv420p[v];"
          f"[1:a]adelay={int(ID * 1000)}|{int(ID * 1000)},apad[ba];[2:a]apad[ia];[ia][ba]amix=inputs=2:normalize=0:duration=longest,"
          "alimiter=limit=0.79:attack=2:release=80:level=disabled[au]")
    D = ID + float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", MASTER], capture_output=True, text=True).stdout)
    subprocess.run([FF, "-v", "error", "-stats", "-y", "-i", "intro/intro.mp4", "-i", MASTER, "-i", "intro/intro.wav", "-filter_complex", fc,
                    "-map", "[v]", "-map", "[au]", "-t", f"{D:.3f}", "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high",
                    "-level", "5.1", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", out], check=True)
    print("v2 written", out, round(D, 2), "s")


if __name__ == "__main__":
    os.makedirs("intro", exist_ok=True)
    st = sys.argv[1:] or ["video", "audio", "join"]
    if "video" in st: video(); print("intro video done", flush=True)
    if "audio" in st: audio(); print("intro audio done", flush=True)
    if "join" in st: join()
