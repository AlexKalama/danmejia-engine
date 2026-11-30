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
 # Dan 2026-11-23: a Short with his self-introduction ("Hey, I'm Dan Mejía"), hook = the film's own question, ends on the definition + book line
 dict(n=11, outro="b", cta=True, title="Why Something Always Feels Missing", parts=[("Why can we finally", "in their circumstances.")]),
]

# Book ending (Dan 2026-11-22): the film's own line "And if you want to go much deeper into these ideas, this entire series comes from my
# book, Your Perception Is F#cking Up Your Life. You can find the book through the link in the description." Cut points sit in the
# silence of the voice stem (Whisper puts "And" at 859.72, the voice starts at 860.22; silence 859.86-860.22 and 871.92-872.56).
# Only on Shorts that stay under 90 s with it plus the 4 s outro (S1 and S10 would pass 1:30).
CTA = (859.95, 872.20)

# Dan 2026-11-22: caption phrases set by meaning for S10 (Drive "6"): " / " = second line (appears on its own first word), *...* = yellow key phrase
SLATE[[x["n"] for x in SLATE].index(10)]["phrases"] = ['So the next time',
    'your mind says: / "I need more…"',
    'pause for a second.',
    'You might / still decide',
    'you want more.',
    'Go build it.',
    'Go create it.',
    'Go experience it.',
    'But first ask:',
    'Is something *actually missing?*',
    'Or did I simply / stop noticing',
    'what is *already here?*',
    'Because maybe / the goal',
    "isn't to abandon / ambition.",
    'Maybe the goal is',
    'to stop sacrificing *today*',
    'for a version / of tomorrow',
    'that your mind / will eventually',
    '*normalize too.*',
    'You can want *more…*',
    'and still appreciate *this.*',
    'You can build / the future…',
    'without treating / the present',
    'like a *waiting room.*',
    'You can chase / the dream…',
    'without making / the dream',
    'a requirement / for peace.',
    'Because sometimes / nothing is missing.',
    'You just / stopped noticing',
    "what's already there.",
    'And this / ordinary day',
    "you're trying / to get through?",
    "This isn't / something standing",
    'between you and *your life.*',
    '*This is your life.*',
    'So look around.',
    "You're here.",
    "You're breathing.",
    'You still have time.',
    "And maybe today / doesn't need",
    'to become / extraordinary',
    'for you to finally / recognize it.',
    'Maybe it already is.']
