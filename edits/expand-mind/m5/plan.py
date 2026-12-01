"""S5 - Your Thoughts Are the Thief of Your Happiness (IMG_4949 7:52 - 8:52). Output times in seconds on the cut (spans.json)."""
B = "/Users/aktorking/Downloads/danmejia-engine/edits/expand-mind/broll/"
TITLE = "Your Thoughts Are the Thief of Your Happiness"
OUTRO = "a"
MUSIC = "KISS OF HEALTH.mp3"; MUSIC_SS = 0.0
SHOTS = [
    (0.000, "danw", {}),                                       # So, how would you say is the quickest and easiest way
    (3.567, "dan", {}),                                        # to connect to Buddha? I mean, you're not listening to your thoughts, but like, how?
    (7.367, "lp", {}),                                         # Relax. Just like I said, you know,
    (9.833, "gfx", dict(f="gfx2/out/s5_enemy.mp4")),          # the enemy of your thoughts is happiness. This is in the teaching
    (9.833, "lpw", {}),                                       # in our Buddhism. The enemy of your thoughts is happiness.
    (9.833, "lp", {}),                                        # The enemy of your thoughts is happiness. Yes.
    (9.833, "dan", {}),                                       # What do you mean?
    (9.833, "lp", {}),                                        # Let me ask you one question. When you're happy, you think a lot or you think less?
    (15.666, "dan", {}),                                       # Yes. I guess when I'm happy,
    (16.966, "broll", dict(f=B + "358870967.mp4", ss=0.0)),    # I'm just here, I'm in the present moment, I'm not thinking.
    (21.867, "wide", {}),                                      # So the enemy of happiness is your thoughts. Got it, got it.
    (24.233, "lp", {}),                                        # Our great master said, like,
    (27.533, "gfx", dict(f="gfx2/out/s5_thief.mp4")),          # your thought is the thief of happiness, of your own happiness.
    (31.783, "broll", dict(f=B + "354514721.mp4", ss=2.0)),    # Okay, so the more you think, the more
    (34.533, "lp", {}),                                        # you suffer, right?
]
HOOK = None
Q = dict(kicker="the quickest and easiest way", big=["to connect", "to Buddha?"], at=474.5, dur=2.8, cam="lp")
GIANT = None
GFXS = [dict(name="s5_enemy", t0=9.833, t1=9.833), dict(name="s5_thief", t0=27.533, t1=31.783)]
HIDE = [(9.833, 9.833), (27.533, 31.783)]
PHRASES = [
    "How would you say", "is the quickest and easiest way", "to connect to *Buddha?*", "I mean, you're not listening", "to your thoughts,",
    "but like, how?", "Relax.", "Just like I said, you know,",
    "#the enemy of your thoughts is happiness this is in the teaching",
    "in our Buddhism.", "The enemy of your thoughts", "is *happiness.*", "The enemy of your thoughts", "is *happiness.*", "Yes.",
    "What do you mean?", "Let me ask you one question.", "When you're happy,", "you think a lot", "[or] {of} you think less", "when you are happy?",
    "Yes.", "I guess when I'm happy,", "I'm just here, I'm in the present moment,", "I'm not thinking. {so}", "So the enemy of happiness",
    "is your *thoughts.*", "Got it, got it.", "Our great master said, like,",
    "#your thought is the thief of happiness of your own happiness",
    "Okay, so the more you think,", "{the} the more you *suffer,* right?",
]
SFX = [
    (0.000, "Flare two.wav", -6), (7.317, "whoosh 4 Low.mp3", -12), (9.833, "HUD Screen - 01.wav", -12), (9.833, "Cinematic Sub Drop - 02.wav", -11),
    (9.833, "5_Classical_Whoosh_Low_Elements.wav", -11), (16.916, "Wind riser.wav", -15), (21.817, "Cinematic Sub Drop - 05.wav", -10),
    (27.453, "HUD Screen - 02.wav", -12), (31.733, "Whoosh low slow suspense_BLASTWAVEFX_09971.mp3", -10),
]
