"""Local campaign journal. Records coordinator decisions and evidence, never executes evidence commands."""

import argparse
import hashlib
import json
import os
import sqlite3
import stat
import subprocess
import time
from pathlib import Path

from schedule import covers, fields, label, names, plan, project_root, require


def git(root, *args):
    return subprocess.check_output(
        [
            "git",
            "--no-optional-locks",
            "--literal-pathspecs",
            "-c",
            "core.fsmonitor=false",
            "-C",
            str(root),
            *args,
        ]
    )


def inventory(root, bets):
    # Include staged-only edits, existing dirty files, untracked files, and
    # explicitly named ignored outputs. Never dereference a leaf symlink.
    require(git(root, "rev-parse", "--show-prefix") == b"\n", "Use the Git workspace root")
    index = {}
    for line in git(root, "ls-files", "--stage", "-z").split(b"\0"):
        if not line:
            continue
        meta, path = line.split(b"\t", 1)
        require(
            meta.endswith(b" 0") and not meta.startswith(b"160000 "),
            "Resolve conflicts or use a project without submodules",
        )
        index[os.fsdecode(path)] = meta.decode()
    files = set(index)

    def others(*options):
        files.update(
            os.fsdecode(p) for p in git(root, "ls-files", "-z", "--others", *options).split(b"\0") if p
        )

    others("--exclude-standard")
    explicit = set()
    for bet in bets:
        for name in bet["writes"] + bet.get("outputs", []):
            if name != "*" and not name.startswith("@"):
                explicit.add(name)
                explicit.add((root / name).resolve().relative_to(root).as_posix())
    if explicit:
        others("--", *sorted(explicit))
    manifest = {}
    for name in sorted(files):
        path = root / name
        require(path.parent.resolve() == path.parent, f"Aliased parent in inventory: {name}")
        h = hashlib.sha256(index.get(name, "").encode())
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            mode = 0
        h.update(str(mode).encode())
        if stat.S_ISLNK(mode):
            h.update(os.fsencode(os.readlink(path)))
        elif stat.S_ISREG(mode):
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    h.update(block)
        else:
            require(mode == 0, f"Unsupported file type: {name}")
        manifest[name] = h.hexdigest()
    return manifest


def fingerprint(files):
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def scopes(root, bets):
    # Use exact spellings for audit. Case-folding is conservative for conflicts,
    # but would broaden permissions on a case-sensitive filesystem.
    result = {}
    for b in bets:
        scope = set(b["writes"] + b.get("outputs", []))
        for path in list(scope):
            if path != "*" and not path.startswith("@"):
                scope.add((root / path).resolve().relative_to(root).as_posix())
        result[b["id"]] = sorted(scope)
    return result


def evidence(payload, keys, fingerprint):
    require(
        isinstance(payload, dict) and set(payload) == set(keys) and keys,
        "Supply evidence keyed by every selected bet",
    )
    for key, proof in payload.items():
        fields(
            proof,
            ("command", "result", "reason", "passed", "fingerprint"),
            ("measurements", "qualitative", "counterexample"),
        )
        require(
            all(label(proof[k]) for k in ("command", "result", "reason")),
            f"Missing reproduction, verdict or promotion reason for {key}",
        )
        require(
            proof["passed"] is True and proof["fingerprint"] == fingerprint,
            f"Failed or stale evidence for {key}",
        )
        values = proof.get("measurements")
        if values is not None:
            require(
                isinstance(values, dict)
                and values
                and all(label(k) and (label(v) or type(v) in (float, int)) for k, v in values.items()),
                f"Invalid measurements for {key}",
            )
        else:
            require(
                label(proof.get("qualitative")),
                f"Missing measurements for {key}, justify a qualitative check",
            )


