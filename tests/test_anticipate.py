"""0.5.5: the porter predicts problems before the program runs (tk4k.port._anticipate)."""
import ast
import inspect
import time

import pytest

import tk4k as ui
from tk4k.port import normalize_imports, port_source
from tk4k.port._anticipate import CLASS_TO_UI, _INSTANCE_ATTRS, anticipate, class_renames, reserved_names

PROGRAM = '''
import tkinter as tk
from tkinter import ttk
import threading, time

class App(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg="navy")
        self.text = tk.Text(self, font=("Arial", 12))
        self.text.pack()
        self.label = tk.Label(self, text="x").pack()
        self.text.peer_create(self)
        self.bind("<Triple-Button-1>", self.go)
        self.place(x=3, y=4)
        tk.Button(self, text="go", command=self.go).pack()
        threading.Thread(target=self.work).start()
        self.master.tk.call("tk", "scaling", 2)
        ttk.Style().configure("TButton", padding=4)
        s = "a-b".replace("-", "+")
        items = [1, 2]; items.remove(1)
        self.text.search("x", "1.0")
    def go(self, e=None):
        time.sleep(2)
        self.label.config(text="y")
    def work(self):
        self.text.insert("end", "hi")

root = tk.Tk()
other = tk.Tk()
App(root).pack()
'''


def codes(src):
    return {g["code"] for g in anticipate(src)}


def test_predicts_each_kind_of_problem():
    c = codes(PROGRAM)
    for want in ("TCL", "API-MISSING", "BIND", "PLACE", "FONT", "NONE-CHAIN", "SLEEP", "THREAD", "NO-MAINLOOP",
                 "MULTI-TK", "STYLE"):
        assert want in c, want


def test_levels_and_lines():
    found = {g["code"]: g for g in anticipate(PROGRAM)}
    assert found["TCL"]["level"] == "todo"
    assert found["API-MISSING"]["level"] == "approx" and found["API-MISSING"]["line"] == 12
    assert found["NONE-CHAIN"]["level"] == "advice" and found["NONE-CHAIN"]["line"] == 11
    assert found["THREAD"]["line"] == 26


def test_ordinary_python_calls_are_not_flagged():
    msgs = " ".join(g["msg"] for g in anticipate(PROGRAM))
    assert "replace" not in msgs and "remove" not in msgs
    assert "search" not in msgs       # Text.search exists in TK 4K


def test_methods_tk4k_has_are_never_predicted_missing():
    src = "import tkinter as tk\nr = tk.Tk()\nt = tk.Text(r)\nc = tk.Canvas(r)\n"
    calls = "t.compare('1.0','<','end')\nt.tag_nextrange('x','1.0')\nc.find_enclosed(0,0,1,1)\nc.moveto(1,2,3)\n" \
            "r.attributes('-topmost', 1)\nr.update()\nt.bell()\nr.mainloop()\n"
    assert not [g for g in anticipate(src + calls) if g["code"].startswith("API")]


def test_none_chain_only_when_the_variable_is_used():
    base = "import tkinter as tk\nr = tk.Tk()\nb = tk.Button(r).pack()\n"
    assert "NONE-CHAIN" not in codes(base + "r.mainloop()\n")
    assert "NONE-CHAIN" in codes(base + "b.config(text='x')\nr.mainloop()\n")


def test_bare_mainloop_counts():
    assert "NO-MAINLOOP" not in codes("from tkinter import *\nr = Tk()\nmainloop()\n")


def test_signature_mismatch_is_predicted():
    import tk4k._window as W
    real = W.Window.resizable
    W.Window.resizable = lambda self, w=True, h=True: None   # the 0.5.4 signature
    try:
        assert "SIGNATURE" in codes("import tkinter as tk\nr = tk.Tk()\nr.resizable(width=False, height=False)\n"
                                    "r.mainloop()\n")
    finally:
        W.Window.resizable = real
    assert "SIGNATURE" not in codes("import tkinter as tk\nr = tk.Tk()\nr.resizable(width=False, height=False)\n"
                                    "r.mainloop()\n")


def test_unsupported_bindings_but_not_supported_ones():
    src = ("import tkinter as tk\nr = tk.Tk()\nb = tk.Button(r)\n"
           "b.bind('<Enter>', print)\nb.bind('<Button-3>', print)\nb.bind('<Control-s>', print)\n"
           "b.bind('<<Custom>>', print)\nb.bind('<FocusIn>', print)\nb.bind('<B1-Motion>', print)\n"
           "b.bind('<Triple-Button-1>', print)\nb.bind('OwnEvent', print)\nr.mainloop()\n")
    binds = [g["msg"] for g in anticipate(src) if g["code"] == "BIND"]
    assert len(binds) == 1 and "<Triple-Button-1>" in binds[0]


def test_grouping_counts_repeats():
    src = "import tkinter as tk\nr = tk.Tk()\n" + "".join(f"tk.Label(r, font='x').pack()\n" for _ in range(9)) + \
          "r.mainloop()\n"
    (font,) = [g for g in anticipate(src) if g["code"] == "FONT"]
    assert font["count"] == 9 and font["lines"][:3] == [3, 4, 5]


