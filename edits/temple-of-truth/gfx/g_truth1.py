"""TRUTH 01 chapter card (alpha, top-left): EVERYTHING IS / Impermanent. Built by ovl_dm.truth (label on 'first', words on their spoken times)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from ovl_dm import *
ROWS = [[("EVERYTHING","ar","w",0),("IS","ar","w",0)],[("Impermanent","bh","y",1)]]
if __name__ == "__main__":
    truth("truth1", 1, "first", ROWS); run("truth1")
