"""tk_record: run a real tkinter program and log every command tkinter sends to Tcl/Tk.

    python scripts/tk_record.py --seconds 4 --out log.json -- path/to/app.py [app args]
    python scripts/tk_record.py --seconds 4 --out log.json -m idlelib

tkinter is a thin layer: every widget, option, layout and event call becomes `tkapp.call(...)`
with a Tcl command name and arguments. Wrapping that one object shows exactly what a
tk4k compatibility layer would have to answer, call by call. Needs a real tkinter + a display
(e.g. xvfb-run). After --seconds the log is written and the process exits.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import runpy
import sys
import threading
import time
import traceback

ENSEMBLES = {"wm", "winfo", "grid", "pack", "place", "image", "font", "focus", "event", "bind", "bindtags",
             "clipboard", "selection", "option", "tk", "ttk::style", "info", "trace", "after", "update",
             "array", "dict", "string", "file", "namespace", "package", "grab", "tkwait", "raise", "lower",
             "destroy", "tk_messageBox", "tk_getOpenFile", "tk_getSaveFile", "tk_chooseDirectory",
             "tk_chooseColor", "ttk::notebook::enableTraversal", "ttk::themes", "interp", "source",
             "set", "unset", "rename", "proc", "variable", "global", "expr", "lappend", "list", "llength",
             "lindex", "split", "join", "format", "eval", "catch", "if", "foreach", "return", "image"}


class Recorder:
    def __init__(self):
        self.t0 = time.monotonic()
        self.commands = collections.Counter()      # normalised "command subcommand"
        self.widget_classes = collections.Counter()
        self.options = collections.Counter()        # "-option" seen anywhere
        self.api = collections.Counter()            # tkapp methods other than call()
        self.eval_heads = collections.Counter()
        self.paths: dict[str, str] = {}             # ".!frame.!button" -> "button"
        self.calls = 0
        self.lock = threading.Lock()

    def norm(self, args) -> str:
        if not args:
            return "(empty)"
        a0 = str(args[0])
        a1 = str(args[1]) if len(args) > 1 else ""
        if a0.startswith("."):  # widget command: ".!frame.!button configure -text Hi"
            cls = self.paths.get(a0, "widget")
            return f"<{cls}> {a1}" if a1 and not a1.startswith("-") else f"<{cls}>"
        if a1.startswith(".") and not a0.startswith("."):
            if a0 not in ENSEMBLES and a0 not in ("winfo", "wm"):  # creation: "button .!button -text Hi"
                self.paths[a1] = a0
                self.widget_classes[a0] += 1
                return f"create {a0}"
        if a0 in ENSEMBLES and a1 and not a1.startswith("-") and not a1.startswith("."):
            return f"{a0} {a1}"
        return a0

    def record(self, args):
        with self.lock:
            self.calls += 1
            self.commands[self.norm(args)] += 1
            for a in args:
                if isinstance(a, str) and a.startswith("-") and len(a) > 1 and a[1].isalpha():
                    self.options[a] += 1

    def dump(self, path, extra):
        with self.lock:
            data = {"seconds": round(time.monotonic() - self.t0, 2), "calls": self.calls,
                    "distinct_commands": len(self.commands), "commands": dict(self.commands.most_common()),
                    "widget_classes": dict(self.widget_classes.most_common()),
                    "options": dict(self.options.most_common()), "api": dict(self.api.most_common()),
                    "eval_heads": dict(self.eval_heads.most_common(40)), **extra}
        with open(path, "w") as f:
            json.dump(data, f, indent=1)


REC = Recorder()


class TkappProxy:
    """Stands in for the C `tkapp` object; forwards everything, logs calls."""

    def __init__(self, real):
        object.__setattr__(self, "_real", real)

    def call(self, *args):
        if len(args) == 1 and isinstance(args[0], tuple):
            args = args[0]
        REC.record(args)
        return self._real.call(*args)

    def eval(self, script):
        REC.api["eval"] += 1
        REC.eval_heads[" ".join(str(script).split()[:2])[:60]] += 1
        return self._real.eval(script)

    def __getattr__(self, name):
        attr = getattr(self._real, name)
        if callable(attr):
            def wrapped(*a, **k):
                REC.api[name] += 1
                return attr(*a, **k)
            return wrapped
        return attr

    def __setattr__(self, name, value):
        setattr(self._real, name, value)


def install():
    import _tkinter
    real_create = _tkinter.create

    def create(*a, **k):
        return TkappProxy(real_create(*a, **k))

    _tkinter.create = create
    import tkinter  # noqa: F401  (tkinter does `from _tkinter import ...` but calls _tkinter.create at Tk())
    tkinter._tkinter.create = create


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=4.0)
    ap.add_argument("--out", required=True)
    ap.add_argument("-m", dest="module")
    ap.add_argument("rest", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    rest = [x for x in a.rest if x != "--"]
    install()
    status = {"target": a.module or (rest[0] if rest else None), "error": None}

    def finish():
        REC.dump(a.out, status)
        os._exit(0)

    t = threading.Timer(a.seconds, finish)
    t.daemon = True
    t.start()
    try:
        if a.module:
            sys.argv = [a.module] + rest
            runpy.run_module(a.module, run_name="__main__", alter_sys=True)
        else:
            sys.argv = rest
            sys.path.insert(0, os.path.dirname(os.path.abspath(rest[0])))
            os.chdir(os.path.dirname(os.path.abspath(rest[0])))
            runpy.run_path(rest[0], run_name="__main__")
        status["error"] = "exited before the timer"
    except SystemExit:
        status["error"] = "SystemExit"
    except BaseException as e:  # noqa: BLE001  (we want the log even when the app fails)
        status["error"] = f"{type(e).__name__}: {e}"[:300]
        status["traceback"] = traceback.format_exc()[-800:]
    finish()


if __name__ == "__main__":
    main()
