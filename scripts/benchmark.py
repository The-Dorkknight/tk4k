"""Measure start-up, idle CPU, frames and memory. Prints a Markdown table.

    python scripts/benchmark.py                       # real windowing system (needs a display, or xvfb-run)
    SDL_VIDEODRIVER=dummy python scripts/benchmark.py # no window at all
Add --one-core to pin to CPU 0 (a rough stand-in for a slow machine; NOT a real old CPU).
"""
import argparse
import json
import os
import platform
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "src")

CHILD = r"""
import json, resource, sys, time
t_boot = time.monotonic()
import tk4k as ui
from tk4k import _core
mode = sys.argv[1]
with ui.Window("bench", size=(520, 420)) as win:
    ui.Label("TK 4K benchmark"); ui.Entry(hint="type"); ui.Slider(0, 1, value=0.3)
    with ui.Row():
        ui.Button("A"); ui.Button("B", primary=True); ui.Checkbox("c")
    ui.Progress(0.4)
    if mode == "busy":
        ui.Progress(None)
mark = {}
def snap(tag): mark[tag] = (time.process_time(), time.monotonic(), _core.frame_count())
first = {}
def first_frame():
    first["t"] = time.monotonic() - t_boot
win.after(0, first_frame)
win.after(1500, snap, "a"); win.after(5500, snap, "b"); win.after(5600, win.quit)
win.run()
(c0, w0, f0), (c1, w1, f1) = mark["a"], mark["b"]
print(json.dumps({"renderer": _core.info(), "first_frame_s": first["t"],
  "cpu_pct": (c1 - c0) / (w1 - w0) * 100, "frames": f1 - f0, "secs": w1 - w0,
  "rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024}))
"""


def run(mode, renderer, one_core):
    env = dict(os.environ, PYTHONPATH=SRC + os.pathsep + os.environ.get("PYTHONPATH", ""))
    if renderer:
        env["TK4K_RENDERER"] = renderer
    else:
        env.pop("TK4K_RENDERER", None)
    cmd = [sys.executable, "-c", CHILD, mode]
    if one_core:
        cmd = ["taskset", "-c", "0"] + cmd
    t0 = time.monotonic()
    out = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=120)
    wall = time.monotonic() - t0
    if out.returncode:
        raise SystemExit(out.stderr)
    d = json.loads(out.stdout.strip().splitlines()[-1])
    d["process_wall_s"] = wall
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--one-core", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rows = []
    for mode in ("idle", "busy"):
        for renderer in ("", "software"):
            d = run(mode, renderer, a.one_core)
            d["mode"], d["asked_renderer"] = mode, renderer or "default"
            rows.append(d)
    if a.json:
        print(json.dumps(rows, indent=1)); return
    print(f"Machine: {platform.platform()}, Python {platform.python_version()}, "
          f"{os.cpu_count()} CPUs{', pinned to 1 core' if a.one_core else ''}, "
          f"video driver {os.environ.get('SDL_VIDEODRIVER', '(default)')}\n")
    print("| Case | Renderer used | First frame (s) | CPU over 4 s | Frames in 4 s | Peak RSS (MB) |")
    print("|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['mode']} / {r['asked_renderer']} | {r['renderer']} | {r['first_frame_s']:.3f} | "
              f"{r['cpu_pct']:.2f}% | {r['frames']} | {r['rss_mb']:.0f} |")


if __name__ == "__main__":
    main()
