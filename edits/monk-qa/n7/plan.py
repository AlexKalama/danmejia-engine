"""N7 - My Goal in Life Is to Enjoy Existence (CLV 33:49-34:55) - remake 2026-11-23: more oomph, story graphics, live kinetic words."""
OWN = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN BROLL (Drive)/"
TITLE = "My Goal in Life Is to Enjoy Existence"
OUTRO = "a"; MUSIC = "MOONLIGHT.mp3"; MUSIC_SS = 0.0
SHOTS = [
    (0.00, "clv", {}),                                                    # opener: my goal in life is to / ENJOY / EXISTENCE.
    (4.60, "ire", {}),                                                    # And the only way you can enjoy existence is if you don't have suffering in your mind.
    (8.30, "gfx", dict(f="gfx/out/n7_critic.mp4")),            # an enemy every day: why are you doing this? you shouldn't do that. you should do this. It's impossible
    (15.92, "ire", {}),                                                   # So that's my goal.
    (17.27, "clv", {}),                                                   # And then furthermore,
    (18.67, "broll", dict(f="broll/sb_friends.mp4", ss=3.0, sx=.45)),           # helping other people enjoy existence, because as human beings,
    (22.65, "clv", {}),                                                   # what else do we have to do?
    (24.30, "gfxo", dict(f="gfx/out/n7_enjoy.mov", cam="clv", plain=True)), # Enjoy the TIME, (live kinetic words over him)
    (26.30, "broll", dict(f="broll/sb_hourglass.mp4", ss=4.0, sx=.5)),          # because it's really short, the time we have here.
    (29.33, "ire", {}),                                                   # Like in one of the reflections, you know, they say like,
    (31.92, "gfx", dict(f="gfx/out/n7_life.mp4")),             # we sleep for 25 years ... die at 75 or 80 ... I'm 35 ... a couple years to live
    (43.60, "clv", {}),                                                   # So if I don't enjoy those 30 years,
    (45.77, "broll", dict(f="broll/sb_arms_sunset.mp4", ss=3.0, sx=.5)),        # 20 years, whatever, hopefully I can live till 75, who knows.
    (48.97, "gfxo", dict(f="gfx/out/n7_purpose.mov", cam="clv", plain=True)), # What's my PURPOSE here? Like I'm not going to enjoy, I'm just going to be suffering.
    (52.15, "ire", {}),                                                   # So yeah,
    (53.70, "broll", dict(f=OWN + "DAY 1 B-ROLL/E0010005.MP4", ss=6.0, sx=.6)),  # Buddhism, monk life and just being here
    (56.83, "clv", {}),                                                   # helped me to understand this important thing.
]
GIANT = dict(kicker="my goal in life is to", lines=["enjoy", "existence."], end=4.45)
GFXS = [dict(kind="critic", name="n7_critic", t0=8.30, t1=15.92),
        dict(kind="kinetic", name="n7_enjoy", t0=24.30, t1=26.30, words="enjoy the time", key="time"),
        dict(kind="life", name="n7_life", t0=31.92, t1=43.60, at_sleep="sleep for 25 years", at_die="75 or 80", at_35="35", at_couple="a couple years"),
        dict(kind="kinetic", name="n7_purpose", t0=48.97, t1=52.15, words="what's my purpose here", key="purpose")]
HOOK = None
Q = dict(kicker="what is your", big=["goal in", "life?"], at=1975.5, dur=2.8)
HIDE = [(8.3, 15.92), (31.92, 43.6)]
PHRASES = [
    "My goal in life is to enjoy existence.", "And the only way", "you can enjoy existence", "is if you don't have suffering in your mind.",
    "If you don't have", "#an enemy every day telling you, why are you doing this? You shouldn't do that. You should do this. Like, it's impossible to enjoy existence this way.",
    "So that's my goal.", "And then furthermore,", "helping other people enjoy existence,", "because as human beings,", "what else do we have to do?",
    "Enjoy the time,", "the short time we have here,", "because it's really short,", "the time we have here.", "Like in one of the reflections,",
    "you know, they say like,",
    "#we sleep for 25 years we sleep human beings sleep for 25 years and then we probably die at 75 or 80 so i'm 35 so i just have a couple years to live",
    "So if I don't enjoy those 30 years,", "20 years, whatever,", "hopefully I can live till 75,", "who knows.", "What's my purpose here?",
    "Like I'm not going to enjoy,", "I'm just going to be suffering.", "So yeah, Buddhism, monk life", "and just being here", "helped me to understand",
    "this important thing.",
]
SFX = [(0.00, "Flare two.wav", -6), (1.00, "Cinematic Sub Drop - 03.wav", -6), (8.25, "HUD Screen - 01.wav", -11), (10.10, "Soft Glitchy Hiss 02.wav", -14),
       (11.47, "HUD Screen - 03.wav", -15), (13.58, "Cinematic Sub Drop - 02.wav", -9), (18.62, "whoosh 4 Low.mp3", -11), (24.25, "Flare.wav", -13),
       (27.33, "Wind riser.wav", -15), (31.87, "HUD Screen - 01.wav", -11), (37.67, "Cinematic Sub Drop - 05.wav", -10), (39.98, "Cinematic Sub Drop - 02.wav", -9),
       (42.13, "Cinematic Sub Drop - 03.wav", -9), (45.72, "5_Classical_Whoosh_Low_Elements.wav", -11), (48.92, "Flare two.wav", -10),
       (53.65, "whoosh 4 Low.mp3", -12), (58.63, "Cinematic Sub Drop - 01.wav", -10)]
