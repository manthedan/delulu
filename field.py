"""Read-only replay of the Katamari v4 campaign on this machine."""

from pathlib import Path
import json
import sys
from copy import deepcopy

sys.path.insert(0, str(Path(__file__).resolve().parent / "delulu/scripts"))
from schedule import plan

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "projects/katamari"
evidence = root / ".agent-logs/delulu-v4-20261212"
final = json.loads((evidence / "plan.json").read_text())
events = [json.loads(line) for line in (evidence / "timeline.jsonl").read_text().splitlines()]
report = plan(final, root)
assert report["verified"] == events[-1]["output"]["verified"]
print("Final accepted snapshot", report["head"], len(report["verified"]), "verified entries")
alias = "node_modules/.bin/vite"
real = "node_modules/vite/bin/vite.js"
assert (root / alias).samefile(root / real)
sample = dict(
    base="A",
    slots=2,
    bets=[dict(id=k, at="A", reads=[], writes=[path]) for k, path in [("link", alias), ("target", real)]],
)
assert len(plan(sample)["wave"]) == 2
resolved = plan(sample, root)
assert resolved["wave"] == ["link"]
print("Real symlink dry run", resolved["why"])


def stage(n):
    # Reconstruct prior states from the recorded timeline. Use the final scopes
    # and truncate history. The exact intermediate input plans weren't captured.
    snap = deepcopy(final)
    snap["slots"] = 3
    snap["changes"] = snap["changes"][:n]
    at = {}
    for e in events:
        op, *args = e["command"]
        if op == "active":
            actors = args
        if op == "accept":
            at.update(dict.fromkeys(actors, args[0]))
            if args[0] == snap["changes"][-1]["rev"]:
                break
        if op == "refresh":
            for key in args:
                if key in at:
                    at[key] = e["output"]["head"]
    snap["bets"] = snap["bets"][:10]
    for b in snap["bets"]:
        b.update(
            at=at.get(b["id"], snap["changes"][-1]["rev"]), state="verified" if b["id"] in at else "pending"
        )
    return snap


four = stage(4)
res = plan(four, root)
assert res["retest"] == events[12]["output"]["retest"], res
assert not res["wave"]
print("Reconstructed wave four", res["why"]["races"])
assert "scripts/home/service.ts" in res["why"]["races"][0]

two = stage(2)
bets = {b["id"]: b for b in two["bets"]}
# Replay the documented ordering using a reconstruction of the original graph.
bets["reset"]["after"] = ["simulation"]
bets["invites"]["after"] = ["seats", "simulation"]
two["bets"] = [
    bets[k]
    for k in (
        "footprints",
        "seats",
        "starts",
        "simulation",
        "reset",
        "invites",
        "races",
        "art",
        "integration",
    )
]
res = plan(two, root)
print("Reconstructed reset-first plan", res["wave"], "alternative", res["alternative"])
assert res["wave"] == events[6]["output"]["wave"]
assert set(res["alternative"]) == {"races", "art"}
print("Verification-only scenario")
for f in ("src/game/renderWorld.ts",):
    bets["simulation"]["reads"].remove(f)
    bets["simulation"].setdefault("verify_reads", []).append(f)
res = plan(two, root)
print("With renderer isolated for final verification", res["wave"], res["waiting"])
assert len(res["wave"]) == 3 and "reset" in res["wave"]
