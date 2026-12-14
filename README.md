# Delulu

Delulu is an agent skill for finding ambitious improvements, testing the strongest ideas and delivering changes that a project owner can try locally.

## Try v5 on another project

Open the target project in a fresh agent session. Attach the handoff ZIP and ask the agent to unpack it and follow [the handoff](delulu-v5-handoff.md). The full trial calls for 20 specialists in bounded waves and allows local changes. Review the handoff before starting it.

To build the handoff from this checkout, run

```sh
mkdir -p dist
git archive --format=zip --output=dist/delulu-v5-handoff.zip HEAD delulu delulu-v5-handoff.md
```

This packages the last commit. The local copies in `dist/` are snapshots.

## Work on Delulu

Start with [the skill](delulu/SKILL.md). The source lives in `delulu/`. Edits here leave the installed Codex skill unchanged.

Run **Test Delulu** in T3 or use the commands below with Python 3.9+, SQLite and Git.

```sh
python3 -B test_scheduler.py
python3 -B test_v5.py
python3 -B smoke.py
python3 -B regression.py
```

The two v4 ZIPs are test fixtures. [Field notes](FIELD.md) cover the optional Katamari replay and what remains to be validated.
