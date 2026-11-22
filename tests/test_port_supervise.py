"""Folder porting never dies because of one file: crash, hang and memory blow-up each cost that file only."""
import json
import os
import shutil
import subprocess
import sys

import pytest

pytest.importorskip("libcst")
HERE = os.path.dirname(__file__)
APPS = sorted(f for f in os.listdir(os.path.join(HERE, "port_apps4")) if f.endswith(".py"))[:6]


def run(tmp_path, *args, env_extra=None):
    d = tmp_path / "apps"
    d.mkdir()
    for f in APPS:
        shutil.copy(os.path.join(HERE, "port_apps4", f), d / f)
    env = dict(os.environ, **(env_extra or {}))
    p = subprocess.run([sys.executable, "-m", "tk4k.port", str(d), "--no-qr", *args], capture_output=True,
                       text=True, env=env, timeout=180)
    return d, p


def test_crash_hang_and_oom_cost_one_file_each(tmp_path):
    hooks = {"crash": APPS[1][:6], "hang": APPS[2][:6], "oom": APPS[3][:6]}
    d, p = run(tmp_path, "--timeout", "6",
               env_extra={"TK4K_PORT_TEST": ",".join(f"{k}:{v}" for k, v in hooks.items())})
    err = p.stderr
    summary = json.load(open(d / "tk4k_port_summary.json"))
    by = {os.path.basename(f["source"])[:6]: f for f in summary["files"]}
    assert len(summary["files"]) == len(APPS)
    assert "WorkerDied" in by[hooks["crash"]]["error"] and "exit code 70" in by[hooks["crash"]]["error"]
    assert "Timeout" in by[hooks["hang"]]["error"]
    assert "MemoryError" in by[hooks["oom"]]["error"] or "WorkerDied" in by[hooks["oom"]]["error"]
    good = [f for k, f in by.items() if k not in hooks.values()]
    assert good and all(f["grade"] in ("safe", "review") for f in good)
    for f in good:  # the files after the failures were still written
        assert os.path.exists(f["source"][:-3] + "_tk4k.py")
    assert "still working on" in err  # heartbeat during the hang
    assert p.returncode == 2  # failed files -> exit code 2


def test_two_workers_same_result_as_in_process(tmp_path):
    d, p = run(tmp_path, "--jobs", "2")
    assert p.returncode in (0, 1), p.stderr[-500:]
    a = {f: open(d / (f[:-3] + "_tk4k.py")).read() for f in APPS}
    d2 = tmp_path / "again"
    shutil.copytree(d, d2, ignore=shutil.ignore_patterns("*_tk4k*", "tk4k_port_summary.json"))
    p2 = subprocess.run([sys.executable, "-m", "tk4k.port", str(d2), "--no-qr", "--in-process"],
                        capture_output=True, text=True, timeout=180)
    b = {f: open(d2 / (f[:-3] + "_tk4k.py")).read() for f in APPS}
    assert a == b