def audit(state, files, now):
    previous = state["files"]
    changed = sorted(k for k in previous.keys() | files.keys() if previous.get(k) != files.get(k))
    lease = state.get("lease")
    allowed = lease["scopes"] if lease else {}
    by = {key: [] for key in allowed}
    outside = []
    for path in changed:
        owners = [
            key
            for key, claims in allowed.items()
            if any(covers(c, path) for c in claims if not c.startswith("@"))
        ]
        if len(owners) == 1:
            by[owners[0]].append(path)
        else:
            outside.append(path)
    return {
        "fingerprint": fingerprint(files),
        "by_scope": by,
        "outside": outside,
        "expired": bool(lease and now >= lease["until"]),
    }


def apply(root, state, action, payload, now, minutes):
    if action == "init":
        require(state is None, "Journal already initialized")
        plan(payload, root)
        require(
            not payload.get("changes")
            and all(b.get("state", "pending") == "pending" for b in payload["bets"]),
            "Start with a fresh pending plan",
        )
        state = {"root": str(root), "plan": payload, "lease": None, "files": inventory(root, payload["bets"])}
    require(state and state["root"] == str(root), "Initialize a journal for this root first")
    snap = state["plan"]
    bets = {b["id"]: b for b in snap["bets"]}
    result = plan(snap, root)
    lease = state["lease"]
    files = state["files"] if action == "init" else inventory(root, bets.values())
    now = max(now, int(time.time()))
    check = audit(state, files, now)
    dirty = bool(check["outside"] or any(check["by_scope"].values()))
    if action in ("claim", "recheck", "reorder", "revise"):
        require(not lease and not dirty, "Reconcile the existing wave or workspace drift first")
    if action == "claim":
        require(
            isinstance(payload, dict) and payload and all(label(v) for v in payload.values()),
            "Supply owners keyed by bet",
        )
        require(len(set(payload.values())) == len(payload), "Use distinct owners for concurrent bets")
        require(
            any(set(payload) == set(w) for w in (result["wave"], result["alternative"])),
            "Claim exactly one offered wave",
        )
        require(minutes > 0, "Lease must be positive")
        owned = [bets[k] for k in payload]
        state["lease"] = {"owners": payload, "until": now + 60 * minutes, "scopes": scopes(root, owned)}
        for bet in owned:
            bet["state"] = "active"
    elif action in ("accept", "reconcile"):
        if action == "accept":
            require(lease and not check["expired"], "Missing or expired lease. Reconcile before proceeding")
            require(not check["outside"], f"Out-of-scope writes: {check['outside']}")
            require(
                scopes(root, [bets[k] for k in lease["owners"]]) == lease["scopes"],
                "Alias changed during wave",
            )
            evidence(payload, lease["owners"], check["fingerprint"])
            touched = set()
            for key, claims in lease["scopes"].items():
                require(check["by_scope"][key], f"No observed write for {key}")
                touched.update(claims)
            for paths in check["by_scope"].values():
                touched.update(paths)
        else:
            fields(payload, ("stopped", "reason"), ("retire",))
            require(
                payload["stopped"] is True and label(payload["reason"]),
                "Confirm all writers stopped and explain reconciliation",
            )
            require(lease or dirty or payload.get("retire"), "Nothing to reconcile")
            touched = {"*"} if dirty else set()
        rev = result["head"]
        if touched:
            rev = f"{len(snap.get('changes', [])) + 1}-{check['fingerprint']}"
            snap.setdefault("changes", []).append({"rev": rev, "writes": sorted(touched)})
        if lease:
            for key in lease["owners"]:
                if action == "accept":
                    bets[key].update(state="verified", at=rev)
                else:
                    bets[key]["state"] = "pending"
        if action == "reconcile":
            for key in names(payload.get("retire", [])):
                require(
                    key in bets and bets[key].get("state", "pending") == "pending", "Retire pending work only"
                )
                bets[key]["state"] = "retired"
        state.update(files=files, lease=None)
    elif action == "recheck":
        require(
            isinstance(payload, dict)
            and payload.keys() <= result["refresh"].keys() | result["retest"].keys(),
            "Use only the current refresh or retest queue",
        )
        require(payload, "Supply fresh evidence")
        evidence(payload, payload.keys(), check["fingerprint"])
        for key in payload:
            bets[key]["at"] = result["head"]
    elif action == "revise":
        fields(payload, ("bet", "reason"))
        updated = payload["bet"]
        require(
            isinstance(updated, dict) and label(payload["reason"]), "Supply a revised pending bet and reason"
        )
        key = updated.get("id")
        require(
            key in bets
            and bets[key].get("state", "pending") == "pending"
            and updated.get("state", "pending") == "pending",
            "Revise only pending work",
        )
        require(updated.get("at") == bets[key]["at"], "Only recheck may advance the evidence revision")
        bets[key].clear()
        bets[key].update(updated)
        plan(snap, root)
        # Scope changes may add ignored outputs to the inventory.
        state["files"] = inventory(root, bets.values())
        check = audit(state, state["files"], now)
    elif action == "reorder":
        require(
            isinstance(payload, list) and len(payload) == len(bets) and set(payload) == bets.keys(),
            "Supply all IDs in priority order",
        )
        snap["bets"] = [bets[key] for key in payload]
    elif action == "note":
        require(
            isinstance(payload, dict) and label(payload.get("observation")),
            "Supply an exploratory observation",
        )
    current = plan(snap, root)
    if check["outside"] and action != "reconcile":
        current["wave"] = current["alternative"] = []
        current["hold"]["workspace"] = "unexpected changes, reconcile before proceeding"
    if check["expired"] and action != "reconcile":
        current["hold"]["lease"] = "expired, confirm stopped before reconciliation"
    return state, {"audit": check, "lease": state["lease"], "next": current}


