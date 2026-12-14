import sys, tempfile, subprocess, json, unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent / "delulu/scripts"))
from schedule import plan
from journal import run


def bet(key, path, *reads, **kw):
    return dict(id=key, at="A", reads=list(reads), writes=[path], **kw)


def snap(*bets):
    return dict(base="A", slots=3, bets=list(bets))


def proof(journal):
    return dict(
        passed=True,
        fingerprint=journal.cmd("status")["audit"]["fingerprint"],
        reason="Same workload and quality",
        command="pytest tests/guard.py",
        result="pass",
        measurements={"count": 1},
    )


class Planner(unittest.TestCase):
    def test_vite_and_unborn_files(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "vite/bin").mkdir(parents=True)
            (root / "vite/bin/vite.js").touch()
            (root / "bin").mkdir()
            (root / "bin/vite").symlink_to("../vite/bin/vite.js")
            (root / "alias").symlink_to("vite")
            for left, right in [
                ("bin/vite", "vite/bin/vite.js"),
                ("alias/new", "vite/new"),
                ("alias", "vite/bin/vite.js"),
            ]:
                s = snap(bet("a", left), bet("b", right))
                self.assertEqual(plan(s, root)["wave"], ["a"])
                s["changes"] = [dict(rev="B", writes=[left])]
                self.assertIn("b", plan(s, root)["refresh"])
            (root / "escape").symlink_to("..")
            with self.assertRaises(ValueError):
                plan(snap(bet("a", "escape/other")), root)

    def test_dependent_chain(self):
        s = snap(
            bet("seats", "seats", "service.ts", state="verified"),
            bet("simulation", "sim", after=["seats"], state="verified"),
            bet("races", "race", after=["simulation"]),
        )
        s["changes"] = [dict(rev="B", writes=["service.ts"])]
        r = plan(s)
        self.assertIn("races → simulation → seats → service.ts", r["why"]["races"][0])
        self.assertFalse(r["wave"])
        self.assertEqual(r["critical_path"]["length"], 3)

    def test_pack(self):
        for excl in (False, True):
            s = snap(
                bet("reset", "scene", exclusive=excl, minutes=2),
                bet("races", "race", "scene", minutes=8),
                bet("art", "ghost", "scene", minutes=3),
                bet("integration", "ui", after=["art", "races"], minutes=4),
            )
            r = plan(s)
            self.assertEqual(r["wave"], ["reset"])
            self.assertEqual(r["alternative"], [] if excl else ["races", "art"])
            self.assertEqual(
                r["critical_path"], {"path": ["races", "integration"], "length": 12, "unit": "minutes"}
            )
            if not excl:
                self.assertIn("scene", r["why"]["art"][0])
            s["slots"] = 1
            self.assertFalse(plan(s)["alternative"])

    def test_verify_only(self):
        s = snap(
            bet("sim", "physics", verify_reads=["renderer"], state="verified"),
            bet("race", "race", after=["sim"]),
            bet("reset", "renderer"),
        )
        self.assertEqual(plan(s)["wave"], ["race", "reset"])
        s["changes"] = [dict(rev="B", writes=["renderer"])]
        self.assertIn("sim", plan(s)["retest"])
        self.assertIn("race", plan(s)["waiting"])

    def test_output_overlap(self):
        s = snap(bet("a", "x", outputs=["build"]), bet("b", "y", outputs=["build/tmp"]))
        self.assertEqual(plan(s)["wave"], ["a"])


