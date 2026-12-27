"""Generate and scan a temporary Git repository containing fictional references."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

def main():
    script = Path(__file__).resolve().parents[1] / "renameradar.py"
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    with tempfile.TemporaryDirectory(prefix="renameradar-demo-") as directory:
        root = Path(directory).resolve()
        directory = str(root)
        def git(*args):
            subprocess.run(["git", "-C", directory, *args], env=env, check=True)
        git("init", "-q", "--template=")
        (root / ".github/workflows").mkdir(parents=True)
        (root / ".github/CODEOWNERS").write_text("* @example-old-username\n", encoding="utf-8")
        (root / ".github/workflows/test.yml").write_text(
            "jobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: example-old-username/build@v2\n",
            encoding="utf-8",
        )
        (root / "README.md").write_text(
            "https://github.com/example-old-username\nhttps://github.com/example-old-username/example\n",
            encoding="utf-8",
        )
        git("add", "--", ".github", "README.md")
        git("remote", "add", "origin", "git@github.com:example-old-username/example.git")
        result = subprocess.run([sys.executable, str(script), "--old", "example-old-username", "--new", "example-new-username", "--repo", directory, *sys.argv[1:]], check=False)
        return 0 if result.returncode == 1 else result.returncode or 2

if __name__ == "__main__":
    raise SystemExit(main())
