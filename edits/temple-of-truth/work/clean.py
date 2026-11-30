"""Per-clip voice clean: stereo->mono, wind high-pass, RNNoise, FFT denoise with noise tracking, de-ess, close-mic EQ. clean/NN.wav (48 kHz)."""
import subprocess, sys, os, proj
FF=proj.ffmpeg; M=proj.path("models_dir", "rnnoise-bd.rnnn"); os.makedirs("clean", exist_ok=True)
# PROJECT: DAY = clips shot in daytime street noise (stronger RNNoise), HARD = the noisiest clips (wind / traffic / crowds); the rest get the light chain
DAY={'04','05','06','07'}; HARD={'08'}   # Temple: 04-06 carved hall with tourists (SNR 7-15 dB), 07 garden, 08 windy boardwalk (SNR 2-4 dB)
EQ=("deesser=i=0.3:f=0.5,equalizer=f=150:t=q:w=1.0:g=1.5,equalizer=f=360:t=q:w=1.2:g=-2.5,"
    "equalizer=f=3200:t=q:w=1.2:g=2.2,equalizer=f=10000:t=q:w=1.5:g=1.0")
def chain(n):
    if n in HARD: f=f"highpass=f=95:p=2,highpass=f=95:p=2,arnndn=m={M}:mix=0.92,afftdn=nr=12:nf=-36:tn=1,"
    elif n in DAY: f=f"highpass=f=100:p=2,highpass=f=100:p=2,arnndn=m={M}:mix=0.88,afftdn=nr=9:nf=-40:tn=1,"
    else: f=f"highpass=f=70:p=2,arnndn=m={M}:mix=0.7,afftdn=nr=5:nf=-45:tn=1,"
    return "pan=mono|c0=0.5*c0+0.5*c1,"+f+EQ
for n in sys.argv[1:]:
    subprocess.run([FF,"-v","error","-y","-i",f"audio48/{n}.wav","-af",chain(n),"-ar","48000","-c:a","pcm_s24le",f"clean/{n}.wav"],check=True); print("clean",n,flush=True)