class Journal(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name) / "repo"
        self.db = self.root.parent / "campaign.db"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        (self.root / "ReadMe").write_text("dirty")
        (self.root / "keep").write_text("preserve")
        (self.root / ".gitignore").write_text("dist/\n")
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        (self.root / "keep").write_text("user changes")
        self.cmd("init", snap(bet("a", "ReadMe", outputs=["dist"]), bet("b", "test", "ReadMe", after=["a"])))

    def cmd(self, action, data=None):
        return run(self.db, self.root, action, data, 1)

    def test_lifecycle(self):
        self.cmd("note", {"observation": "Faster cold start?", "command": "time app"})
        self.cmd("claim", {"a": "writer"})
        with self.assertRaises(ValueError):
            self.cmd("claim", {"a": "other"})
        (self.root / "ReadMe").write_text("change")
        (self.root / "dist").mkdir()
        (self.root / "dist/new").write_text("built")
        audit = self.cmd("status")["audit"]
        self.assertEqual(set(audit["by_scope"]["a"]), {"ReadMe", "dist/new"})
        for field in ("command", "measurements", "reason", "result"):
            incomplete = proof(self)
            incomplete.pop(field)
            with self.assertRaises(ValueError):
                self.cmd("accept", {"a": incomplete})
        result = self.cmd("accept", {"a": proof(self)})
        self.assertIn("b", result["next"]["refresh"])
        next_step = self.cmd("recheck", {"b": proof(self)})
        self.assertEqual(next_step["next"]["wave"], ["b"])
        self.cmd("claim", {"b": "reviewer"})
        (self.root / "test").write_text("new")
        self.cmd("accept", {"b": proof(self)})
        self.assertEqual(self.cmd("status")["next"]["verified"], ["a", "b"])
        self.assertEqual((self.root / "keep").read_text(), "user changes")
        self.assertEqual(len(self.cmd("history")), 7)

    def test_changes_after_measurement(self):
        self.cmd("claim", {"a": "one"})
        f = self.root / "ReadMe"
        f.write_text("tested")
        sample = proof(self)
        f.write_text("unverified")
        with self.assertRaises(ValueError):
            self.cmd("accept", {"a": sample})
        with self.assertRaises(ValueError):
            self.cmd("accept", {"a": {**proof(self), "passed": False}})
        self.assertTrue(self.cmd("status")["lease"])

    def test_revision_scope(self):
        change = bet("a", "src/new.py")
        with self.assertRaises(ValueError):
            self.cmd("revise", {"bet": {**change, "state": "verified"}, "reason": "bad"})
        out = self.cmd("revise", {"bet": change, "reason": "scope narrowed"})
        self.assertEqual(out["next"]["wave"], ["a"])
        self.assertEqual(self.cmd("snapshot")["bets"][0], change)

    def test_expiry(self):
        with patch("journal.time.time", return_value=900):
            self.cmd("claim", {"a": "writer"})
        self.assertTrue(self.cmd("status")["audit"]["expired"])
        with self.assertRaises(ValueError):
            self.cmd("accept", {"a": proof(self)})
        with self.assertRaises(ValueError):
            self.cmd("reconcile", dict(stopped=False, reason="lost connection"))
        self.assertEqual(
            self.cmd("reconcile", dict(stopped=True, reason="writer stopped"))["next"]["wave"], ["a"]
        )

    def test_drift(self):
        (self.root / "keep").unlink()
        self.assertFalse(self.cmd("status")["next"]["wave"])
        with self.assertRaises(ValueError):
            self.cmd("claim", {"a": "writer"})
        self.assertIn(
            "a", self.cmd("reconcile", dict(stopped=True, reason="tracked external edit"))["next"]["refresh"]
        )

    def test_overrun(self):
        self.cmd("claim", {"a": "writer"})
        (self.root / "ReadMe").write_text("allowed")
        (self.root / "new").write_text("untracked")
        (self.root / "keep").unlink()
        self.assertEqual(set(self.cmd("status")["audit"]["outside"]), {"new", "keep"})
        with self.assertRaises(ValueError):
            self.cmd("accept", {"a": proof(self)})
        self.assertIsNotNone(self.cmd("status")["lease"])

    def test_index_only(self):
        f = self.root / "keep"
        subprocess.run(["git", "add", "keep"], cwd=self.root, check=True)
        self.assertEqual(self.cmd("status")["audit"]["outside"], ["keep"])
        self.assertEqual(f.read_text(), "user changes")


if __name__ == "__main__":
    unittest.main()
