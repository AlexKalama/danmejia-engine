---
name: drive-intake
description: Classify one new Dan Mejia source video from Google Drive into exactly one kind - vlog360, interview, meditation, talk, book_doc or broll - from its file name, container metadata (ffprobe) and word-timed transcript, so the dan-autopilot skill can route it to the right recipe. Use on the autopilot server during MODE=plan, or on the Mac whenever someone asks "what kind of video is this", "which recipe fits this file" or drops a raw file without saying what it is.
---

# Drive intake: what kind of source is this?

Output: one kind, a confidence, and one sentence of reasons. On the server, record it with
`python3 .claude/skills/dan-autopilot/scripts/autopilot.py set-kind --kind <kind>`.

## Evidence, cheapest first
1. **File name and extension** (`sources.title`). `.insv` = raw Insta360. Words like
   "meditation", "guided", "breath", "interview", "podcast", "Luang Pi", "monk", "chapter",
   "book", "broll", "b-roll" are strong hints, never proof on their own.
2. **ffprobe** of the original. On the server it lives in R2: decide from the transcript first and
   fetch it (`autopilot.py get --key <original_key> --out $DAN_WORK_DIR/original.<ext>`) only when you must:
   2:1 equirectangular (5760x2880, 3840x1920) = a 360 export; dual fisheye streams = raw `.insv`;
   no audio stream = B-roll; vertical 9:16 = already a Short/Reel (treat as `talk` and chop little).
3. **Transcript** (`$DAN_WORK_DIR/transcript.json`): speech share of the duration, how many
   voices take turns, pace in words per minute, length of the pauses, what is said.

## Decision table
| kind | the signs | recipe it goes to |
|---|---|---|
| `vlog360` | `.insv`, 2:1 or dual-fisheye video, walking/travel talk, places named, ambient noise | `dan-masterpiece-edit` (+ `dan-shorts-chop`); raw `.insv` cannot be stitched on the server |
| `interview` | two or more voices taking turns, questions and answers, a monk or guest, Dan asking short questions | `dan-cinematic-edit` (+ `dan-shorts-chop` interview route) |
| `meditation` | one calm voice, slow pace (under ~110 wpm), long pauses (10 %+ silence in 3 s+ gaps), "breathe", "notice", "let go", "bring your attention" | `dan-guided-meditation` |
| `talk` | one voice, normal pace, Dan to camera, a lecture, Q&A, a story; the default for speech | `dan-shorts-chop` |
| `book_doc` | narration read from a text (no "um", even pace), chapters, "in this chapter", the book's title; usually voice-over with no face | `dan-book-doc` |
| `broll` | under ~5 % of the duration is speech, or no audio stream | nothing to plan; report it |

Ties: monk + Dan in dialogue beats everything = `interview`. A guided practice inside a longer
talk: if more than half is the practice, `meditation`, else `talk` (and plan a meditation Short
from the practice part). Unsure between `talk` and `interview`: count speaker turns; more than
10 back-and-forth turns = `interview`.

## Report
`{"kind": "interview", "confidence": 0.8, "why": "two voices, 46 turns, monk named Luang Pi River in the title"}`
Low confidence (under 0.6) is fine: pick the most likely kind, say why, and the plan's
`notes` tells Dan which way you went.

## Pitfalls
- Never trust the file name alone: Dan names files fast ("final final 2.mp4").
- A 360 file that is already a flat export (16:9, 3840x2160) is `vlog360` but plannable.
- Do not classify by duration only: a 15-minute talk and a 15-minute meditation look the same.
