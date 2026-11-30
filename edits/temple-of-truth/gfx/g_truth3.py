"""TRUTH 03 chapter card (alpha, top-left): EVERYTHING IS Connected. Built by ovl_dm.truth (label on 'third', words on their spoken times)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from ovl_dm import *
ROWS = [[("EVERYTHING","ar","w",0),("IS","ar","w",0)],[("Connected","bh","y",1)]]
if __name__ == "__main__":
    truth("truth3", 3, "third", ROWS); run("truth3")
