"""tk_scan: what does this tkinter code actually use?

Reads Python files (never runs them) and counts the tkinter classes, methods, widget options,
event sequences, modules, add-ons and raw Tcl calls they use. Later the same data says
"this app is N% supported by tk4k.compat".

    python scripts/tk_scan.py PATH [PATH ...] [--json out.json] [--by-project]

The vocabulary (every public tkinter/ttk class and method) is read from a real tkinter when one
is importable, otherwise from scripts/tk_vocab.json (written the first time it runs with tkinter).
"""
from __future__ import annotations

import argparse
import ast
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VOCAB_FILE = os.path.join(HERE, "tk_vocab.json")

TK_MODULES = {"tkinter", "Tkinter", "tkinter.ttk", "ttk", "tkinter.messagebox", "tkinter.filedialog",
              "tkinter.simpledialog", "tkinter.colorchooser", "tkinter.font", "tkinter.scrolledtext",
              "tkinter.dnd", "tkinter.tix", "tkinter.commondialog", "tkinter.dialog", "tkinter.constants",
              "tkMessageBox", "tkFileDialog", "tkSimpleDialog", "ScrolledText", "tkFont", "turtle"}
ADDONS = {  # import prefix -> label
    "customtkinter": "customtkinter", "ttkbootstrap": "ttkbootstrap", "ttkthemes": "ttkthemes",
    "sv_ttk": "sv-ttk (Sun Valley)", "tkinterdnd2": "tkinterdnd2", "PIL.ImageTk": "PIL.ImageTk",
    "matplotlib.backends.backend_tkagg": "matplotlib TkAgg", "tkintermapview": "tkintermapview",
    "pygubu": "pygubu", "tkcalendar": "tkcalendar", "tkinterweb": "tkinterweb", "pystray": "pystray",
    "tktooltip": "tktooltip", "idlelib": "idlelib", "turtle": "turtle",
}
# Method names that are too common outside tkinter to count on their own.
AMBIGUOUS = {"get", "set", "insert", "delete", "index", "update", "destroy", "focus", "keys", "after",
             "size", "info", "forget", "bbox", "type", "name", "copy", "add", "remove", "select",
             "start", "stop", "step", "move", "scan", "see", "show", "hide", "clear", "item", "items",
             "children", "identify", "selection", "state", "instate", "exists", "lower", "lift",
             "image", "invoke", "flash", "wait", "event", "nametowidget", "register", "quit"}
EVENT_METHODS = {"bind", "bind_all", "bind_class", "tag_bind", "event_add", "event_generate", "unbind",
                 "unbind_all", "unbind_class", "event_delete"}
CONFIG_METHODS = {"config", "configure"}


BUILTIN_METHODS = set(dir(str)) | set(dir(int)) | set(dir(dict)) | set(dir(list)) | set(dir(object))


def build_vocab() -> dict:
    try:
        import tkinter, tkinter.ttk as ttk  # noqa: E401
    except Exception:
        with open(VOCAB_FILE) as f:
            return json.load(f)
    classes, methods = {}, collections.defaultdict(set)
    for modname, mod in (("tkinter", tkinter), ("ttk", ttk)):
        for name in dir(mod):
            obj = getattr(mod, name)
            if isinstance(obj, type) and getattr(obj, "__module__", "").startswith("tkinter"):
                if issubclass(obj, BaseException):
                    continue
                classes.setdefault(name, []).append(modname)
                if issubclass(obj, (str, int, dict, list)) or name == "EventType":
                    continue  # enums/str subclasses would drag in strip(), join(), format()...
                for m in dir(obj):
                    if m in BUILTIN_METHODS:
                        continue
                    if not m.startswith("_") and callable(getattr(obj, m, None)):
                        methods[m].add(name)
    vocab = {"tk_version": str(tkinter.TkVersion), "classes": classes,
             "methods": {k: sorted(v) for k, v in methods.items()}}
    with open(VOCAB_FILE, "w") as f:
        json.dump(vocab, f, indent=0, sort_keys=True)
    return vocab


