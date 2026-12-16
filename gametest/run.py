"""Build the redstone bench and run the recorded scenarios in isolated GameTest worlds."""

import argparse
import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from check import SCHEMATIC, check_spacing

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
# SHA-1 from the Mojang 1.21.11 version manifest.
JAR_SHA1 = "64bb6d763bed0a9f1d632ec347938594144943ed"


def run_suite(jar, scratch, results):
    def script(name, *args):
        subprocess.run([sys.executable, HERE / name, *args], cwd=scratch, check=True)

    def run_test(name, log):
        print(f"Running {name} in a disposable Minecraft world", flush=True)
        script(name + ".py")
        cmd = [
            "java",
            "-XX:ActiveProcessorCount=4",
            "-Xmx1G",
            "-DbundlerMainClass=net.minecraft.gametest.Main",
            "-jar",
            str(jar),
            "--packs",
            "packs",
            "--tests",
            "smelt:bench",
            "--report",
            name + ".xml",
        ]
        with (scratch / "out").open("w") as output:
            proc = subprocess.run(
                cmd, cwd=scratch, stdout=output, stderr=subprocess.STDOUT
            )
        raw = (scratch / "out").read_text()
        (results / log).write_text(
            raw.replace(str(scratch.resolve()), "<test-directory>")
        )
        if proc.returncode or "All 1 required tests passed" not in raw:
            raise SystemExit(f"{name} did not pass. See {results / log}")

    run_test("rig", "rig.log")
    # Read the world before the next GameTest launch replaces it.
    script("save.py")
    for name in [SCHEMATIC, "layout.json"]:
        shutil.copy2(scratch / name, results / name)
    shutil.copy2(scratch / "packs/smelt/data/smelt/structure/copy.nbt", results)
    run_test("validate", "accepted.log")
    script("assess.py")
    checker = ROOT / "work/check-loader-timing.py"
    script(checker, "out", "--loads", "35")

    run_test("spacing", "spacing.log")
    check_spacing(scratch / "out")

    run_test("replay", "trace.log")
    shutil.copy2(scratch / "fields.json", results)
    subprocess.run([sys.executable, HERE / "make-data.py"], cwd=results, check=True)
    template = (HERE / "viewer-template.html").read_text()
    (results / "loader-viewer.html").write_text(
        template.replace("__SCENE__", (results / "scene.json").read_text())
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "jar", type=Path, help="path to the vanilla Java 1.21.11 server JAR"
    )
    args = parser.parse_args()
    jar = args.jar.expanduser().resolve()
    if not __debug__:
        parser.error("Enable Python assertions to run the tests.")
    if not jar.is_file() or hashlib.sha1(jar.read_bytes()).hexdigest() != JAR_SHA1:
        parser.error("Expected the official Minecraft Java 1.21.11 server JAR.")
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    results = Path(tempfile.mkdtemp(prefix="trial-", dir=build))
    print(f"Results directory: {results}", flush=True)
    with tempfile.TemporaryDirectory(prefix="smelter-gametest-") as folder:
        run_suite(jar, Path(folder), results)
    print(
        f"Suite complete. Compare the generated artifacts in {results} before promoting them."
    )


if __name__ == "__main__":
    main()
