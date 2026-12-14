"""Rerun the previous release's saved wave inputs with the v5 planner."""

from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile
import shutil

base = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as td:
    root = Path(td)
    with zipfile.ZipFile(base / "delulu-v4-pilot.zip") as z:
        assert z.testzip() is None
        z.extractall(root)
    shutil.copytree(base / "delulu", root / "delulu", dirs_exist_ok=True)
    for name in ("check_guide", "check_roles", "replay", "replay_0x88"):
        subprocess.run([sys.executable, "-B", name + ".py"], cwd=root, check=True)
