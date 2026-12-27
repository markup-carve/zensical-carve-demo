"""Run build.sh on copies of the checkout and check how it treats edge cases."""

from pathlib import Path
import os
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent.parent
SKIP = shutil.ignore_patterns(".git", ".cache", ".venv", "venv", "site")


def build(root, **env):
    return subprocess.run(["./build.sh"], cwd=root, env={**os.environ, **env},
                          capture_output=True, text=True)


with tempfile.TemporaryDirectory() as temporary:
    root = Path(temporary) / "demo"
    shutil.copytree(ROOT, root, ignore=SKIP)
    page = root / "docs/markdown.md"
    page.write_text(page.read_text(encoding="utf-8")
                    + "\n```carve\n:spoiler[answer]\n```\n", encoding="utf-8")
    handwritten = page.read_bytes()
    (root / "docs/markdown.crv").write_text("= Replacement\n", encoding="utf-8")

    result = build(root)
    assert result.returncode == 0, result.stderr
    assert page.read_bytes() == handwritten, "the build replaced a handwritten page"
    assert "docs/markdown.md exists and was not generated here" in result.stderr
    built = (root / "site/markdown/index.html").read_text(encoding="utf-8")
    assert '<span class="spoiler">answer</span>' in built, "fence lost its extensions"

    broken = Path(temporary) / "bin"
    broken.mkdir()
    (broken / "python3").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
    (broken / "python3").chmod(0o755)
    result = build(root, PATH=f"{broken}{os.pathsep}{os.environ['PATH']}")
    assert result.returncode != 0, "a failed extension lookup went unnoticed"
    assert "Enabling" not in result.stdout, result.stdout

print("handwritten page kept, fence extensions applied, failed lookup stops the build")
