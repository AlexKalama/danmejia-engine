"""Temple of Truth Shorts slate (2026-11-26, from the approved R7 long-form body).
ranges: body-time windows of the long-form (full/words_body.json times); edges are snapped into energy dips by tb.py
gfx:    long-form explainers shown full-screen as portrait cards (gfx/out/<name>_p.mp4) on their long-form words
giant:  (WORD, phrase, body hint) the giant Archivo word behind both heads, starting on the phrase's first word (exact spoken words)
emph:   phrases set as the yellow emphasis line of the dynamic captions
music:  (DAN SOUNDTRAX file, start s): the long-form's drum-free bed for that part of the talk"""
EM = ["breath", "breathe", "the breath", "compassion", "compassionate", "kindness", "impermanence", "impermanent", "surrender", "storm cloud",
      "consistency", "truth", "connected", "inner wisdom", "peace", "calm", "control", "excitement", "observer", "right now", "the future"]
SHORTS = {
 "1": dict(title="Anxiety Is for the Future", cover=[dict(at="the mind is a really good storyteller", dur=4.2, src="353224229.mp4", ss=9.0), dict(at="fight or flight", lead=.4, dur=4.0, src="351539683.mp4", ss=1.5)], ranges=[(72.12, 146.44)], gfx=["future", "lion"], pre=.06,   # Whisper puts "I" 0.45 s early (voice starts 72.58): keep it in the captions
           giant=("THE FUTURE", "anxiety is for the future", 72.5),
           emph=EM + ["10 000 different ideas", "ruminate", "worst ones", "storyteller", "protect you", "fight or flight", "survival instinct", "a lion", "a tiger", "staying alive"],
           music=("Organlight Silences.mp3", 30.0)),
 "2": dict(title="Your Energy Flows Where Attention Goes", cover=[dict(at="everything is energy", lead=.3, dur=4.2, src="354190724.mp4", ss=3.0)], ranges=[(157.62, 231.20, 157.62)], gfx=["excite"],   # Dan 2026-11-27: open clean on "The only thing" (no "again" tail / stray "good")
           giant=("RIGHT NOW", "right now", 158.6),
           emph=EM + ["energy flows", "attention goes", "10 million", "existence", "everything is energy", "heavy energy", "sit with it", "the same", "the story", "the unknown", "fear"],
           music=("Organlight Silences.mp3", 95.0)),
 "3": dict(title="There Is No Magic Pill", cover=[dict(at="slow your heart", lead=.3, dur=4.5, src="358106985.mp4", ss=3.0), dict(at="your mind is racing going", dur=4.0, src="358535210.mp4", ss=1.5)], ranges=[(238.44, 298.82, 238.47)], gfx=["body"], yawfix={18.5333: 215}, hufix={18.5333: 3.3}, follow={46.4: 10},
           giant=("MAGIC PILL", "magic pill", 250.0),
           emph=EM + ["super anxious", "pass out", "so fast", "slow your heart", "slowing down your breathing", "magic pill", "magic cure", "short and shallow", "racing",
                      "be present", "think straight", "commentary", "anxiety is arising"],
           music=("Velvet Circuit.mp3", 20.0)),
 "4": dict(title="Anxiety Is Arising", cover=[dict(at="emotion is energy in motion", dur=4.0, src="353110245.mp4", ss=2.0), dict(at="it's passing", dur=4.2, src="354686103.mp4", ss=2.0)], ranges=[(311.20, 381.64)], gfx=[], ovl=["truth1"], merge={6.3333: 11.7333}, follow={6.3333: 14, 55.3333: 0}, yawfix={57.4: 66}, hufix={6.3333: 3.4, 57.4: 3.3},
           giant=("ARISING", "arising", 331.2),          # Dan 2026-11-27: lands on the word itself
           emph=EM + ["less hold", "anxiety is arising", "emotion", "energy in motion", "any story", "identify", "this will pass", "first truth", "constantly changing", "going away", "judge yourself"],
           music=("Velvet Circuit.mp3", 75.0)),
 "5": dict(title="Stop Punishing Yourself", cover=[(9.3, 12.6, "354697255.mp4", 0.5, .5, .2), dict(at="be kind to people because", dur=4.0, src="354018025.mp4", ss=2.0)], ranges=[(382.06, 448.00, 382.45)], gfx=[], follow={6.4333: -8, 7.9667: -8, 9.5: 0},
           giant=("PUNISH", "punishing", 396.2),
           emph=EM + ["understanding", "punish themselves", "kind to yourself", "lives with you", "pretty horrible", "magically", "cultivate", "every day", "suffering", "actively work"],
           music=("Marble Vowels.mp3", 10.0)),
 "6": dict(title="You Don't Learn to Ride a Bike Straight Away", cover=[dict(at="all these desires", dur=4.2, src="353419396.mp4", ss=8.0), dict(at="being ethical", lead=.2, dur=4.0, src="353093841.mp4", ss=1.0, sx=.6)], ranges=[(450.56, 511.72)], gfx=["bike"], ovl=["truth2", "truth3"],
           giant=("CONSISTENCY", "it takes consistency every single day", 476.2),
           emph=EM + ["grown up with", "evidence", "time", "patience", "ride a bike", "fly a plane", "straight away", "every single day", "second truth", "material things",
                      "lasting happiness", "being ethical", "third truth", "not separate", "all connected"],
           music=("Marble Vowels.mp3", 70.0)),
 "7": dict(title="The Breath Is Your Anchor", cover=[dict(at="follow your breath", dur=4.2, src="358792426.mp4", ss=4.0)], ranges=[(512.30, 570.10, 512.50)], gfx=[], merge={9.9: 12.9}, follow={9.9: -7},   # Dan 2026-11-28: 0:10-0:13 the stick swung right; one centred follow on the pair
           giant=("ANCHOR", "the breath is that anchor", 546.0),
           emph=EM + ["Nellie", "Steph", "breathwork", "center", "force", "safety", "surrender", "anchor", "pissed off", "anxious", "scared", "upset", "tense", "relax"],
           music=("Marble Vowels.mp3", 130.0)),
 "8": dict(title="Breathing Makes My Anxiety Worse", cover=[dict(at="my heart is beating", dur=4.0, src="354894004.mp4", ss=0.5), dict(at="go to a PT", lead=.6, dur=4.5, src="354978346.mp4", ss=10.0)], ranges=[(570.56, 648.04, 570.57)], gfx=[], capdrop=[("conscious consciousness", 0)],   # Dan 2026-11-28: the false start "conscious" stacked over "consciousness"
           giant=("PANIC ATTACK", "panic attack", 571.0),
           emph=EM + ["panic attack", "so much anxiety", "conscious", "bigger", "sweating", "jittery", "increasing", "long time", "pattern", "ages", "trainer", "30 years",
                      "bad habits", "three months", "takes time", "stick with the breath"],
           music=("WINGS TO FRY.mp3", 0.0)),
 "9": dict(title="Stop Running From the Storm", cover=[dict(at="place of overthinking so", dur=4.2, src="353421770.mp4", ss=0.3), dict(at="we sit under that", lead=.2, dur=3.8, src="355114985.mp4", ss=1.5)], ranges=[(648.54, 681.52), (976.17, 1006.43, 976.17, 1006.7333), (1007.60, 1018.76, 1007.40)], capadd=[("us. too", 0, "Dude,")], capdrop=[("Most people", 0), ("people", 0)], gfx=["storm", "control"],
           giant=("STORM CLOUD", "like a storm cloud", 651.0),
           emph=EM + ["storm cloud", "running", "follow you", "stop", "get wet", "move through you", "uncomfortable feeling", "spiral", "overthinking", "stop running",
                      "rain cloud", "hold over us", "control life", "release", "surrender to life"],
           music=("WINGS TO FRY.mp3", 60.0)),
 "10": dict(title="Bring It On", cover=[dict(at="universe God Allah", dur=4.2, src="353079863.mp4", ss=4.0), dict(at="might as well just be quiet", dur=4.2, src="358258946.mp4", ss=4.0)], ranges=[(682.20, 754.00, None, 754.62)], gfx=["toolbox"], follow={64.9667: 14, 67.2333: 14},
           giant=("TOOLBOX", "you gotta have like a toolbox", 685.8),
           emph=EM + ["toolbox", "concepts", "the breathing", "Anicca", "impermanence", "constantly changing", "the observer", "detach", "deal with anxiety", "going to die",
                      "bring it on", "so be it", "surrender", "complaining", "judging", "commentary", "be quiet", "accept it", "kind to yourself"],
           music=("WINGS TO FRY.mp3", 120.0)),
 "11": dict(title="Treat Yourself Like a Little Kid", cover=[dict(at="if you see yourself as a little kid", dur=4.0, src="354142853.mp4", ss=3.0), (48.2, 53.25, "353298792.mp4", 3.0, .5, .2)], ranges=[(754.98, 824.18)], gfx=[],
           giant=("LITTLE KID", "you're a little kid", 757.4),
           emph=EM + ["little kid", "looking for love", "support", "a bit better", "less and less", "showing up", "every single day", "every fucking day", "inner peace",
                      "less reactive", "calmer energy", "the monastery", "done the work", "calm energy", "still feel it", "a lot quicker"],
           music=("WINGS TO FRY.mp3", 180.0)),
 "12": dict(title="When I Stopped Meditating", capsub=[("beauty of it that's", 3, "100%.")],   # Ash's last word (the transcript repeated "that's")
        cover=[dict(at="my mind didn't stop racing", dur=3.8, src="354514721.mp4", ss=2.0), dict(at="through meditation you're able", dur=4.2, src="353925006.mp4", ss=2.5)], ranges=[(826.70, 887.12, None, 887.70)], gfx=[],
           giant=("MONASTERY", "when I left the monastery", 827.7),
           emph=EM + ["the monastery", "a week", "out of whack", "really short", "racing", "practice", "consistency", "suck at the start", "regain control",
                      "anxious person", "stop labeling yourself", "take fucking control", "accountability", "surrendering", "easier than you think", "observe", "let them go", "the beauty of it"],
           music=("SKY DADDY.mp3", 10.0)),
 "13": dict(title="No One Can Make You Feel Inferior", cover=[dict(at="you are the one in control of how", dur=3.8, src="348788070.mp4", ss=8.0), dict(at="It's a combination between Taoism", lead=.3, dur=4.5, src="354785307.mp4", ss=2.0)], ranges=[(889.40, 956.36, 889.3333)], pre=0.75, gfx=["quote"], ovl=["truth4", "truth5"], yawfix={19.9333: 200}, hufix={19.9333: 3.4}, merge={30.6667: 41.4667},   # 31.5: Dan's solo truth 4 (one continuous take)
           giant=("CONTROL", "you have control over everything", 889.8),
           emph=EM + ["Eleanor Roosevelt", "inferior", "your consent", "how you feel", "feel good", "feel bad", "internal world", "fourth truth", "personal development",
                      "develop your mind", "external desires", "fifth truth", "all the same", "different traditions", "Taoism", "Buddhism", "Hinduism", "same truth"],
           music=("SKY DADDY.mp3", 60.0)),
 "14": dict(title="Are You in Control of Your Heart", cover=[dict(at="the power of positivity", lead=.6, dur=4.2, src="353079610.mp4", ss=6.5), dict(at="you're ruminating and your mind", dur=4.0, src="353061254.mp4", ss=4.0)], ranges=[(1020.28, 1081.30, 1020.02, 1081.95)], gfx=["heart"], follow={47.4667: 8},
           giant=("CONTROL FREAKS", "control freaks", 1023.0),
           emph=EM + ["deeper level", "control freaks", "your heart", "your digestion", "heart beat", "a little bit of time", "bad stories", "positivity", "toxic positivity",
                      "telling lies", "lying to yourself", "ruminating", "evidence", "it's true"],
           music=("SKY DADDY.mp3", 120.0)),
 "15": dict(title="You Have More Power Than You Think", cover=[dict(at="heal themselves through some wild", dur=4.2, src="354521837.mp4", ss=2.0), dict(at="One of the leading causes", dur=4.0, src="357445599.mp4", ss=3.0)], capdrop=[("from I'm switching", 1)],   # Dan: he says "from switching"
           ranges=[(1138.14, 1147.28, 1138.09, 1147.86), (1148.90, 1195.20, 1148.82, 1195.95)], gfx=[], ovl=["disclaimer"],
           giant=("POWER WITHIN", "power within", 1149.0),
           emph=EM + ["external", "a pill", "material things", "society", "power within", "harness", "without delusion", "heal itself", "so much more power", "credit",
                      "wild diseases", "slow down", "stress", "learned", "meditation"],
           music=("SKY DADDY.mp3", 180.0)),
 "16": dict(title="The Breath Is the Key", cover=[dict(at="the first thing that we have when we're born", lead=.2, dur=4.4, src="354524606.mp4", ss=3.0), dict(at="if you're out of breath", dur=4.0, src="353897666.mp4", ss=6.0)], ranges=[(1212.40, 1280.40)], gfx=[], follow={4.4667: 10, 6.9667: 10, 8.5: 10, 10.0667: 10},
           giant=("BREATHING", "calm the fuck down through slowing down through breathing", 1216.0),
           emph=EM + ["actually teach", "calm the fuck down", "slowing down", "breathing", "higher version", "when we're born", "when we die", "stressed", "out of breath",
                      "unconscious", "thoughts slow down", "the key", "center focus", "change your fucking life"],
           music=("Organlight Silences.mp3", 150.0)),
}
