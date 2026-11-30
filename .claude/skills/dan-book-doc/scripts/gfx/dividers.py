"""Section dividers (Dan 2026-11-20): the video is ONE chapter of the book, so no "CHAPTER N" cards and no invented titles.
A divider shows only words he is saying, each landing on its spoken word. (role, text, sync phrase):
  pre = small yellow mono line, main = big YU title with the yellow rule, strike = yellow line through the main title."""
DV = {
    "dv_money": [("main", "MORE MONEY", "more money")],
    "dv_relationships": [("main", "RELATIONSHIPS", "relationships")],
    "dv_comparison": [("main", "COMPARISON", "comparison")],
    "dv_wanting": [("main", "STOP WANTING THINGS", "stop wanting things"), ("strike", None, "unrealistic")],
    "dv_look": [("pre", "TRY SOMETHING", "Try something"), ("main", "LOOK AROUND", "Look around")],
    "dv_time": [("pre", "BIGGER THAN MONEY OR POSSESSIONS", "bigger than money"), ("main", "TIME", "time")],
    "dv_problem": [("main", "ANOTHER PROBLEM", "another problem")],
}
