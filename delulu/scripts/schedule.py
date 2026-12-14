"""Plan the next implementation wave. No file writes or worker launches."""

import argparse
import json
import sys
from graphlib import TopologicalSorter
from pathlib import Path
from unicodedata import normalize


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, required, optional=()):
    require(
        isinstance(obj, dict) and set(required) <= obj.keys() <= set(required).union(optional),
        f"Expected {required} with optional {optional}, got {obj!r}",
    )


def label(value):
    return isinstance(value, str) and value and value.strip() == value and "\0" not in value


def names(items):
    require(
        isinstance(items, list) and all(map(label, items)) and len(items) == len(set(items)),
        f"Expected distinct nonempty names, got {items!r}",
    )
    return items


def canonical(item):
    return normalize("NFC", item.casefold())


def project_root(path):
    root = Path(path).resolve(strict=True)
    require(root.is_dir(), "Root must be a directory")
    return root


def resources(items, root=None):
    result = set()
    for item in names(items):
        if item != "*":
            require(
                not set(item.split("/")) & {"", ".", ".."} and not any(c in item for c in "\\*?[]"),
                f"Use project-relative paths or shared names, got {item!r}",
            )
        result.add(canonical(item))
        if root is not None and item != "*" and not item.startswith("@"):
            # Keep both spellings. Editing a symlink itself can invalidate a reader.
            target = (root / item).resolve()
            require(
                target != root and root in target.parents, f"Alias leaves project or targets root: {item}"
            )
            result.add(canonical(target.relative_to(root).as_posix()))
    return result


def covers(parent, child):
    return parent == "*" or (child + "/").startswith(parent + "/")


def clashes(a, b):
    return sorted({(x, y) for x in a for y in b if covers(x, y) or covers(y, x)})


def rank_options(ready, slots, exclusive, conflicts, lengths):
    def pack(order):
        wave = []
        for key in order:
            if len(wave) >= slots:
                break
            if key in exclusive:
                if not wave:
                    return [key]
                continue
            if not conflicts[key].intersection(wave):
                wave.append(key)
        return wave

    wave = pack(ready)
    if not wave or wave[0] in exclusive or len(wave) == slots:
        return wave, []
    # Try each first writer, then prefer less contention and deeper dependency chains.
    candidates = sorted(
        (k for k in ready if k not in exclusive), key=lambda k: (len(conflicts[k]), -lengths[k])
    )
    best = max(
        (pack([k] + [j for j in candidates if j != k]) for k in candidates),
        key=lambda w: (len(w), sum(lengths[k] for k in w)),
    )
    return wave, best if len(best) > len(wave) else []


