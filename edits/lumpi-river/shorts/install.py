"""Copy the six checked Shorts to out/2026-11-09/pending/LUANG-PI-RIVER-SHORTS with a caption file each. Nothing is posted."""
import shutil
from pathlib import Path
ROOT = Path("/Users/aktorking/Downloads/danmejia-engine")
SRC = ROOT / "edits/lumpi-river/shorts"
OUT = ROOT / "out/2026-11-09/pending/LUANG-PI-RIVER-SHORTS"
TAGS = "#meditation #buddhism #monk #mindfulness #samadhi"
ITEMS = [
    ("s1", "1 WHY YOU ONLY SEE CHAOS", "Why You Only See Chaos When You Meditate", "Luang Pi River on what is really happening when your mind gets louder the moment you sit down."),
    ("s2", "2 THE STACK OF PAPERS", "Is Thinking During Meditation a Bad Sign?", "The stack of papers on your desk, and why those first little pauses count."),
    ("s3", "3 THE 3 LEVELS", "The 3 Levels of Meditation (Samadhi Explained)", "Khanika, upacara, appana: momentary, access and absorption concentration. Which one are you at?"),
    ("s4", "4 NOTHING COMPARES", "Why Would Anyone Become a Monk?", "Luang Pi River on the inner bliss that nothing else can compare to."),
    ("s5", "5 I AM NOT MY THOUGHTS", "You Are Not Your Thoughts", "Five hours a day observing the voice inside. What being a monk taught Dan Mejia about clarity."),
    ("s6", "6 A TASTE OF MEDITATION", "Is a 5-Minute Meditation Enough?", "A taste is one thing. Luang Pi River on what it takes to really go deeper."),
]
OUT.mkdir(parents=True, exist_ok=True)
for sid, name, title, line in ITEMS:
    shutil.copy2(SRC / sid / "final.mp4", OUT / f"{name}.mp4")
    (OUT / f"{name}.txt").write_text(f"{title}\n\n{line}\n\nFull conversation on YouTube: Dan Free Mind.\n\n{TAGS}\n", encoding="utf8")
    print("installed", name, round((OUT / f"{name}.mp4").stat().st_size / 1e6), "MB")
