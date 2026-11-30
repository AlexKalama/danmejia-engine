"""Shanghai Shorts (Dan 2026-11-18: build 1-6, non-monk dynamic captions, everything else as the long-form).
pieces: ("lf", clip, long-form seg start a, {opts})  reuse an approved long-form segment; opts a/b = exact raw times,
        a_word/b_word = word start / end hints snapped into real silence on the waveform
cuts:   (clip, phrase, hint, offset s, duration s, source)   source = ("turn", yaw, pitch, vfov) | ("broll", key, ss) | ("tunnel", raw_a)
beats:  long-form motion-graphics beats re-timed to the Short (mg2_build), cropped and laid in the top band
giant:  (WORD, clip, phrase, hint)  the giant Archivo word behind Dan, on the first word of the phrase
emph:   phrases set as the yellow emphasis line of the dynamic captions"""

SHORTS = {
 "1": dict(
    title="Everything Has a Checkout Date",
    pieces=[("lf", "05", 16.80, {"a": 20.40, "b": 28.29}), ("lf", "05", 29.08, {"b": 49.82}),
            ("lf", "05", 51.84, {"a": 51.86, "b": 68.30}), ("lf", "05", 64.39, {"a": 68.80, "b": 83.46}), ("lf", "05", 85.74, {"a": 85.44, "b": 103.97})],   # Dan: only repeats and long silences are cut
    cuts=[      # (Dan: "time is just going so fast - I'm not in frame") he stays on camera there; the skyline cutaway is gone
          ("05", "this is going to change", 87, -.1, 3.0, ("broll", "day_to_night_timelapse", 3.0)),   # the same skyline changing, day to night
          ("05", "just live in the present moment", 96, .1, 3.2, ("broll", "walking_free", 5.0, .86))],
    beats=["days", "checkout"],
    giant=("CHECKOUT DATE", "05", "check how date", 21),
    emph=["checkout date", "check how date", "time", "so fast", "limited time", "30 days", "15 days", "one week", "same way", "in life",
          "apartment", "relationship", "present moment", "be here", "change", "go away", "checkout day"],
    music=("CHERUBIM.mp3", 4.0)),
 "2": dict(
    title="You Don't Have To. You Get To.",
    pieces=[("lf", "07", 105.67, {"a": 106.06}), ("lf", "07", 116.21, {"a": 113.96, "b": 124.27}), ("lf", "07", 124.49, {"b_word": 145.95}),
            ("lf", "07", 178.60, {"a": 179.74, "b": 228.35})],     # ends on "reframe this as a positive thing" (complete; under 90 s)
    cuts=[("07", "it's 12 hours in a plane", 115, 0, 2.6, ("broll", "plane_above_clouds_window", 1.0)),
          ("07", "probably I will be sleeping", 140, 0, 3.0, ("broll", "sleeping_on_plane", 1.0)),
          ("07", "complaining about the weather", 187, 0, 2.8, ("broll", "rain_window", 4.3)),
          ("07", "you get to use your body", 220, 0, 3.2, ("turn", 3.0, 3.0, 100)),
          ("07", "you get to see", 223, 0, 3.4, ("turn", -150.0, 3.0, 92))],
    beats=["dallas", "getto"],
    giant=("12 HOURS", "07", "12 hours because", 121),
    emph=["complaining", "12 hours", "unbelievable", "different city", "root of things", "raining", "magical", "reframe", "get to",
          "alive", "explore", "positive", "Shanghai"],
    music=("Warm Sunday.mp3", 0.0)),
 "3": dict(
    title="Be Your Own Best Friend",
    pieces=[("lf", "12", 72.54, {"b": 121.59}), ("lf", "12", 144.01, {"a_word": 142.92, "b": 152.76}),
            ("lf", "12", 160.94, {"a": 168.40, "b": 172.88}), ("lf", "12", 173.33, {"a": 174.04, "b": 187.65})],
    cuts="tunnel",          # the ride: light show where the car is black, Dan where he is readable (as the long-form)
    beats=[],
    giant=("BEST FRIEND", "12", "your own best friend", 81),
    emph=["bored", "alone", "best friend", "anybody else", "self-talk", "games", "boring", "weird", "illusions", "attention", "rumination",
          "reality", "present moment", "not here", "meditate", "losing power", "not you", "come back", "beautiful things"],
    music=("Organlight Silences.mp3", 0.0)),
 "4": dict(
    title="How to Pay in China",
    pieces=[("lf", "08", 0.61), ("lf", "08", 31.98, {"a_word": 35.86, "b": 38.93}), ("lf", "08", 40.61, {"a": 41.02, "b": 76.70}),
            ("lf", "08", 81.22, {"b": 101.95}), ("lf", "08", 84.03, {"a": 102.30, "b": 106.86}), ("lf", "08", 119.26, {"a": 119.80, "b": 143.51})],
    squeeze=.6,     # the waiting while he pays: pauses over 0.6 s shortened (the rest of the Shorts use 0.85 s)
    cuts=[("08", "you get to Alipay", 42, -.1, ("08", 61.58), ("hold", 60.0, -14.0, 104, 57.0, 96, "full/qa/shop_track.json", 39.72)),   # the payment: one held view of the stall, locked
          ("08", "you can use your u.s credit card", 84, 0, 3.0, ("broll", "credit_card_phone", 0.4)),
          ("08", "anything above 200 yuan", 131, 0, 2.6, ("broll", "yuan_notes", 1.0))],
    beats=["alipay1", "alipay2", "fee3", "tip"],
    giant=("PAYMENT", "08", "the deal with the payment", 2),
    emph=["payment", "how much", "Alipay", "QR code", "security code", "credit card", "two-step verification", "ID", "three percent", "not that bad",
          "illusions of the mind", "200 yuan", "a fee", "split the payments", "tip of the day", "wisdom of the day"],
    music=("SKY DADDY.mp3", 8.0)),
 "5": dict(
    title="The Apps You Need in China",
    pieces=[("lf", "07", 1.06, {"b": 29.86}), ("lf", "07", 33.24, {"a": 32.90, "b": 37.71}), ("lf", "03", 0.20, {"a_word": 4.68, "b": 14.40}), ("lf", "03", 31.76, {"a": 32.355}),
            ("lf", "03", 49.46, {"a": 57.46, "b": 59.16}), ("lf", "03", 49.46, {"a": 59.40, "b": 61.46}), ("lf", "03", 61.94, {"a": 62.00, "b": 62.88}),
            ("lf", "03", 62.98, {"b": 67.40}), ("lf", "03", 49.46, {"b": 56.88})],     # only the "you you" stutter and the "uh"s go
    cuts=[("03", "you can get mate one", 38, 0, 2.6, ("broll", "food_delivery_scooter", 3.0)),
          ("03", "really brand new cars", 63, 0, 3.0, ("broll", "luxury_ev_night", 2.0))],
    beats=["amap"],
    giant=None,          # the Amap phone ("regular maps don't work here") carries the hook; a giant word under it was clutter
    emph=["regular maps", "Google Maps", "don't work", "Amap", "Amaps", "Uber", "savior", "everywhere", "pretty easy", "DiDi", "Alipay", "Uber Eats",
          "so easy", "cheap", "premium", "brand new cars", "luxury"],
    music=("Velvet Circuit.mp3", 0.0)),
 "6": dict(
    title="24 Hours in Shanghai",
    pieces=[("lf", "13", 26.69, {"a_word": 50.30, "b": 55.66}), ("lf", "06", 10.47, {"b": 14.58}), ("lf", "06", 15.43, {"a": 15.54}), ("lf", "06", 19.43, {"b_word": 29.30}),
            ("lf", "09", 5.97), ("lf", "10", 0.00), ("lf", "10", 8.59), ("lf", "11", 9.59, {"b": 19.09}), ("lf", "12", 22.65, {"b": 27.70}), ("lf", "13", 1.58, {"b": 7.66}), ("lf", "13", 26.69, {"a": 38.98, "b_word": 48.80}), ("lf", "02", 5.09, {"b_word": 16.40})],
    cuts=[("06", "skyline", 16, 0, 3.2, ("pov", 6.0, 96)),
          ("09", "the Bund Sightseeing Tunnel", 6, -.5, 1.8, ("tilt", 116.0, 113.0, 24.0, 15.0, 100)),      # the entrance: the 外滩观光隧道 sign over the door, tilting down to the 入口 pillar
          ("11", "This is like an underwater tunnel", 10, 0, 3.4, ("tunnel", 40.0)),
          ("12", "So right now we're crossing underwater", 22, 0, 4.0, ("tunnel", 30.0)),
          ("13", "about to go up to the tower", 4, 0, 2.8, ("broll", "oriental_pearl_tower_day", 8.0)),
          ("13", "and then going to the garden", 44, 0, 2.6, ("broll", "yuyuan_night_a", 2.0)),
          ("02", "Just look at this.", 5, 0, 2.6, ("pov", 4.0, 96)),
          ("02", "the lights are always on point", 13, 0, 2.8, ("pov", 8.0, 98))],
    beats=["route", "price", "pudong"],
    giant=("24 HOURS", "13", "24 hours", 51),
    emph=["24 hours", "highly recommend", "boardwalk", "skyline", "futuristic", "tunnel", "other side", "sightseeing tunnel", "Bund Sightseeing Tunnel",
          "50 yuan", "seven dollars", "underwater tunnel", "Pudong", "the tower", "garden", "one day", "so beautiful", "so insane", "lights", "on point"],
    music=("Warm Arpeggio.mp3", 0.0)),
}