def plan(snapshot, root=None):
    if root is not None:
        root = project_root(root)
    fields(snapshot, ("base", "slots", "bets"), ("changes",))
    slots = snapshot["slots"]
    require(type(slots) is int and slots >= 0, "slots must be a nonnegative integer")
    require(label(snapshot["base"]), "Missing baseline")
    revisions = {snapshot["base"]: 0}
    changes = []
    require(isinstance(snapshot.get("changes", []), list), "changes must be a chronological list")
    for entry in snapshot.get("changes", []):
        fields(entry, ("rev", "writes"))
        rev = entry["rev"]
        require(
            label(rev) and rev not in revisions and entry["writes"],
            "Expected new revision and affected resources",
        )
        changes.append(resources(entry["writes"], root))
        revisions[rev] = len(changes)

    bets, reads, writes, proof, needs, at, states = {}, {}, {}, {}, {}, {}, {}
    require(isinstance(snapshot["bets"], list), "bets must be a ranked list")
    for bet in snapshot["bets"]:
        fields(
            bet,
            ("id", "at", "reads", "writes"),
            ("after", "exclusive", "state", "record", "verify_reads", "outputs", "minutes"),
        )
        key = bet["id"]
        require(label(key) and key not in bets, f"Duplicate or missing bet {key!r}")
        require(label(bet["at"]) and bet["at"] in revisions, f"Unknown revision for {key}")
        require(type(bet.get("exclusive", False)) is bool, f"Invalid exclusive flag for {key}")
        require(
            type(bet.get("minutes", 1)) is int and bet.get("minutes", 1) > 0, "Use positive integer minutes"
        )
        bets[key] = bet
        at[key] = revisions[bet["at"]]
        states[key] = bet.get("state", "pending")
        require(
            states[key] in ("pending", "verified", "active", "interrupted", "retired"),
            f"Unknown state for {key}",
        )
        reads[key] = resources(bet["reads"], root)
        writes[key] = resources(bet["writes"], root)
        proof[key] = resources(bet.get("verify_reads", []), root)
        require(writes[key], f"{key} needs a write scope, use * if unknown")
        outputs = resources(bet.get("outputs", []), root)
        require(not any(x == "*" or x.startswith("@") for x in outputs), "Declare concrete generated paths")
        writes[key].update(outputs)
        needs[key] = names(bet.get("after", []))
    for key, deps in needs.items():
        require(set(deps) <= bets.keys(), f"Unknown prerequisite for {key}")

    order = list(TopologicalSorter(needs).static_order())
    verified, refresh, retest, waiting, hold, why = set(), {}, {}, {}, {}, {}
    for key in order:
        state = states[key]
        if state in ("active", "interrupted"):
            hold[key] = state
            why[key] = [f"{key} is {state}, reconcile before dispatch"]
            continue
        if state == "retired":
            why[key] = [f"{key} retired without satisfying prerequisites"]
            continue
        deps = [d for d in needs[key] if d not in verified]
        if deps:
            waiting[key] = {"after": deps}
            why[key] = [f"{key} → {why[d][0] if d in why else d + ' pending'}" for d in deps]
            continue
        # Preserve transitive implementation dependencies. Proof-only inputs are
        # consumed during the serial validation phase after all writers stop.
        for dep in needs[key]:
            reads[key].update(reads[dep], writes[dep])
        touched = set().union(*changes[at[key] :])
        affected = sorted({x for x, _ in clashes(touched, reads[key] | writes[key] | proof[key])})
        newer = [d for d in needs[key] if at[d] > at[key]]
        if affected or newer:
            target = retest if state == "verified" else refresh
            target[key] = {"changed": affected, "newer": newer}
            why[key] = [f"{key} → {x} changed since {bets[key]['at']}" for x in affected]
            why[key].extend(f"{key} → {d} verified later at {bets[d]['at']}" for d in newer)
        elif state == "verified":
            verified.add(key)

    # Longest outstanding prerequisite chain, ignoring contention and verification time.
    pending = [k for k in order if k not in verified and states[k] != "retired"]
    timed = all("minutes" in bets[k] for k in pending)
    lengths, paths = {}, {}
    for key in reversed(pending):
        child = max((k for k in lengths if key in needs[k]), key=lengths.get, default=None)
        lengths[key] = (bets[key]["minutes"] if timed else 1) + lengths.get(child, 0)
        paths[key] = [key] + paths.get(child, [])
    start = max(lengths, key=lengths.get, default=None)
    critical = {
        "path": paths.get(start, []),
        "length": lengths.get(start, 0),
        "unit": "minutes" if timed and pending else "steps",
    }

    exclusive = {k for k, b in bets.items() if b.get("exclusive") or "*" in reads[k] | writes[k]}
    ready = [k for k in bets if states[k] == "pending" and k not in waiting and k not in refresh]
    conflicts = {k: set() for k in ready}
    reasons = {}
    for i, key in enumerate(ready):
        for other in ready[:i]:
            hits = clashes(writes[key], reads[other] | writes[other]) + clashes(reads[key], writes[other])
            if hits:
                conflicts[key].add(other)
                conflicts[other].add(key)
                reasons[key, other] = [x if x == y else f"{x} / {y}" for x, y in hits]
    wave, alt = rank_options(ready, 0 if hold else slots, exclusive, conflicts, lengths)
    for key in ready:
        if key in wave:
            continue
        if hold:
            waiting[key] = "reconcile active or interrupted work"
            why[key] = [f"{key} → {why[k][0]}" for k in hold]
        elif wave and (key in exclusive or wave[0] in exclusive):
            waiting[key] = "exclusive"
            why[key] = [f"{key} must run separately from {wave[0]}"]
        elif conflicts[key].intersection(wave):
            blocked = [k for k in wave if k in conflicts[key]]
            waiting[key] = {"conflicts": blocked}
            why[key] = [
                f"{key} conflicts with {k} on {', '.join(reasons.get((key, k)) or reasons[k, key])}"
                for k in blocked
            ]
        else:
            waiting[key] = "capacity"
            why[key] = [f"{key} waiting for capacity ({len(wave)}/{slots})"]
    return {
        "head": next(reversed(revisions)),
        "wave": wave,
        "exclusive": bool(wave and wave[0] in exclusive),
        "hold": hold,
        "refresh": refresh,
        "retest": retest,
        "waiting": waiting,
        "verified": [k for k in bets if k in verified],
        "retired": [k for k in bets if states[k] == "retired"],
        "why": why,
        "alternative": alt,
        "critical_path": critical,
        "root": str(root) if root else None,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", nargs="?", type=Path)
    parser.add_argument("--root", type=Path, help="Resolve aliases within this project root")
    args = parser.parse_args()
    try:
        snapshot = (
            json.loads(args.snapshot.read_text(encoding="utf-8")) if args.snapshot else json.load(sys.stdin)
        )
        print(json.dumps(plan(snapshot, args.root), indent=2, ensure_ascii=False))
    except (ValueError, TypeError, OSError, RuntimeError) as exc:
        parser.error(str(exc))
