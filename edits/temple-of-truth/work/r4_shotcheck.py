import json,os,subprocess,sys
FF=os.path.expanduser("~/.local/bin/ffmpeg"); PRE=19.4333
S=json.load(open('full/shots.json')); sel=[s for s in S if s.get('clip') in ('02','03') or (s.get('clip')=='05' and (205<s['t0']<215 or 296<s['t0']<303))]
os.makedirs('qa/r4s',exist_ok=True); outs=[]
for s in sel:
    f=s['file_out']
    if not os.path.exists(f): continue
    for q in (0.05,0.5,0.95):
        k=int(s['n']*q); o=f"qa/r4s/{s['t0']:08.2f}_{q}.jpg"
        subprocess.run([FF,"-v","error","-y","-i",f,"-vf",f"select=eq(n\\,{k}),scale=480:270,drawtext=text='{s['t0']+PRE:.1f} {s['clip']} hu{s.get('hu0')} fov{s.get('fov0')}':x=6:y=6:fontsize=20:fontcolor=yellow:fontfile=/System/Library/Fonts/Helvetica.ttc","-frames:v","1",o]); outs.append(o)
print(len(outs))
