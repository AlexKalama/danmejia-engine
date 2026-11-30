"""Book doc ep 1 -> vertical Shorts. Each Short = passages of the finished film (start phrase, end phrase), played in order.
Picked as complete thoughts that open on a hook and end on a takeaway; 56-86 s of film + the 3.73 s Shorts outro."""
SLATE = [
 dict(n=1, outro="a", title="The Thing Nobody Warns You About", parts=[("There is something strange", "starts feeling normal."), ("And slowly", "Something better.")]),
 dict(n=2, outro="b", cta=True, title="Why Your New Phone Feels Boring Now", parts=[("And why sometimes the problem", "The extraordinary became normal.")]),
 dict(n=3, title="The Number That Never Feels Like Enough", parts=[("At one point, maybe they think", "simply move the finish line.")]),
 dict(n=4, title="The Cycle Running Your Life", parts=[("And this is where things get interesting", "doesn't always tell you the difference.")]),
 dict(n=5, outro="c", cta=True, title="They Didn't Change. Your Attention Did.", parts=[("Think about relationships", "begin to feel ordinary.")]),
 dict(n=6, outro="a", cta=True, title="The Insanity of Comparison", parts=[("You can be sitting inside", "More. More. More.")]),
 dict(n=7, title="Why Do I Really Want This?", parts=[("This is why I don't think", "while still moving forward.")]),
 dict(n=8, outro="b", cta=True, title="You Once Prayed For This", parts=[("Try something", "while trying to improve it.")]),
 dict(n=9, title="Stop Waiting For Your Life To Start", parts=[("We're always waiting", "today keeps disappearing.")]),
 dict(n=10, outro="c", title="This Is Your Life", parts=[("So the next time your mind", "Maybe it already is.")]),
]

# Book ending (Dan 2026-11-22): the film's own line "And if you want to go much deeper into these ideas, this entire series comes from my
# book, Your Perception Is F#cking Up Your Life. You can find the book through the link in the description." Cut points sit in the
# silence of the voice stem (Whisper puts "And" at 859.72, the voice starts at 860.22; silence 859.86-860.22 and 871.92-872.56).
# Only on Shorts that stay under 90 s with it plus the 4 s outro (S1 and S10 would pass 1:30).
CTA = (859.95, 872.20)
