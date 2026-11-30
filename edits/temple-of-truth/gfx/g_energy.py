"""Dynamic text (alpha, left third): YOUR ENERGY / FLOWS / WHERE / Attention (Bodoni-H yellow key) / GOES. -- each word on its spoken time."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from ovl_dm import *
def build(name="energy"):
    c = Cue(name); t = times(c, "your energy flows where attention goes")
    rows = [[("YOUR", "yu", 66, "w", t[0], 0), ("ENERGY", "yu", 66, "w", t[1], 0)],
            [("FLOWS", "yu", 124, "w", t[2], 0)],
            [("WHERE", "yu", 66, "w", t[3], 0)],
            [("Attention", "bh", 92, "y", t[4], 1)],
            [("GOES.", "yu", 66, "w", t[5], 0)]]
    kin_build(name, rows, 2.25)
if __name__ == "__main__":
    build(); run("energy")
