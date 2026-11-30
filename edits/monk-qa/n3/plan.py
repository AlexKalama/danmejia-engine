"""N3 - The Day My Inner Critic Was Defeated (CLV 14:35-15:50)."""
OWN = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN BROLL (Drive)/"
TITLE = "The Day My Inner Critic Was Defeated"
OUTRO = "a"; MUSIC = "Warm Sunday.mp3"; MUSIC_SS = 0.0
SHOTS = [
    (0.00, "clv", {}),                                                    # opener: I'm going to start / COMPLAINING / NOW (held through "so early")
    (6.89, "ire", {}),                                                    # So as soon as I saw that, I cut it.
    (9.24, "broll", dict(f=OWN + "DAY 2 B-ROLL/A0010046.MP4", ss=5.0, sx=.5)),  # And then I just bring my mind back ... I bring it back
    (14.14, "clv", {}),                                                   # and I'm like, thank you. Thank you for this opportunity.
    (18.91, "ire", {}),                                                   # So I bring my mind back and I start
    (22.30, "broll", dict(f="broll/sb_forest_rays.mp4", ss=2.0, sx=.5)),        # listening to the trees, the nature, the wind blowing (+ his wind sound)
    (28.70, "broll", dict(f="broll/sb_bird_sing.mp4", ss=6.0, sx=.5)),          # the birds chirping. I was like, wow,
    (31.50, "clv", {}),                                                   # like I'm here in the forest,
    (33.30, "gfx", dict(f="gfx/out/n3_simple.mp4")),           # simple life ... my food, my clothing ... 15 amazing people, all obsessed with the mind
    (42.20, "broll", dict(f=OWN + "DAY 1 B-ROLL/E0010057.MP4", ss=8.5, card=True)), # all obsessed with personal development
    (45.03, "ire", {}),                                                   # And I've been in a journey of this personal development
    (46.83, "broll", dict(f="broll/sb_reading.mp4", ss=2.0, sx=.45)),           # reading books, consuming all the content
    (51.73, "clv", {}),                                                   # And then I'm like, I'm about to spend the day with 15 people
    (59.27, "ire", {}),                                                   # I'm just like, I'm super grateful ...
    (63.60, "broll", dict(f=OWN + "DAY 2 B-ROLL/C2-3956.MP4", ss=3.0, sx=.45)),  # You know, like I'm healthy, I'm breathing.
    (66.30, "clv", {}),                                                   # So, you know, that day the inner critic was defeated.
]
GIANT = dict(kicker="I'm going to start", lines=["complaining", "now"], end=6.59)
GFXS = [dict(kind="simple", name="n3_simple", t0=33.30, t1=42.20)]
HOOK = None
Q = dict(kicker="how did you beat your", big=["inner", "critic?"], at=1016.0, dur=2.8)
HIDE = [(33.3, 42.2)]
PHRASES = [
    "So as soon as I start thinking,", "okay, you know,", "I'm going to start complaining now", "because I wake up so early,",
    "I don't want to wake up,", "like this is too early.", "So as soon as I saw that,", "I cut it.", "And then I just bring my mind back.",
    "Instead of just letting it leave my body,", "I bring it back", "and I'm like, thank you.", "Thank you for this opportunity.",
    "So I bring my mind back", "and I start listening to the trees,", "listening to the nature,", "just the wind blowing,", "the birds chirping.",
    "I was like, wow,", "like I'm here in the forest,",
    "#simple life, everything is provided, my food, {in} my clothing. I'm about to spend the day with 15 amazing people, all obsessed with [the] mind,",
    "all obsessed with personal development.", "And I've been in a journey", "of this personal development,", "reading books,",
    "just like consuming all the content", "to better my mind, to better myself.", "And then I'm like,", "I'm about to spend the day with 15 people",
    "from all over the world", "that are focused on the same subject.", "I'm just like, I'm super grateful.",
    "My body's performing at its best.", "You know, like I'm healthy,", "I'm breathing.", "So, you know,", "that day the inner critic was defeated.",
]
SFX = [(0.00, "Flare two.wav", -6), (2.84, "swoosh-riser-reverb-390309.mp3", -9), (3.39, "Cinematic Sub Drop - 03.wav", -5),
       (9.19, "whoosh 4 Low.mp3", -12), (21.69, "Wind riser.wav", -15), (28.65, "Flare.wav", -15), (33.25, "HUD Screen - 01.wav", -11),
       (36.35, "HUD Screen - 03.wav", -15), (39.85, "Cinematic Sub Drop - 02.wav", -9), (42.15, "5_Classical_Whoosh_Low_Elements.wav", -10),
       (46.78, "Whoosh low slow suspense_BLASTWAVEFX_09971.mp3", -10), (63.55, "Soft Glitchy Hiss 02.wav", -14), (68.94, "Cinematic Sub Drop - 01.wav", -9)]
CAP_AT = {"the birds chirping.": 28.78}
