"""TRUTH 05 chapter card, 9:16 portrait port (alpha, centred in the top band): WE ARE ALL / THE Same. Built by ovl_dm_p.truth_p (label on 'fifth', words on their spoken times)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from ovl_dm_p import *
ROWS = [[("WE","ar","w",0),("ARE","ar","w",0),("ALL","ar","w",0)],[("THE","ar","w",0),("Same","bh","y",1)]]
if __name__ == "__main__":
    truth_p("truth5", 5, "fifth", ROWS, out_lead=.65); run("truth5_p")
