"""TRUTH 04 chapter card (alpha, top-left): YOUR PERSONAL / Development. Built by ovl_dm.truth (label on 'fourth', words on their spoken times)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from ovl_dm import *
ROWS = [[("YOUR","ar","w",0),("PERSONAL","ar","w",0)],[("Development","bh","y",1)]]
if __name__ == "__main__":
    truth("truth4", 4, "fourth", ROWS, after_word="life"); run("truth4")