def run(db, root, action, payload=None, minutes=30):
    root = project_root(root)
    path = Path(db).resolve()
    require(root not in path.parents and path != root, "Keep the journal outside the project")
    require(action == "init" or path.is_file(), "No existing journal")
    conn = sqlite3.connect(path)
    try:
        with conn:
            conn.execute("BEGIN IMMEDIATE")
            if action == "init":
                conn.execute("CREATE TABLE IF NOT EXISTS current(id INTEGER PRIMARY KEY, state TEXT)")
                conn.execute("CREATE TABLE IF NOT EXISTS events(data TEXT)")
            row = conn.execute("SELECT state FROM current WHERE id=1").fetchone()
            state = json.loads(row[0]) if row else None
            require(not state or state["root"] == str(root), "Wrong project root")
            if action == "history":
                return [json.loads(r[0]) for r in conn.execute("SELECT data FROM events ORDER BY rowid")]
            if action == "snapshot":
                return state["plan"]
            now = int(time.time())
            state, result = apply(root, state, action, payload, now, minutes)
            if action != "status":
                event = {"time": now, "action": action, "input": payload, **result}
                conn.execute("INSERT INTO events VALUES (?)", (json.dumps(event, allow_nan=False),))
                conn.execute(
                    "INSERT OR REPLACE INTO current VALUES (1,?)", (json.dumps(state, allow_nan=False),)
                )
            return result
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db", type=Path)
    parser.add_argument(
        "action",
        choices=[
            "init",
            "claim",
            "status",
            "note",
            "accept",
            "recheck",
            "reconcile",
            "revise",
            "reorder",
            "history",
            "snapshot",
        ],
    )
    parser.add_argument("input", type=Path, nargs="?")
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--minutes", type=int, default=30)
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8")) if args.input else None
        print(
            json.dumps(run(args.db, args.root, args.action, data, args.minutes), indent=2, ensure_ascii=False)
        )
    except (
        ValueError,
        TypeError,
        RuntimeError,
        OSError,
        sqlite3.Error,
        subprocess.CalledProcessError,
    ) as exc:
        parser.error(str(exc))
