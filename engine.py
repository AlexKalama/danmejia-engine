#!/usr/bin/env python3
"""DanMejia engine - one entry point: `py <folder>/engine.py <command>`, from any folder.

  doctor             every tool, key and input: ok / FIX / optional
  setkey gemini|typesafe|elevenlabs   save an API key (asks for it, hides what you type)
  all                the whole learning pipeline, resumable: instagram -> catalogue -> thumbs -> stats ->
                     library -> broll -> mind
  catalogue [--only NAME] [--limit N]   full-catalogue creator-teardown for every source in config.json
  stats              data/stats.csv + data/report.md ("what scaled"), merges Studio/Insights CSVs
  thumbs             YouTube thumbnails + measured anatomy + winner/rest montages
  thumbnail <video> "<2-4 words>" [--out f.jpg]   a thumbnail from a finished render
  library            library/: SFX kit by kind, music refs, VFX examples, graphics index
  broll              library/broll/: every non-talking shot + your own clips, searchable
  broll-search "<words>" [--n 10]       find B-roll for a line of script
  mind               mind/: the linked knowledge vault (feed it to /graphify)
  instagram          Instagram: instaloader if config instagram.login is set (run it once in your own
                     terminal - it asks for the password and saves the session), else the Meta export
  day [--n 30]       today's factory plan: out/<date>/plan.md + briefs to fill and run
  storyblocks search "<words>" | storyblocks get <id>   stock B-roll into the same library
  selfcheck          offline checks of this engine's own logic

Everything that measures or edits video is NextWork's ai-video-editor (vendor/, MIT),
run unchanged; this engine runs it over the whole catalogue and adds the layers it
does not have. See START_HERE.md.
"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = Path(os.environ.get("AI_EDITOR_HOME", "").strip() or Path.home() / ".ai-video-editor")
VPY = HOME / "venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

# numpy / OpenCV / Pillow live in the editor's venv; re-launch there so one command works everywhere
if VPY.exists() and Path(sys.executable).resolve() != VPY.resolve() and sys.argv[1:2] not in (["doctor"], ["setkey"]):
    sys.exit(subprocess.call([str(VPY), str(Path(__file__).resolve()), *sys.argv[1:]]))


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    opt = lambda name, default=None: rest[rest.index(name) + 1] if name in rest else default
    sys.path.insert(0, str(HERE))
    if cmd == "doctor":
        from engine import doctor
        return doctor.main()
    if cmd == "setkey":
        # the editor stores keys itself; this only saves typing the long vendor path
        plug = HERE / "vendor" / "ai-video-editor" / "plugins"
        which = (rest or ["gemini"])[0]
        if which not in ("gemini", "typesafe", "elevenlabs"):
            print("usage: engine.py setkey gemini|typesafe|elevenlabs")
            return 2
        return subprocess.call([sys.executable, str(plug / "ai-editor" / "skills" / "setup" / "scripts" / "setup.py"),
                                "setkey", which])
    if cmd == "selfcheck":
        from engine import selfcheck
        return selfcheck.main()
    if cmd == "catalogue":
        from engine import catalogue
        return catalogue.main(opt("--only"), opt("--limit"))
    if cmd == "stats":
        from engine import stats
        return stats.main()
    if cmd == "thumbs":
        from engine import thumbs
        return thumbs.main()
    if cmd == "thumbnail":
        from engine import thumbs
        thumbs.make(rest[0], rest[1] if len(rest) > 1 else "", opt("--out"))
        return 0
    if cmd == "library":
        from engine import library
        return library.main()
    if cmd == "broll":
        from engine import broll
        return broll.main()
    if cmd == "broll-search":
        from engine import broll
        for c in broll.search(rest[0], int(opt("--n", 10))):
            print(f'{c["id"]:40} {c["dur"]:5.1f}s  {c["owner"]:7} {" ".join(c.get("auto", []))}  {c["file"]}')
        return 0
    if cmd == "mind":
        from engine import mind
        return mind.main()
    if cmd == "instagram":
        from engine import fetch
        fetch.instagram()
        fetch.own()
        return 0
    if cmd == "day":
        from engine import factory
        return factory.day(int(opt("--n", 0)) or None)
    if cmd == "storyblocks":
        from engine import storyblocks
        return storyblocks.cli(rest)
    if cmd == "all":
        from engine import broll, catalogue, fetch, library, mind, stats, thumbs
        fetch.instagram()   # first: instaloader adds every reel link the catalogue then tears down
        fetch.own()
        catalogue.main(opt("--only"), opt("--limit"))
        thumbs.main()   # before stats: it saves the info JSON that carries upload dates
        stats.main()
        library.main()
        broll.main()
        mind.main()
        print("\nAll stages done. Next: open START_HERE.md section 'After the pipeline'.")
        return 0
    print(f"unknown command {cmd!r}\n{__doc__}")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) or 0)
