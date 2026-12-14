"""Check v4 compatibility and use the public v5 commands in an isolated Git repository."""

import json
from pathlib import Path
import os, re, sys, subprocess, tempfile, zipfile

base = Path(__file__).resolve().parent
skill = base / "delulu"


def call(path, *args, ok=True):
    p = subprocess.run([sys.executable, "-B", path, *args], text=True, capture_output=True)
    assert not p.returncode if ok else p.returncode, p.stderr
    return json.loads(p.stdout) if ok else p.stderr


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    with zipfile.ZipFile(base / "delulu-v4.zip") as z:
        z.extractall(tmp / "old")
    new = skill / "scripts/briefs.py"
    for names in [["all"], ["original"], ["UX", "Cost", "Verification"]]:
        args = names + ["--context", "Read local sources only for one minute."]
        assert call(new, *args) == call(tmp / "old/delulu/scripts/briefs.py", *args)
    assert len(call(new, "all", "--context", "One minute.")) == 20
    task = call(new, "Reliability", "--context", "Preserve recovery", "--rebut", "Keep the city")[0]
    assert "Keep the city" in task["message"] and "Preserve recovery" in task["message"]
    for path in skill.rglob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", path.read_text()):
            assert (path.parent / link).is_file(), link
    print("Discovery parity, rebuttal and reference links passed")
    repo = tmp / "checkout"
    repo.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    sample = json.loads((skill / "references/scheduling.md").read_text().split("```json")[1].split("```")[0])
    db = tmp / "campaign.db"

    def cmd(action, data=None, ok=True):
        path = tmp / "input.json"
        path.write_text(json.dumps(data))
        return call(
            skill / "scripts/journal.py",
            db,
            action,
            *([path] if data is not None else []),
            "--root",
            repo,
            ok=ok,
        )

    def accept(ids):
        h = cmd("status")["audit"]["fingerprint"]
        assert (
            subprocess.check_output(
                [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"],
                cwd=repo,
                stderr=subprocess.STDOUT,
            )
            .strip()
            .endswith(b"OK")
        )
        check = dict(
            command="python3 -B -m unittest discover -s tests",
            passed=True,
            fingerprint=h,
            result="Both acceptance checks passed",
            measurements={"tests": 2},
            reason="The expected output and labels agree",
        )
        return cmd("accept", {k: check for k in ids})

    # A pair of real edits, including a test in the authorized scope.
    sample["bets"][0]["writes"] = ["tests"]
    assert cmd("init", sample)["next"]["wave"] == ["guards", "labels"]
    cmd("claim", {"guards": "writer1", "labels": "writer2"})
    (repo / "tests").mkdir()
    (repo / "ui").mkdir()
    (repo / "ui/labels").write_text("Ready")
    (repo / "tests/test_parity.py").write_text(
        'import unittest, pathlib\nclass TestLabels(unittest.TestCase):\n def test_word(self): self.assertEqual(pathlib.Path("ui/labels").read_text(),"Ready")\n def test_size(self): self.assertEqual(pathlib.Path("ui/labels").stat().st_size,5)\n'
    )
    assert "simplify" in accept(["guards", "labels"])["next"]["refresh"]
    assert len(cmd("history")) == 3
    assert cmd("snapshot")["bets"][0]["state"] == "verified"
    print("Public CLI passed automated claim, diff, evidence, history and stale proposal checks")
