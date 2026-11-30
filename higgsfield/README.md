# Higgsfield hook (not connected yet)

When a B-roll line has no match in `library/broll` or Storyblocks, the factory writes a job instead of
guessing a shot. Jobs accumulate in `out/<date>/higgsfield_jobs.jsonl`, one JSON object a line:

```json
{"piece": "2026-10-11-broll-03", "line": "you wake before the sun", "seconds": 2.5,
 "aspect": "9:16", "prompt": "slow push-in on a still lake at blue hour, mist, a single lit window",
 "style_refs": ["library/vfx/zoom-push/", "library/styles/danfreemind/look.md"],
 "grade": "cool, low saturation, soft contrast (STYLE_BIBLE.md > Grade)"}
```

`prompt` is written by Claude from the script line plus the STYLE_BIBLE's grade and camera rules;
`style_refs` point at measured examples, not at any one video to copy.

## To connect

1. Add Higgsfield's MCP server or API key (when available) to Claude Code - keys in your own terminal,
   never in the chat.
2. Tell Claude: "run the higgsfield jobs for <date>". It submits each job, saves results to
   `library/broll/higgsfield/<job>.mp4`, adds them to `library/broll/index.json` with the line's words
   as tags, and re-runs style-edit's visuals step for the pieces that were waiting.
3. Thumbnails can go the same way: a job with `"aspect": "16:9", "kind": "thumbnail"` and the
   STYLE_BIBLE thumbnail spec as the prompt.
