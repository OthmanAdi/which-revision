"""Run only with the trusted pinned PWF tree described in reproduce.md."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import sys

def main(source):
    inputs = ("README.md", "scripts/build-npm-readme.py",
              ".pi/skills/planning-with-files/README.md",
              ".pi/skills/planning-with-files/package.json")
    with TemporaryDirectory() as work:
        for name in inputs:
            path = Path(work) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, path)
        for label, expected in (("original", 0), ("changed", 1)):
            if label == "changed":
                with (Path(work) / "README.md").open("a", encoding="utf-8") as f:
                    print("Lab only. Add the verification command to the release notes.", file=f)
            result = subprocess.run([sys.executable, inputs[1], "--check"],
                                    cwd=work, text=True, capture_output=True)
            if result.returncode != expected or not result.stdout or (
                ("is current" if expected == 0 else "is stale") not in result.stdout.splitlines()[0]
            ):
                raise SystemExit(result.stderr or result.stdout or "Unexpected check result")
            print(label, result.stdout.splitlines()[0], "exit", result.returncode)

if __name__ == "__main__":
    main(Path(sys.argv[1]))
