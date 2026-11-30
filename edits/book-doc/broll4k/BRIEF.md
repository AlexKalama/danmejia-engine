# B-roll sourcing brief (book documentary "Why Your Mind Always Wants More")

A faceless, cinematic, premium YouTube documentary (Dan Mejia's book series: Buddhist wisdom / psychology of wanting more).
Look: filmic, moody-to-warm, shallow depth of field, real people acting naturally, golden hour / window light / night city.
The editor grades everything with a warm filmic grade and adds slow push-ins, so clean, well-lit, well-composed footage matters most.

## The client's rules (verbatim intent)
- Every shot is in context of the exact words spoken over it (`said` in your job file). Literal and emotional fit both count.
- Favour CINEMATOGRAPHY: pick the shot that looks like a film, not the first match. Beautiful light, composition, depth, motion.
- Must be 4K (3840x2160 available). Horizontal. Real footage (no animation, no CGI look, no green screen).
- No cheesy stock acting (fake cheering, thumbs up, corporate handshakes), no visible brand logos / car badges, no text, no watermark-like overlays.
- Not necessarily slow motion, but calm, clean camera work. No shaky handheld unless intentional and smooth.
- Clip length at least `dur` + 2 s of usable footage.
- Never pick a stock id listed in `broll4k/used_stock_ids.json` or one already chosen by you for another slot.

## How to choose (per slot)
1. `mcp__storyblocks__search_videos` with quality "4K", orientation "horizontal", content_type "footage", results_per_page 20-30, `required_keywords` = the main subject noun. Try 2-3 phrasings.
2. Download candidate THUMBNAILS (thumbnail_url, free, no licence) with curl into `broll4k/cands/<slot>/NN.jpg`, build one contact sheet with ffmpeg
   (`~/.local/bin/ffmpeg -i NN.jpg ... -filter_complex ... tile`) labelled with the index, and LOOK at it with the Read tool. Choose the most cinematic fitting one.
   If unsure between two, grab a frame from the watermarked 360p preview (`preview_urls._360p`) to check motion/composition.
3. Confirm 4K with `mcp__storyblocks__get_stock_item_details` (extended=download_formats): needs MP4 `_2160p`.
4. License + download ONLY the chosen clip: `mcp__storyblocks__get_download_url` (contentClass videos). The client asked for these downloads.
   Use the MP4 2160p URL exactly as returned (do not alter it) with `curl -L -o broll4k/<slot>.mp4 "<url>"`.
   If MP4 2160p is not in the response, take the 4K MOV and convert: `~/.local/bin/ffmpeg -i in.mov -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -an broll4k/<slot>.mp4`, delete the mov.
5. ffprobe it (`~/.local/bin/ffprobe`) for width/height/fps/duration. Look at 3 frames from the clip (ffmpeg -ss, scaled to 640 wide) to set
   `usable_window_s` (the steadiest, best-looking stretch, at least dur+1 s long) and `subject_x` (0-1 horizontal position of the subject).
6. Delete the thumbnails folder of the slot when done. Keep disk use small: never download previews in full or more than the one chosen clip.

## Output
Write `broll4k/manifest_<job>.json`: a list of
`{"slot","stock_id","title","details_url","file":"<abs path>","width","height","fps","duration","usable_window_s":[a,b],"subject_x","mood","notes"}`
(notes: one line on what the shot shows and why it fits). Return a short summary: slots done, any slot where nothing good enough existed
(say what you used instead), and total MB downloaded. Do not touch any other files.
