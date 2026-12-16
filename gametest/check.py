"""Verify the published notebook, schematic, replay and GameTest logs offline."""

import base64
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = ROOT / "work"
SCHEMATIC = "slope-loader-96.litematic"


def check_spacing(log):
    result = subprocess.run(
        [sys.executable, WORK / "check-loader-timing.py", log, "--loads", "4"],
        text=True,
        capture_output=True,
    )
    if (
        result.returncode != 1
        or "worst gap 105/104, 1 over budget, 2 off" not in result.stdout
    ):
        raise SystemExit(f"Negative control failed. {result.stdout} {result.stderr}")
    print("Timing checker caught the intentional one-tick overrun.", flush=True)


def check_notebook(archive):
    plan = (ROOT / "super-smelter.html").read_text()
    (download,) = re.findall(r'data:application/octet-stream;base64,([^"]+)', plan)
    schematic = (ROOT / SCHEMATIC).read_bytes()
    assert (
        base64.b64decode(download, validate=True)
        == schematic
        == archive.read(SCHEMATIC)
    )
    scene = archive.read("scene.json").decode()
    data = json.loads(scene)
    assert data["sha256"] == hashlib.sha256(schematic).hexdigest()
    assert data["blocks"] == [
        [x, y, z, name.removeprefix("minecraft:"), state]
        for x, y, z, name, state in json.loads(archive.read("layout.json"))
    ]
    assert f"const scene={scene};" in plan, "Embedded replay is out of date"
    template = (HERE / "viewer-template.html").read_text()
    assert (
        template.replace("__SCENE__", scene)
        == (WORK / "loader-viewer.html").read_text()
    )
    entries = re.findall(r'<article id="j(\d+)">', plan)
    assert entries and list(map(int, entries)) == list(range(1, len(entries) + 1))
    print(
        f"Verified {len(entries)} journal entries, the schematic and both replays.",
        flush=True,
    )


def main():
    if not __debug__:
        sys.exit("Enable Python assertions to run the tests.")
    with (
        ZipFile(WORK / "loader-test-evidence.zip") as evidence,
        ZipFile(WORK / "loader-timing-and-replay.zip") as replay,
        tempfile.TemporaryDirectory() as folder,
    ):
        for name in ("accepted.log", "layout.json", SCHEMATIC):
            assert evidence.read(name) == replay.read(name), name
        check_notebook(replay)
        out = Path(folder) / "out"
        out.write_bytes(evidence.read("accepted.log"))
        (Path(folder) / "expected.json").write_bytes(evidence.read("expected.json"))
        for script in (HERE / "assess.py", WORK / "check-loader-timing.py"):
            result = subprocess.run(
                [sys.executable, script], cwd=folder, stdout=subprocess.PIPE, text=True
            )
            if result.returncode:
                print(result.stdout)
                sys.exit(f"{script.name} failed")
            print(result.stdout.splitlines()[-1], flush=True)
        out.write_bytes(replay.read("spacing.log"))
        check_spacing(out)


if __name__ == "__main__":
    main()
