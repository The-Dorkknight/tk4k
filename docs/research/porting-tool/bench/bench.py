"""How much does the tkinter -> TK 4K translator cost?

1. Translation: time and peak Python memory to port each program (one-off, at port time).
2. Run time: the same app three ways - original tkinter, ported to TK 4K, written for TK 4K by hand.
   Each runs in its own process: start-up time, peak RSS, CPU while idle for 3 s, and CPU per forced frame.
Run:  xvfb-run -a python bench.py   (pin to one core with  taskset -c 0  to imitate a slow machine)
"""
import json, os, subprocess, sys, time, tracemalloc, glob, resource

HERE = os.path.dirname(os.path.abspath(__file__))
APPS = ["n13_log_viewer", "n16_listbox_select", "n14_canvas_dnd"]

CHILD = r'''
import os, sys, time, resource, json
t0 = time.perf_counter()
mode, path = sys.argv[1], sys.argv[2]
src = open(path).read()
IDLE = 3.0
out = {}
if mode == "tkinter":
    import tkinter as tk
    orig = tk.Misc.mainloop
    def ml(self, n=0):
        out["startup_s"] = time.perf_counter() - t0
        self.update()
        c0 = time.process_time()
        self.after(int(IDLE * 1000), self.quit)
        orig(self)
        out["idle_cpu_pct"] = 100 * (time.process_time() - c0) / IDLE
        c1 = time.process_time()
        for _ in range(200):          # forced redraws, the nearest tkinter has to a frame
            self.event_generate("<Configure>")
            self.update_idletasks(); self.update()
        out["cpu_ms_per_frame"] = 1000 * (time.process_time() - c1) / 200
        raise SystemExit
    tk.Misc.mainloop = ml
    code = src
else:
    import tk4k
    from tk4k.testing import Harness
    if mode == "ported_at_launch":  # translate inside the process (LibCST loaded, translation counted in start-up)
        from tk4k.port import port_source
        code, _res = port_source(src, os.path.basename(path))
    else:  # "ported" = the porter's output file, run like any program; "hand" = written for TK 4K
        code = src
    orig = tk4k.Window.run
    def run(self, *a, **k):
        out["startup_s"] = time.perf_counter() - t0
        mark = {}
        # start the idle clock 0.5 s in, after the window has opened and drawn (opening costs ~0.1 s CPU)
        self.after(500, lambda: mark.update(c=time.process_time(), f=tk4k._core.frame_count()))
        self.after(500 + IDLE * 1000, self.quit)
        orig(self)                    # the real event loop: sleeps until something happens
        out["idle_cpu_pct"] = 100 * (time.process_time() - mark["c"]) / IDLE
        out["idle_frames"] = tk4k._core.frame_count() - mark["f"]
        self._started = False
        h = Harness(self)
        c1 = time.process_time()
        h.step(200)                   # forced frames
        out["cpu_ms_per_frame"] = 1000 * (time.process_time() - c1) / 200
        h.close()
        raise SystemExit
    tk4k.Window.run = run
try:
    exec(compile(code, path, "exec"), {"__name__": "__main__", "__file__": path})
except SystemExit:
    pass
out["peak_rss_mb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
print("RESULT" + json.dumps(out))
'''


def child(mode, path):
    env = dict(os.environ, TK4K_RENDERER=os.environ.get("TK4K_RENDERER", "software"), TK4K_ALERTS="0")
    p = subprocess.run([sys.executable, "-c", CHILD, mode, path], capture_output=True, text=True, env=env, timeout=120)
    for line in p.stdout.splitlines():
        if line.startswith("RESULT"):
            return json.loads(line[6:])
    return {"error": (p.stderr or p.stdout)[-300:]}


def translation_cost(files, trace=False):
    """trace=True also measures peak Python memory (tracemalloc slows LibCST about 10x, so only on samples)."""
    from tk4k.port import port_source
    rows = []
    for f in files:
        src = open(f, encoding="utf-8", errors="replace").read()
        if trace:
            tracemalloc.start()
        t = time.perf_counter()
        try:
            code, res = port_source(src, os.path.basename(f))
            grade = res.grade
        except Exception as e:  # the porter should never raise; count it if it does
            code, grade = "", "raised " + type(e).__name__
        dt = time.perf_counter() - t
        peak = 0
        if trace:
            peak = tracemalloc.get_traced_memory()[1]
            tracemalloc.stop()
        rows.append({"file": os.path.basename(f), "lines": src.count("\n") + 1, "ms": dt * 1000,
                     "peak_mb": peak / 2**20, "out_lines": (code or "").count("\n") + 1, "grade": grade})
    return rows


if __name__ == "__main__":
    import statistics as st
    from tk4k.port import port_source
    port_source("import tkinter as tk\nroot = tk.Tk()\nroot.mainloop()\n", "warm")  # LibCST import cost, once
    tests = os.path.join(HERE, "..", "..", "..", "..", "tests")
    ours = sorted(glob.glob(os.path.join(tests, "port_apps*", "**", "*.py"), recursive=True))
    corpus = sorted(glob.glob(os.path.expanduser(sys.argv[1]) + "/**/*.py", recursive=True)) if len(sys.argv) > 1 else []
    rep = {"cpu": os.cpu_count(), "pinned": os.sched_getaffinity(0).__len__()}
    r0 = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    for name, files in (("test_apps", ours), ("corpus", corpus)):
        if not files:
            continue
        rows = translation_cost(files)
        big = sorted(files, key=os.path.getsize)[-5:]
        mem = translation_cost(big, trace=True)
        ms = [r["ms"] for r in rows]
        rep[name] = {"files": len(rows), "median_ms": st.median(ms), "max_ms": max(ms),
                     "ms_per_100_lines": 100 * sum(ms) / sum(r["lines"] for r in rows),
                     "peak_mb_5_largest": [(r["file"], r["lines"], round(r["peak_mb"], 1)) for r in mem],
                     "output_growth_pct": 100 * (sum(r["out_lines"] for r in rows) / sum(r["lines"] for r in rows) - 1),
                     "slowest": max(rows, key=lambda r: r["ms"])}
    rep["porter_process_peak_rss_mb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    rep["runtime"] = {}
    for app in APPS:
        orig = os.path.join(HERE, app + ".py")
        hand = os.path.join(HERE, "hand_" + app + ".py")
        from tk4k.port import port_source
        pre = os.path.join(HERE, "ported_" + app + ".py")
        with open(pre, "w") as f:
            f.write(port_source(open(orig).read(), app)[0])
        rep["runtime"][app] = {m: child(m, p) for m, p in (("tkinter", orig), ("ported_at_launch", orig),
                                                            ("ported", pre), ("hand", hand))}
    print(json.dumps(rep, indent=1))
    json.dump(rep, open(os.path.join(HERE, "bench_result.json"), "w"), indent=1)