class FileScan(ast.NodeVisitor):
    def __init__(self, vocab):
        self.vocab = vocab
        self.uses_tk = False
        self.star = False
        self.aliases: dict[str, str] = {}  # local name -> module ("tk" -> "tkinter")
        self.names: dict[str, str] = {}    # local name -> tkinter class or function
        self.c = {k: collections.Counter() for k in
                  ("modules", "addons", "classes", "methods", "methods_ambiguous", "options",
                   "events", "geometry", "raw_tcl", "misc")}

    # ---- imports
    def visit_Import(self, node):
        for a in node.names:
            self._module(a.name)
            if a.name.split(".")[0] in ("tkinter", "Tkinter") or a.name in TK_MODULES:
                self.aliases[a.asname or a.name.split(".")[0]] = a.name if a.asname else a.name.split(".")[0]
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        mod = node.module or ""
        self._module(mod)
        for a in node.names:
            if mod in TK_MODULES or mod.split(".")[0] in ("tkinter", "Tkinter"):
                if a.name == "*":
                    self.star = True
                elif a.name in ("ttk", "messagebox", "filedialog", "simpledialog", "colorchooser", "font",
                                "scrolledtext", "constants", "dnd", "tix"):
                    self.aliases[a.asname or a.name] = f"tkinter.{a.name}"
                    self._module(f"tkinter.{a.name}")
                else:
                    self.names[a.asname or a.name] = a.name
            full = f"{mod}.{a.name}"
            for pref, label in ADDONS.items():
                if full.startswith(pref):
                    self.c["addons"][label] += 1
        self.generic_visit(node)

    def _module(self, mod):
        if not mod:
            return
        if mod in TK_MODULES or mod.split(".")[0] in ("tkinter", "Tkinter"):
            self.uses_tk = True
            self.c["modules"][mod] += 1
        for pref, label in ADDONS.items():
            if mod == pref or mod.startswith(pref + "."):
                self.c["addons"][label] += 1
                if label in ("customtkinter", "ttkbootstrap", "ttkthemes", "sv-ttk (Sun Valley)", "tkinterdnd2",
                             "tkintermapview", "pygubu", "tkcalendar", "turtle", "idlelib"):
                    self.uses_tk = True

    # ---- calls
    def _class_of(self, func) -> str | None:
        cls = self.vocab["classes"]
        if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
            if func.value.id in self.aliases and func.attr in cls:
                return func.attr
        if isinstance(func, ast.Name):
            n = self.names.get(func.id) or (func.id if self.star else None)
            if n in cls:
                return n
        return None

    def visit_Call(self, node):
        f = node.func
        klass = self._class_of(f)
        if klass:
            self.c["classes"][klass] += 1
            for kw in node.keywords:
                if kw.arg:
                    self.c["options"][kw.arg] += 1
        if isinstance(f, ast.Attribute):
            m = f.attr
            if m in ("call", "eval", "createcommand", "splitlist", "globalsetvar", "globalgetvar") and \
                    isinstance(f.value, ast.Attribute) and f.value.attr == "tk":
                self.c["raw_tcl"][f"tk.{m}"] += 1
            if m in self.vocab["methods"]:
                (self.c["methods_ambiguous"] if m in AMBIGUOUS else self.c["methods"])[m] += 1
            if m in ("pack", "grid", "place", "pack_forget", "grid_forget", "place_forget", "grid_remove",
                     "columnconfigure", "rowconfigure", "grid_columnconfigure", "grid_rowconfigure",
                     "pack_propagate", "grid_propagate"):
                self.c["geometry"][m] += 1
                for kw in node.keywords:
                    if kw.arg:
                        self.c["geometry"][f"{m}({kw.arg}=)"] += 1
            if m in CONFIG_METHODS:
                for kw in node.keywords:
                    if kw.arg:
                        self.c["options"][kw.arg] += 1
            if m in EVENT_METHODS and node.args:
                a0 = node.args[0] if m != "tag_bind" else (node.args[1] if len(node.args) > 1 else None)
                if isinstance(a0, ast.Constant) and isinstance(a0.value, str) and a0.value.startswith("<"):
                    self.c["events"][a0.value] += 1
            if m in ("update", "update_idletasks", "wait_window", "wait_variable", "wait_visibility",
                     "mainloop", "after", "after_idle", "protocol", "tk_setPalette", "option_add",
                     "winfo_children", "clipboard_get", "clipboard_append", "geometry", "attributes",
                     "overrideredirect", "iconphoto", "iconbitmap", "resizable", "minsize", "title"):
                self.c["misc"][m] += 1
        self.generic_visit(node)

    def visit_Subscript(self, node):  # widget["text"] = ...
        if isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str) and \
                node.slice.value in ("text", "state", "command", "image", "values", "bg", "fg", "background",
                                     "foreground", "font", "width", "height", "textvariable", "cursor"):
            self.c["options"][node.slice.value] += 1
            self.c["misc"]["widget[option]"] += 1
        self.generic_visit(node)


def scan_file(path, vocab):
    try:
        src = open(path, encoding="utf-8", errors="replace").read()
        tree = ast.parse(src, filename=path)
    except (SyntaxError, ValueError):
        return None
    s = FileScan(vocab)
    s.visit(tree)
    if not s.uses_tk:
        return None
    if "threading" in src or "concurrent.futures" in src or "_thread" in src:
        s.c["misc"]["uses threads"] += 1
    if ".tcl" in src or "source " in src and "tk.call" in src:
        s.c["raw_tcl"]["loads .tcl files"] += 1
    return {k: dict(v) for k, v in s.c.items()}


def walk(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
            continue
        for root, dirs, files in os.walk(p):
            dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules", "build", "dist")
                       and not d.startswith(".")]
            for f in files:
                if f.endswith(".py"):
                    yield os.path.join(root, f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json")
    ap.add_argument("--by-project", action="store_true", help="treat each top-level PATH as one project")
    a = ap.parse_args()
    vocab = build_vocab()
    results = {}
    for top in a.paths:
        for f in walk([top]):
            r = scan_file(f, vocab)
            if r is not None:
                results[f] = {"project": os.path.basename(os.path.normpath(top)), **r}
    out = {"tk_version": vocab.get("tk_version"), "files": results}
    if a.json:
        with open(a.json, "w") as fh:
            json.dump(out, fh, indent=1)
    print(f"{len(results)} files use tkinter (vocabulary from Tk {vocab.get('tk_version')})")


if __name__ == "__main__":
    main()
