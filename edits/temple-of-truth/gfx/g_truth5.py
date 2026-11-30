"""TRUTH 05 chapter card (alpha, top-left): WE ARE ALL / THE Same. Built by ovl_dm.truth (label on 'fifth', words on their spoken times)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from ovl_dm import *
ROWS = [[("WE","ar","w",0),("ARE","ar","w",0),("ALL","ar","w",0)],[("THE","ar","w",0),("Same","bh","y",1)]]
if __name__ == "__main__":
    truth("truth5", 5, "fifth", ROWS, out_lead=.65); run("truth5")
