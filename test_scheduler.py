"""Replay reproducible checks against the paired local delulu release."""

from copy import deepcopy
from itertools import product, permutations
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "delulu" / "scripts"))
from schedule import plan


def bet(key, writes, reads=(), **options):
    return {"id": key, "at": "v3", "reads": list(reads), "writes": [writes], **options}


def case(*bets):
    return dict(base="v3", slots=3, bets=list(bets))


def advance(snapshot, *writes):
    snapshot["changes"] = [dict(rev="v4", writes=list(writes))]


class Scheduling(unittest.TestCase):
    def test_mutual_exclusion(self):
        for a, b in [
            ("src", "src/file"),
            ("sRc/file", "src"),
            ("@format", "@format"),
            ("src", "src"),
            ("a", "*"),
        ]:
            for x, y in [(bet("one", a), bet("two", b)), (bet("one", a), bet("two", "other", [b]))]:
                for first, second in [(x, y), (y, x)]:
                    result = plan(case(first, second))
                    self.assertEqual(result["wave"], [first["id"]])
        self.assertEqual(
            plan(case(bet("one", "src", ["common"]), bet("two", "src2", ["common"])))["wave"], ["one", "two"]
        )

    def test_different_files_shared_assumption(self):
        change = bet("rewrite", "src/cache", exclusive=True)
        change["writes"].append("@cache-key")
        proposal = bet("speed", "src/ui", ["@cache-key"])
        old_review = bet("correctness", "tests/ui", ["@cache-key"], state="verified")
        publish = bet("package", "docs", after=["correctness"])
        free = bet("a11y", "icons")
        snap = case(change, proposal, old_review, publish, free)
        self.assertEqual(plan(snap)["wave"], ["rewrite"])
        for state in ["active", "interrupted"]:
            change["state"] = state
            self.assertEqual(plan(snap)["wave"], [])
        change.update(state="verified", at="v4")
        advance(snap, *change["writes"])
        result = plan(snap)
        self.assertEqual(result["wave"], ["a11y"])
        self.assertIn("speed", result["refresh"])
        self.assertIn("correctness", result["retest"])
        self.assertIn("package", result["waiting"])
        old_review["at"] = "v4"
        self.assertIn("package", plan(snap)["refresh"])
        proposal["at"] = publish["at"] = "v4"
        self.assertEqual(plan(snap)["wave"], ["speed", "package", "a11y"])

    def test_inherit_prerequisite_assumptions(self):
        schema = bet("schema", "@schema", ["@format"], state="verified")
        review = bet("review", "proof", after=["schema"], state="verified")
        build = bet("build", "dist", after=["review"])
        for changed in ("@schema", "@format", "proof"):
            edit = bet("edit", changed)
            for a, b in [(edit, build), (build, edit)]:
                result = plan(case(schema, review, a, b))
                self.assertEqual(result["wave"], [a["id"]])
                self.assertIn("conflicts", result["waiting"][b["id"]])

    def test_cancel_reconcile_and_retire(self):
        snap = case(bet("a", "one", state="interrupted"), bet("b", "two", after=["a"]), bet("c", "three"))
        self.assertFalse(plan(snap)["wave"])
        snap["bets"][0]["state"] = "retired"
        result = plan(snap)
        self.assertEqual(result["wave"], ["c"])
        self.assertEqual(result["waiting"]["b"], {"after": ["a"]})

    def test_history_and_external_edits(self):
        snap = case(bet("a", "one"), bet("b", "two", at="v4"))
        advance(snap, "one")
        snap["changes"].append(dict(rev="v5", writes=["different"]))
        self.assertEqual(plan(snap)["wave"], ["b"])
        snap["changes"].append(dict(rev="v6", writes=["*"]))
        self.assertEqual(set(plan(snap)["refresh"]), {"a", "b"})

    def test_unicode_aliases_cannot_bypass_ownership_or_invalidation(self):
        alias = "src/cafe\u0301.py"
        same = "src/café.py"
        a, b = bet("guard", same), bet("edit", alias)
        self.assertEqual(plan(case(a, b))["wave"], ["guard"])
        a.update(state="verified")
        snap = case(a, bet("speed", "dist", after=["guard"]))
        for changed in [alias, same]:
            advance(snap, changed)
            result = plan(snap)
            self.assertFalse(result["wave"])
            self.assertIn("guard", result["retest"])

    def test_bad_input(self):
        original = case(bet("a", "x"))
        for override in (
            dict(slots=True),
            dict(slots=-1),
            dict(changes={}),
            dict(change=[]),
            dict(changes=[dict(rev="v3", writes=["x"])]),
            dict(changes=[dict(rev="v4", writes=[])]),
        ):
            with self.assertRaises(ValueError, msg=override):
                plan({**original, **override})
        for override in (
            dict(after=["a"]),
            dict(after=["unknown"]),
            dict(at="old"),
            dict(writes=[]),
            dict(exclusive="false"),
            dict(write=["missing"]),
            dict(state="fail"),
            dict(reads=["*.py"]),
            dict(writes=["x/../y"]),
            dict(writes=["src//x"]),
            dict(writes=["."]),
        ):
            with self.assertRaises(ValueError, msg=override):
                plan(case({**bet("a", "x"), **override}))
        with self.assertRaises(ValueError):
            plan(case(bet("a", "x"), bet("a", "y")))
        with self.assertRaises(ValueError):
            plan(case(bet("a", "x", after=["b"]), bet("b", "y", after=["a"])))

    def test_bounded_graphs(self):
        # Three proposals, all priority orders, all forward dependency graphs,
        # all exclusive flags and capacities 0 to 3. Also vary verified subsets.
        checked = 0
        for order in permutations("abc"):
            for edges, flags, done in product(range(8), repeat=3):
                tasks = {
                    k: bet(
                        k,
                        k,
                        exclusive=bool(flags & (1 << i)),
                        state="verified" if done & (1 << i) else "pending",
                        after=[],
                    )
                    for i, k in enumerate("abc")
                }
                for i, (x, y) in enumerate(["ab", "bc", "ac"]):
                    if edges & (1 << i):
                        tasks[y]["after"].append(x)
                valid = set()
                for k, t in tasks.items():
                    if t["state"] == "verified" and set(t["after"]) <= valid:
                        valid.add(k)
                snap = case(*(tasks[k] for k in order))
                for cap in range(4):
                    snap["slots"] = cap
                    result = plan(snap)
                    wave = result["wave"]
                    self.assertEqual(set(result["verified"]), valid)
                    self.assertLessEqual(len(wave), cap)
                    available = [
                        k for k in order if tasks[k]["state"] == "pending" and set(tasks[k]["after"]) <= valid
                    ]
                    self.assertEqual(wave[:1], available[: min(1, cap)])
                    self.assertTrue(set(wave) <= set(available))
                    if len(wave) > 1:
                        self.assertFalse(any(tasks[k]["exclusive"] for k in wave))
                    checked += 1
        print(checked, "bounded schedules checked")


if __name__ == "__main__":
    unittest.main()
