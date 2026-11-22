"""Differential hunt: run the same call sequence on real tkinter and on TK 4K, report every difference.

Real tkinter is the answer key. Positions and sizes are not compared (TK 4K lays out differently by design).
Run with a Python that has tkinter, under xvfb:  xvfb-run -a python tools/diffhunt/hunt.py
"""
from __future__ import annotations
import os, sys, json

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("TK4K_RENDERER", "software")

import tkinter as tk
from tkinter import ttk

import tk4k as ui
from tk4k import tkbase

# class name -> (real constructor, TK 4K constructor, read-back calls run after the sequence)
READBACK = {
    "Text": [("get", ["1.0", "end"]), ("index", ["insert"]), ("index", ["end"]), ("tag_names", [])],
    "Entry": [("get", []), ("index", ["insert"]), ("index", ["end"])],
    "Listbox": [("get", [0, "end"]), ("curselection", []), ("size", [])],
    "Canvas": [("find_all", [])],
    "Spinbox": [("get", [])],
    "Scale": [("get", [])],
    "Combobox": [("get", [])],
    "Treeview": [("get_children", [])],
    "Checkbutton": [],
    "Label": [("cget", ["text"])],
    "Button": [("cget", ["text"])],
}
REAL = {"Text": tk.Text, "Entry": tk.Entry, "Listbox": tk.Listbox, "Canvas": tk.Canvas, "Spinbox": tk.Spinbox,
        "Scale": tk.Scale, "Combobox": ttk.Combobox, "Treeview": ttk.Treeview, "Checkbutton": tk.Checkbutton,
        "Label": tk.Label, "Button": tk.Button}
NEW = {k: getattr(tkbase, k) for k in REAL}


class Pair:
    """One real Tk root and one headless TK 4K window, reused for every sequence."""
    def __init__(self):
        self.real_root = tk.Tk()
        self.real_root.withdraw()
        self.win = ui.Window()

    def make(self, cls):
        return REAL[cls](self.real_root), NEW[cls](self.win)


def norm(v):
    """Make tkinter's and TK 4K's return values comparable: tuples/lists alike, scalars as text, numbers rounded."""
    if v is None or v == "" or v == () or v == []:
        return ""            # tkinter's void commands answer "" or None or (): all "nothing"
    if isinstance(v, bool):
        return str(int(v))
    if isinstance(v, (int, str)):
        return str(v)
    if isinstance(v, float):
        return str(int(v)) if v == int(v) else "%.4g" % v
    if isinstance(v, (tuple, list)):
        return [norm(x) for x in v]
    return str(v)


def run_op(w, op):
    name, args = op[0], op[1]
    kw = op[2] if len(op) > 2 else {}
    try:
        return ("ok", norm(getattr(w, name)(*args, **kw)))
    except tk.TclError as e:
        return ("tcl", str(e))
    except AttributeError as e:
        return ("attr", str(e))
    except Exception as e:  # a crash in TK 4K that real Tk did not have is a finding too
        if type(e).__name__ == "TclError":      # TK 4K's own TclError class: same thing to a program that catches it
            return ("tcl", str(e))
        return ("exc:" + type(e).__name__, str(e))


def run_seq(w, cls, seq):
    out = [run_op(w, op) for op in seq]
    out += [run_op(w, ("%s" % n, a)) for n, a in READBACK[cls]]
    return out


def compare(cls, seq, pair):
    a, b = pair.make(cls)
    try:
        ra, rb = run_seq(a, cls, seq), run_seq(b, cls, seq)
    finally:
        for w in (a, b):
            try:
                w.destroy()
            except Exception:
                pass
    diffs = []
    ops = list(seq) + [(n, a_) for n, a_ in READBACK[cls]]
    for i, (x, y) in enumerate(zip(ra, rb)):
        if x[0] != y[0]:
            kind = "error-mismatch"      # one raised, the other did not
        elif x[1] != y[1]:
            kind = "value"
        else:
            continue
        diffs.append({"i": i, "op": ops[i], "kind": kind, "tk": x, "tk4k": y})
    return diffs
