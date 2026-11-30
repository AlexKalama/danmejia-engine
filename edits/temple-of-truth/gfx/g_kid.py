"""Dynamic text (alpha, left third): LIKE IT'S A / LITTLE KID / LOOKING FOR / Love (Bodoni-H yellow key) -- each word on its spoken time."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from ovl_dm import *
def build(name="kid"):
    c = Cue(name); t = times(c, "like it's a little kid looking for love")
    rows = [[("LIKE", "yu", 80, "w", t[0], 0), ("IT’S", "yu", 80, "w", t[1], 0), ("A", "yu", 80, "w", t[2], 0)],
            [("LITTLE", "yu", 92, "w", t[3], 0), ("KID", "yu", 92, "w", t[4], 0)],
            [("LOOKING", "yu", 70, "w", t[5], 0), ("FOR", "yu", 70, "w", t[6], 0)],
            [("Love", "bh", 160, "y", t[7], 1)]]
    kin_build(name, rows, 4.5)
if __name__ == "__main__":
    build(); run("kid")
