"""Feasibility spike (research only, not product code).

Question: can CPython's *unmodified* tkinter package run on a replacement `_tkinter` module that
is plain Python? If yes, tk4k.compat can reuse all of tkinter/ttk/messagebox's Python code and only
has to answer Tk commands. This stub draws nothing; it keeps a widget tree and answers enough
commands for a small app, then prints what it was asked.

    python scripts/spikes/fake_tkinter_spike.py   (needs a Python that has the tkinter *package*;
                                                    the real _tkinter / Tcl / Tk are NOT used)
"""
import collections
import sys
import types

asked = collections.Counter()


class TclError(Exception):
    pass


class FakeTkapp:
    """Answers Tk commands from a Python dict-of-widgets. Real version: draws with tk4k."""

    def __init__(self):
        self.widgets = {".": {"class": "Tk", "opts": {}}}
        self.vars = {"tk_version": "9.0", "tcl_version": "9.0", "tk_patchLevel": "9.0.0"}
        self.commands = {}
        self.timers = []
        self.traces = collections.defaultdict(list)

    # -- value conversion helpers tkinter uses everywhere
    def getint(self, v): return int(v)
    def getdouble(self, v): return float(v)
    def getboolean(self, v): return v in (1, True, "1", "true", "yes", "on")
    def splitlist(self, v): return tuple(v) if isinstance(v, (tuple, list)) else tuple(str(v).split())
    def wantobjects(self, *a): return 1
    def willdispatch(self): pass
    def interpaddr(self): return 0
    def loadtk(self): pass

    # -- variables (StringVar & co. are Tcl variables underneath)
    def setvar(self, name, value="1"):
        self.vars[name] = value
        for cb in self.traces.get(name, []):
            self.call(cb, name, "", "write")
    globalsetvar = setvar
    def getvar(self, name):
        if name not in self.vars:
            raise TclError(f'can\'t read "{name}": no such variable')
        return self.vars[name]
    globalgetvar = getvar
    def unsetvar(self, name): self.vars.pop(name, None)
    globalunsetvar = unsetvar

    # -- Python callbacks registered as Tcl commands
    def createcommand(self, name, fn): self.commands[name] = fn
    def deletecommand(self, name): self.commands.pop(name, None)

    def eval(self, script):
        asked["eval " + script.split()[0]] += 1
        return ""

    def mainloop(self, n=0):  # run due timers once, then stop (no window here)
        while self.timers:
            fn = self.timers.pop(0)
            self.call(fn)

    def quit(self): pass
    def dooneevent(self, flags=0): return 0

    # -- the one method that matters: a Tk command
    def call(self, *args):
        if len(args) == 1 and isinstance(args[0], tuple):
            args = args[0]
        args = [a for a in args]
        if isinstance(args[0], (tuple, list)):  # a one-item Tcl list used as a command prefix
            args = list(args[0]) + args[1:]
        cmd = str(args[0])
        if cmd in self.commands:               # a Python callback, e.g. a button's command
            return self.commands[cmd](*args[1:])
        sub = str(args[1]) if len(args) > 1 else ""
        asked[f"{cmd} {sub}" if not cmd.startswith(".") else f"<{self.widgets.get(cmd, {}).get('class', '?')}> {sub}"] += 1

        if cmd in ("button", "label", "entry", "frame", "canvas", "checkbutton", "ttk::button",
                   "ttk::label", "ttk::entry", "ttk::frame", "toplevel", "text", "listbox", "scale"):
            path = sub
            opts = dict(zip(args[2::2], args[3::2]))
            self.widgets[path] = {"class": cmd, "opts": {k.lstrip("-"): v for k, v in opts.items()},
                                  "managed": None}
            return path
        if cmd.startswith(".") and cmd in self.widgets:
            w = self.widgets[cmd]
            if sub in ("configure", "config"):
                if len(args) == 2:   # tkinter's configure() with no args wants 5-tuples per option
                    return tuple((f"-{k}", k, k.title(), "", v) for k, v in w["opts"].items())
                if len(args) == 3:
                    k = str(args[2]).lstrip("-")
                    return (f"-{k}", k, k.title(), "", w["opts"].get(k, ""))
                for k, v in zip(args[2::2], args[3::2]):
                    w["opts"][str(k).lstrip("-")] = v
                return ""
            if sub == "cget":
                return w["opts"].get(str(args[2]).lstrip("-"), "")
            if sub == "invoke":
                c = w["opts"].get("command")
                return self.call(c) if c else ""
            return ""
        if cmd in ("pack", "grid", "place"):
            if sub in ("configure",):
                for p in args[2:]:
                    if str(p).startswith("."):
                        self.widgets[p]["managed"] = cmd
            return ""
        if cmd == "after":
            if sub == "idle" or sub.isdigit():
                self.timers.append(args[-1])
                return f"after#{len(self.timers)}"
            return ""
        if cmd == "trace" and sub == "add":      # StringVar.trace_add -> trace add variable NAME write CB
            self.traces[args[3]].append(args[5])
            return ""
        if cmd == "info" and sub == "patchlevel":
            return "9.0.0"
        if cmd == "info" and sub == "exists":
            return 1 if args[2] in self.vars else 0
        if cmd == "wm":
            return ""
        if cmd == "winfo":
            return 0 if sub in ("width", "height", "x", "y") else ""
        if cmd in ("bind", "destroy", "focus", "update", "tk", "option", "image", "font", "event", "raise"):
            return ""
        raise TclError(f'invalid command name "{cmd}"')


def install():
    m = types.ModuleType("_tkinter")
    m.TclError = TclError
    m.TK_VERSION = m.TCL_VERSION = "9.0"
    m.READABLE, m.WRITABLE, m.EXCEPTION = 2, 4, 8
    m.DONT_WAIT, m.WINDOW_EVENTS, m.FILE_EVENTS, m.TIMER_EVENTS, m.IDLE_EVENTS, m.ALL_EVENTS = 2, 4, 8, 16, 32, -3
    m.create = lambda *a, **k: FakeTkapp()
    m.getbusywaitinterval = lambda: 20
    m.setbusywaitinterval = lambda v: None
    m.Tcl_Obj = type("Tcl_Obj", (), {})
    m.TkappType = FakeTkapp
    def _flatten(seq):  # like the C version: nested tuples/lists are expanded, None is dropped
        out = []
        for x in seq:
            if isinstance(x, (tuple, list)):
                out.extend(_flatten(x))
            elif x is not None:
                out.append(x)
        return tuple(out)
    m._flatten = _flatten
    sys.modules["_tkinter"] = m


if __name__ == "__main__":
    install()
    import tkinter as tk
    from tkinter import ttk

    root = tk.Tk()
    root.title("spike")
    log = []
    name = tk.StringVar(value="Ada")
    name.trace_add("write", lambda *a: log.append(f"trace saw {name.get()}"))
    b = tk.Button(root, text="Hello", command=lambda: log.append("clicked"))
    b.pack(padx=10)
    e = ttk.Entry(root, textvariable=name)
    e.grid(row=0, column=1, sticky="ew")
    b.configure(text="Changed")
    name.set("Grace")
    b.invoke()
    root.after(10, lambda: log.append("timer ran"))
    root.mainloop()
    print("button text via cget :", b.cget("text"))
    print("button text via []   :", b["text"])
    print("StringVar            :", name.get())
    print("log                  :", log)
    print("configure() keys     :", sorted(b.configure().keys())[:6], "...")
    print("Tk commands asked    :", dict(asked))
    print("real _tkinter used?  :", "no" if not hasattr(sys.modules["_tkinter"], "__file__") else "YES")
