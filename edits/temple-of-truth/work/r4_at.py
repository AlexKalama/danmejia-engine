import json,sys
PRE=19.4333; S=json.load(open('full/shots.json')); E=json.load(open('full/edl.json'))['segs']
for T in map(float,sys.argv[1:]):
    b=T-PRE; print(f"== final {T} body {b:.2f}")
    for s in E:
        d=s['b']-s['a']
        if s['t0']-8<=b<=s['t0']+d+8: print(f"  SEG t0 {s['t0']:.2f}-{s['t0']+d:.2f} clip {s['clip']} {s['a']:.2f}-{s['b']:.2f} tag {s.get('tag')} | {s['text'][:70]} ... {s['text'][-50:]}")
    for s in S:
        if 'clip' in s and s['t0']-3<=b<=s['t0']+s['n']/30+3: print(f"  SHOT t0 {s['t0']:.2f} n {s['n']} {s['clip']}@{s['a']:.2f} who {s['who']} size {s['size']} mode {s['mode']} hu {s.get('hu0')} lock {s.get('lock')} fov {s.get('fov0')}")