def test_predictions_are_in_the_port_report():
    code, res = port_source(PROGRAM, "app")
    pred = res.predicted
    assert pred and all(n["msg"].startswith("anticipated:") for n in pred)
    assert res.grade == "unsafe"            # the Tcl call is a 'todo'
    advice_only = "import tkinter as tk\nr = tk.Tk()\nx = tk.Label(r).pack()\nx.config(text='a')\nr.mainloop()\n"
    res = port_source(advice_only, "a")[1]
    assert any(n["level"] == "advice" for n in res.notes)
    from tk4k.port import _grade
    assert res.grade == _grade([n for n in res.notes if n["level"] != "advice"])   # advice never lowers the grade


def test_speed_on_a_big_file():
    body = "".join(f"    w{i} = tk.Label(r, text='{i}', font='x'); w{i}.pack(); w{i}.winfo_rgb('red')\n" for i in range(700))
    src = "import tkinter as tk\nr = tk.Tk()\ndef build():\n" + body + "r.mainloop()\n"
    t = time.perf_counter()
    anticipate(src)
    assert time.perf_counter() - t < 1.0      # ~2,100 calls: well under a second even on a 7th-gen i3


# --------------------------------------------------------------------------- imports
def test_python2_and_imagetk_imports_are_normalised_line_for_line():
    src = ("import Tkinter as tk\nimport tkMessageBox\nfrom ttk import Button\nimport Tkinter\n"
           "from PIL import Image, ImageTk\nfrom ScrolledText import ScrolledText\n")
    out, notes = normalize_imports(src)
    lines = out.split("\n")
    assert len(lines) == len(src.split("\n"))
    assert lines[0] == "import tkinter as tk"
    assert lines[1] == "from tkinter import messagebox as tkMessageBox"
    assert lines[2] == "from tkinter.ttk import Button"
    assert lines[3] == "import tkinter as Tkinter"
    assert lines[4] == "from PIL import Image; from tk4k import ImageTk"
    assert lines[5] == "from tkinter.scrolledtext import ScrolledText"
    assert {n["code"] for n in notes} == {"PY2", "IMAGETK"}


def test_imagetk_is_no_longer_a_hard_wall():
    src = "import tkinter as tk\nfrom PIL import Image, ImageTk\nr = tk.Tk()\nr.mainloop()\n"
    code, res = port_source(src, "a")
    assert "from tk4k import ImageTk" in code and res.grade != "unsafe"


# --------------------------------------------------------------------------- name clashes in subclasses
CLASH = '''
import tkinter as tk

class Editor(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.parent = master
        self.text = tk.Text(self, height=5)
        self.text.pack()
        tk.Button(self, text="Add", command=self.add).pack()

    def add(self):
        self.text.insert("end", "added")

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.error = "none yet"
        self.theme = "dark"
        Editor(self).pack()

app = App()
app.mainloop()
'''


def test_reserved_names_come_from_tk4k_itself():
    assert {"text", "parent"} <= reserved_names("Frame")
    assert {"error", "theme", "pad"} <= reserved_names("Tk")
    assert "config" not in reserved_names("Frame") and "master" not in reserved_names("Tk")


def test_instance_attribute_table_is_complete():
    """_INSTANCE_ATTRS is kept by hand: a new public attribute set in a TK 4K __init__ must be added to it."""
    w = ui.Window("t")
    made = {"Window": w, "Frame": ui.Frame(w), "Toplevel": ui.Toplevel(w), "Canvas": ui.Canvas(parent=w),
            "Label": ui.Label("x", parent=w), "Button": ui.Button("x", parent=w), "Entry": ui.Entry(parent=w),
            "TextArea": ui.TextArea(parent=w), "Listbox": ui.Listbox(parent=w), "Tree": ui.Tree(parent=w)}
    for name, obj in made.items():
        public = {n for n in vars(obj) if not n.startswith("_")} - {"master"}
        assert public <= _INSTANCE_ATTRS[name] | _INSTANCE_ATTRS["*"], (name, public - _INSTANCE_ATTRS[name])


def test_clashing_names_are_renamed_inside_the_class_and_it_runs():
    assert class_renames(CLASH) == {"Editor": {"parent", "text", "add"}, "App": {"error", "theme"}}
    code, res = port_source(CLASH, "clash")
    assert "self.text_ = ui.TextArea" in code and "def add_(self)" in code and "on_click=self.add_" in code
    assert "self.error_ = " in code and "self.theme_ = " in code
    assert any("renamed" in n["msg"] for n in res.notes)
    ns = {"__name__": "not_main"}
    exec(compile(code.replace("app.mainloop()", ""), "clash", "exec"), ns)
    from tk4k.testing import Harness
    app = ns["app"]
    h = Harness(app)
    h.step(3)
    ed = app._children[0]
    assert getattr(ed, "text", "") in ("", None)          # the Frame did not get a title
    btn = next(c for c in ed._children if isinstance(c, ui.Button))
    h.click(btn)
    assert "added" in ed.text_.get("1.0", "end")
    h.close()


