"""Run a tkinter app (optionally skinned by tk4k.classic), screenshot its window, measure idle cost.

    python scripts/classic_shot.py [--skin] [--theme dark|light] --out shot.png [--json m.json] -- app.py
    python scripts/classic_shot.py --skin --sv-ttk ...   (comparison: also apply sv-ttk to the first window)

Needs a display (xvfb-run). Timeline: window shown -> 1.2 s settle -> 3 s idle measurement -> screenshot -> exit.
"""
import argparse, json, os, resource, runpy, sys, time

T0 = time.monotonic()
ap = argparse.ArgumentParser()
ap.add_argument("--skin", action="store_true"); ap.add_argument("--sv-ttk", action="store_true")
ap.add_argument("--theme", default="dark"); ap.add_argument("--out", required=True); ap.add_argument("--json")
ap.add_argument("-m", dest="module"); ap.add_argument("rest", nargs=argparse.REMAINDER)
a = ap.parse_args(); rest = [x for x in a.rest if x != "--"]
os.environ["TK4K_THEME"] = a.theme
import tkinter
if a.skin:
    import tk4k.classic; tk4k.classic.install()
orig = tkinter.Tk.__init__
state = {}

def hooked(self, *x, **k):
    orig(self, *x, **k)
    if state or not self.tk.call("info", "commands", "winfo"): return  # skip Tcl-only interpreters
    state["root"] = self
    if a.sv_ttk:
        import sv_ttk; sv_ttk.set_theme(a.theme)
    def first():  # runs once the event loop is going and the window is up
        state["first_frame_s"] = time.monotonic() - T0
        self.after(1200, start_idle)
    def start_idle():
        state["c0"], state["w0"] = time.process_time(), time.monotonic()
        self.after(3000, finish)
    def finish():
        cpu = (time.process_time() - state["c0"]) / (time.monotonic() - state["w0"]) * 100
        self.update_idletasks()
        from PIL import ImageGrab
        x, y, w, h = self.winfo_rootx(), self.winfo_rooty(), self.winfo_width(), self.winfo_height()
        if w < 50 or h < 50:  # hidden root (IDLE and others show a Toplevel instead): grab what is on screen
            full = ImageGrab.grab()
            box = full.convert("L").point(lambda v: 255 if v > 0 else 0).getbbox() or (0, 0, 640, 480)
            img = full.crop(box); w, h = img.size
        else:
            img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
        img.convert("RGB").quantize(colors=96, dither=0).save(a.out, optimize=True)
        m = {"skin": a.skin, "sv_ttk": a.sv_ttk, "theme": a.theme, "first_frame_s": round(state["first_frame_s"], 3),
             "idle_cpu_pct": round(cpu, 2), "peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
             "size": [w, h]}
        if a.json:
            json.dump(m, open(a.json, "w"))
        print(json.dumps(m)); sys.stdout.flush(); os._exit(0)
    self.after(0, first)

tkinter.Tk.__init__ = hooked
if a.module:
    sys.argv = [a.module]; runpy.run_module(a.module, run_name="__main__", alter_sys=True)
else:
    p = os.path.abspath(rest[0]); sys.argv = [p] + rest[1:]; sys.path.insert(0, os.path.dirname(p))
    runpy.run_path(p, run_name="__main__")
