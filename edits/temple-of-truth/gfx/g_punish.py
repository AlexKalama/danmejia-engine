"""Dynamic text (alpha, left third): PEOPLE / Punish (Bodoni-H yellow key) / THEMSELVES -- each word on its spoken time."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from ovl_dm import *
def build(name="punish"):
    c = Cue(name); t = times(c, "people punish themselves")
    rows = [[("PEOPLE", "yu", 110, "w", t[0], 0)],
            [("Punish", "bh", 120, "y", t[1], 1)],
            [("THEMSELVES", "yu", 74, "w", t[2], 0)]]
    kin_build(name, rows, 3.75)
if __name__ == "__main__":
    build(); run("punish")