# --------------------------------------------------------------------------- the library itself
def test_library_never_assigns_over_its_own_methods():
    """The name-clash bugs of 0.5.2-0.5.4 (`_win`, `open`, `size`...) as a lint: no `self.X = ...` in TK 4K where X is
    also a method somewhere in that class's ancestry."""
    from tk4k import _image, _widgets, _widgets2, _window
    bad = []
    for m in (_widgets, _widgets2, _window, _image):
        tree = ast.parse(inspect.getsource(m))
        for cnode in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
            cls = getattr(m, cnode.name, None)
            if not isinstance(cls, type):
                continue
            meths = {n for k in cls.__mro__ for n, v in vars(k).items()
                     if callable(v) and not isinstance(v, (type, property, staticmethod, classmethod))}
            for node in ast.walk(cnode):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(
                    node, (ast.AnnAssign, ast.AugAssign)) else []
                for t in targets:
                    for e in [t] + list(getattr(t, "elts", [])):
                        if isinstance(e, ast.Attribute) and isinstance(e.value, ast.Name) and e.value.id == "self" \
                                and e.attr in meths:
                            bad.append(f"{m.__name__}.{cnode.name}: self.{e.attr} (line {node.lineno})")
    assert not bad, bad


def test_every_mapped_class_exists_in_tk4k():
    from tk4k import _widgets, _widgets2
    for short, ui_name in CLASS_TO_UI.items():
        assert getattr(ui, ui_name, None) or getattr(_widgets, ui_name, None) or getattr(_widgets2, ui_name, None), short


# --------------------------------------------------------------------------- porter fixes from the unseen-code runs
def test_unbound_class_calls_become_method_calls():
    for src in ("from tkinter import *\nroot = Tk()\nGrid.columnconfigure(root, index=0, weight=1)\nroot.mainloop()\n",
                "import tkinter as tk\nroot = tk.Tk()\ntk.Grid.rowconfigure(root, 0, weight=1)\nroot.mainloop()\n"):
        code, res = port_source(src, "a")
        assert "root.columnconfigure(index=0, weight=1)" in code or "root.rowconfigure(0, weight=1)" in code, code
    code, _ = port_source("import tkinter as tk\nr = tk.Tk()\nimg = tk.PhotoImage(width=2, height=2).zoom(4)\n"
                          "r.mainloop()\n", "a")
    assert ".zoom(4)" in code        # a method of a new object is not an unbound call


def test_the_programs_own_names_beat_star_imported_constants():
    src = ("from tkinter import *\nROUND = 1\ndef reset():\n    global ROUND\n    ROUND = 1\n"
           "root = Tk()\nButton(root, text=str(ROUND), command=reset).pack()\nroot.mainloop()\n")
    code, res = port_source(src, "a")
    assert res.error is None and "global ROUND" in code
    compile(code, "a", "exec")


def test_static_mode_keeps_order_when_window_values_are_used():
    src = ("from tkinter import *\nroot = Tk()\nw = root.winfo_screenwidth()\nroot.geometry(f'300x200+{w//4}+0')\n"
           "Label(root, text=f'Width {w}').pack()\nroot.mainloop()\n")
    code, res = port_source(src, "a")
    assert "ui.unsupported('" not in code
    assert code.index("winfo_screenwidth") < code.index("Width")


def test_subclasses_of_hard_widgets_get_tkinter_signature_bases():
    src = '''import tkinter as tk
class Board(tk.Canvas):
    def __init__(self, master):
        super().__init__(master, width=300, height=120, bg="black")
        self.create_oval(10, 10, 60, 60, fill="yellow")
class Big(tk.Button):
    def __init__(self, master, **kw):
        tk.Button.__init__(self, master, text="Big one", **kw)
root = tk.Tk()
b = Board(root); b.pack()
Big(root, command=root.destroy).pack()
'''
    code, res = port_source(src, "sub")
    assert "class Board(ui.tkbase.Canvas)" in code and "ui.tkbase.Button.__init__(self, master" in code
    ns = {"__name__": "x"}
    exec(compile(code, "sub", "exec"), ns)
    from tk4k.testing import Harness
    h = Harness(ns["root"])
    h.step(2)
    b = ns["b"]
    assert (b.cw, b.ch, b.bg, len(b._items)) == (300.0, 120.0, "black", 1)
    assert [c.text for c in ns["root"]._children if isinstance(c, ui.Button)] == ["Big one"]
    h.close()


def test_tix_is_a_hard_wall():
    code, res = port_source("import tkinter as tk\nfrom tkinter.tix import Balloon\nr = tk.Tk()\nr.mainloop()\n", "a")
    assert res.grade == "unsafe" and any("tix" in n["msg"] for n in res.notes)


def test_module_used_as_a_value_still_exists():
    code, _ = port_source("from tkinter import *\nfrom tkinter import colorchooser\nr = Tk()\n"
                          "x = str(colorchooser)\nr.mainloop()\n", "a")
    assert "str(ui)" in code
