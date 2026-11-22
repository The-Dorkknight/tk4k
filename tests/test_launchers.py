"""Launcher checks (project standard: launchers exist, are executable, have the right line endings)."""
import glob
import os
import shutil
import stat
import subprocess
import sys

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..")


def _p(name):
    return os.path.join(ROOT, name)


def test_launchers_exist_and_are_executable():
    for name in ("TK4K-Demo-Linux.sh", "TK4K-Demo-Mac.command", "TK4K-Port-Linux.sh", "TK4K-Port-Mac.command"):
        assert os.path.exists(_p(name)), name
        assert os.stat(_p(name)).st_mode & stat.S_IXUSR, f"{name} is not executable"
    assert os.path.exists(_p("TK4K-Demo-Windows.bat")) and os.path.exists(_p("TK4K-Port-Windows.bat"))


def test_line_endings_match_gitattributes():
    assert b"\r\n" in open(_p("TK4K-Demo-Windows.bat"), "rb").read()
    assert b"\r\n" in open(_p("TK4K-Port-Windows.bat"), "rb").read()
    for name in ("TK4K-Demo-Linux.sh", "TK4K-Demo-Mac.command", "TK4K-Port-Linux.sh", "TK4K-Port-Mac.command"):
        assert b"\r" not in open(_p(name), "rb").read(), name
    ga = open(_p(".gitattributes")).read()
    assert "*.sh text eol=lf" in ga and "*.bat text eol=crlf" in ga and "*.command text eol=lf" in ga


@pytest.mark.skipif(not (shutil.which("xvfb-run") and glob.glob(_p("dist/tk4k-*linux*.whl"))),
                    reason="needs xvfb-run and the Linux wheel in dist/")
def test_linux_launcher_installs_wheel_and_opens_the_demo(tmp_path):
    work = tmp_path / "tk4k"
    (work / "dist").mkdir(parents=True)
    shutil.copy(_p("TK4K-Demo-Linux.sh"), work)
    shutil.copytree(_p("examples"), work / "examples")
    for w in glob.glob(_p("dist/tk4k-*linux*.whl")):
        shutil.copy(w, work / "dist")
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "SDL_VIDEODRIVER")}
    r = subprocess.run(["xvfb-run", "-a", "sh", "TK4K-Demo-Linux.sh", "--selftest"], cwd=work, env=env,
                       capture_output=True, text=True, timeout=180)
    assert r.returncode == 0, r.stdout + r.stderr
    assert (work / ".venv").exists()
