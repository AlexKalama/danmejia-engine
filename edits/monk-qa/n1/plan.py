"""N1 - My Mind Begged Me Not to Become a Monk (CLV 11:55-13:12). Output times in seconds on the cut (spans.json)."""
OWN = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN BROLL (Drive)/"
TITLE = "My Mind Told Me Don't Go"
OUTRO = "a"
MUSIC = "Organlight Silences.mp3"; MUSIC_SS = 0.0
EXTRA_WORDS = [dict(w="Yeah.", s=715.27, e=715.45)]
# (start, kind, args); a shot runs until the next start. Camera switches sit on pauses or span joins; B-roll lands on the word it shows.
SHOTS = [
    (0.00, "clv", {}),                                                     # opener: my monk life was / EXTREMELY / HARD. (held through "even before coming to monk life")
    (5.40, "ire", {}),                                                     # because I made the decision ... so those two months,
    (10.10, "clv", {}),                                                    # this mind always talking, start telling me, don't go.
    (14.70, "ire", {}),                                                    # Why you are going to go spend time with
    (17.10, "broll", dict(f=OWN + "DAY 1 B-ROLL/E0010057.MP4", ss=7.6, card=True)),   # these bald guys? ... You're going to lose your eyebrows.
    (22.30, "clv", {}),                                                    # Like why you're putting yourself through this? ... do all these things.
    (27.08, "broll", dict(f="broll/sb_traveler.mp4", ss=.6, sx=.52)),             # Like, you know, like you're traveling the world.
    (29.63, "ire", {}),                                                    # like the mind, my mind just keep telling me this ... because this is not you.
    (36.33, "gfx", dict(f="gfx/out/n1_chatter.mp4")),           # mental chatter, noise, illusions of the mind. This is not reality.
    (40.78, "clv", {}),                                                    # And this happens like two months before
    (42.73, "broll", dict(f=OWN + "DAY 1 B-ROLL/E0010058.MP4", ss=1.0, sx=.5)),     # I went to iMonastery.
    (45.43, "ire", {}),                                                    # Then the first 10 days was horrible ... going home.
    (50.98, "broll", dict(f="broll/sb_beach.mp4", ss=4.0, sx=.80)),               # I was thinking that I should be at the beach. I shouldn't be here.
    (54.08, "broll", dict(f=OWN + "DAY 2 B-ROLL/A0010039.MP4", ss=1.0, sx=.62)),   # Like why I'm waking up at four just to go sit with a bunch of guys just like breathing.
    (59.48, "ire", {}),                                                    # Like I can do this at home.
    (61.50, "clv", {}),                                                    # So you can see like the mind is just like, bam, bam, bam
    (65.10, "ire", {}),                                                    # the close: This is not reality. It's just illusions in your mind.
]
HOOK = None
Q = dict(kicker="did your mind try to", big=["stop", "you?"], at=1008.6, dur=2.8)
GFXS = [dict(kind="chatter2", name="n1_chatter", t0=36.33, t1=40.78)]
GIANT = dict(kicker="my monk life was", lines=["extremely", "hard."], end=5.30)
HIDE = [(36.33, 40.78)]
BAM_T = [63.47, 63.70, 63.92, 64.10, 64.28, 64.48, 64.66]   # each 'bam' onset (10 ms energy on the cut voice)
BAM = True                                    # the "bam" hits as big top words, captions stop on "is just like,"
# monk captions: sense units in spoken order; {x} = spoken but not shown (a real repeat); "#..." = spoken under a graphic (not shown)
PHRASES = [
    "Yeah. For me,", "my monk life was extremely hard.", "Even before coming to monk life,",
    "because I made the decision", "to go to monk life like two months ago,", "so those two months,",
    "this mind always talking,", "start telling me, don't go.", "Why you are going to go", "spend time with these bald guys?",
    "Like why? That doesn't make any sense.", "You're going to lose your eyebrows.", "Like why you're putting yourself through this?",
    "You're going [to] sleep {in} [on] the floor.", "You're going to do all these things.", "Like, you know, like you're traveling the world.",
    "Like the mind, my mind", "just keep telling me this.", "So you know, it's like making you crazy", "because this is not you.",
    "It's just like", "#mental chatter, like noise, like illusions of the mind.", "#This is not reality.",
    "And this happens like two months", "before I went to iMonastery.",
    "Then the first 10 days was horrible", "because like I was thinking about quitting.", "I was thinking about going home.",
    "I was thinking that I should be at the beach.", "I shouldn't be here.", "Like why I'm waking up at four",
    "just to go sit with a bunch of guys", "just like breathing.", "Like I can do this at home.", "So you can see like the mind",
    "is just like,", "#This", "[This] is not reality.", "It's just illusions in your mind.",
]
SFX = [  # (time, file, dB) - tamed, never the same twice in a row
    (0.00, "Flare two.wav", -6), (1.90, "swoosh-riser-reverb-390309.mp3", -9), (2.21, "Cinematic Sub Drop - 05.wav", -9), (2.81, "Cinematic Sub Drop - 03.wav", -4),
    (17.05, "Whoosh low slow suspense_BLASTWAVEFX_09971.mp3", -9), (27.28, "whoosh 4 Low.mp3", -10),
    (36.28, "HUD Screen - 01.wav", -11), ("nr", "Cinematic Sub Drop - 02.wav", -8), (42.68, "5_Classical_Whoosh_Low_Elements.wav", -10),
    (50.93, "Wind riser.wav", -14), (54.03, "HUD Screen - 03.wav", -13), ("bam", "Cinematic Sub Drop - 01.wav", -8),
]
