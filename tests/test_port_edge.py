"""tk4k.port: edge cases and the ten hardest components. Every case must (1) never raise, (2) compile,
(3) run headless without an exception when it translates, and (4) report what it could not do."""
import os
import textwrap

import pytest

pytest.importorskip("libcst")
from tk4k import _alerts  # noqa: E402
from tk4k.port import port_file, port_source  # noqa: E402


@pytest.fixture(autouse=True)
def quiet(monkeypatch):
    monkeypatch.setattr(_alerts, "install_alerts", lambda *a, **k: None)
    _alerts.reset()
    yield
    _alerts.reset()


def D(s):
    return textwrap.dedent(s).lstrip("\n")


# ------------------------------------------------------------------ edge cases: translate-only
EDGE = {
    "star_import": D("""
        from tkinter import *
        root = Tk()
        lbl = Label(root, text="hi")
        lbl.pack(side=LEFT)
        Button(root, text="go", command=root.destroy).pack(side=RIGHT)
        mainloop()
    """),
    "plain_tkinter": D("""
        import tkinter
        root = tkinter.Tk()
        tkinter.Label(root, text="x").pack()
        root.mainloop()
    """),
    "ttk_and_tk_star_collision": D("""
        from tkinter import *
        from tkinter.ttk import *
        root = Tk()
        Label(root, text="x").pack()
        Button(root, text="y").pack()
        root.mainloop()
    """),
    "unicode_and_emoji": D("""
        import tkinter as tk
        root = tk.Tk()
        tk.Label(root, text="Größe ✓ 🙂 日本語").pack()
        root.mainloop()
    """),
    "crlf_tabs_no_final_newline": "import tkinter as tk\r\nroot = tk.Tk()\r\n\ttk.Label(root, text='x').pack()\r\nroot.mainloop()".replace("\t", ""),
    "empty": "",
    "only_comments": "# nothing here\n",
    "import_only": "import tkinter as tk\n",
    "widgets_in_loop": D("""
        import tkinter as tk
        root = tk.Tk()
        for i in range(3):
            tk.Button(root, text=str(i)).pack()
        root.mainloop()
    """),
    "widgets_in_function": D("""
        import tkinter as tk
        root = tk.Tk()
        def add(n):
            b = tk.Label(root, text=n)
            b.pack()
            return b
        add("a")
        root.mainloop()
    """),
    "tk_in_main": D("""
        import tkinter as tk
        def main():
            root = tk.Tk()
            tk.Label(root, text="x").pack()
            root.mainloop()
        if __name__ == "__main__":
            main()
    """),
    "tk_subclass": D("""
        import tkinter as tk
        class App(tk.Tk):
            def __init__(self):
                super().__init__()
        App().mainloop()
    """),
    "geometry_variants": D("""
        import tkinter as tk
        root = tk.Tk()
        root.geometry("400x300+10+10")
        root.resizable(False, False)
        root.title(f"Hello {1+1}")
        root.withdraw()
        root.protocol("WM_DELETE_WINDOW", root.destroy)
        root.mainloop()
    """),
    "same_name_twice": D("""
        import tkinter as tk
        root = tk.Tk()
        lbl = tk.Label(root, text="one")
        lbl.pack()
        lbl = tk.Label(root, text="two")
        lbl.pack()
        root.mainloop()
    """),
    "grid_spans_sticky_gaps": D("""
        import tkinter as tk
        root = tk.Tk()
        tk.Label(root, text="a").grid(row=0, column=0, columnspan=2, sticky="ew")
        tk.Label(root, text="b").grid(row=2, column=1, sticky=tk.W)
        root.columnconfigure(1, weight=1)
        root.mainloop()
    """),
    "pack_mixed_sides": D("""
        import tkinter as tk
        root = tk.Tk()
        tk.Label(root, text="r").pack(side=tk.RIGHT)
        tk.Label(root, text="l").pack(side=tk.LEFT)
        tk.Label(root, text="t").pack()
        tk.Label(root, text="b").pack(side="bottom", fill="x", expand=True)
        root.mainloop()
    """),
    "deep_nesting": D("""
        import tkinter as tk
        root = tk.Tk()
        f = root
        """ + "".join(f"f{i} = tk.Frame({'f' if i == 0 else 'f' + str(i-1)})\nf{i}.pack()\n" for i in range(12)) + """
        tk.Label(f11, text="deep").pack()
        root.mainloop()
    """),
    "inline_var_and_lambda": D("""
        import tkinter as tk
        root = tk.Tk()
        e = tk.Entry(root, textvariable=tk.StringVar(value="x"))
        e.pack()
        tk.Button(root, text="go", command=lambda: print(e.get())).pack()
        root.mainloop()
    """),
    "modern_syntax": D("""
        import tkinter as tk
        root = tk.Tk()
        match 1:
            case 1:
                pass
        if (n := 3) > 2:
            tk.Label(root, text=f"{n!r:>{4}} {'a' 'b'}").pack()
        async def f(): await g()
        root.mainloop()
    """),
    "syntax_error": "import tkinter\nroot = tkinter.Tk(\n",
    "null_bytes": "import tkinter\x00\n",
    "python2_print": "import Tkinter\nprint 'hi'\n",
}


@pytest.mark.parametrize("name", sorted(EDGE))
def test_edge_never_raises_and_output_compiles(name):
    code, res = port_source(EDGE[name], name)
    assert res.grade in ("safe", "review", "unsafe", "failed", "skipped")
    if code is not None:
        compile(code, name, "exec")
        assert res.grade not in ("failed", "skipped")
    else:
        assert res.grade in ("failed", "skipped")


def test_expected_grades():
    g = {n: port_source(EDGE[n], n)[1].grade for n in EDGE}
    assert g["star_import"] in ("review", "unsafe", "safe")
    assert g["tk_in_main"] in ("skipped", "review") and g["tk_subclass"] in ("review", "unsafe")
    assert g["empty"] == "skipped" and g["only_comments"] == "skipped" and g["import_only"] == "skipped"
    assert g["syntax_error"] == "failed" and g["python2_print"] in ("failed", "skipped")


def test_bare_mainloop_runs_the_window():
    code, _ = port_source(EDGE["star_import"], "x")
    assert "root.run()" in code and "mainloop" not in code
    assert "side='left'" in code or 'side="left"' in code or "Row" in code


def test_widgets_in_loops_and_functions_are_created_in_order_and_noted():
    code, res = port_source(EDGE["widgets_in_loop"], "x")
    assert "ui.Button(str(i), parent=root)" in code and res.grade == "review"
    assert any("imperative" in n["msg"] or "creation order" in n["msg"] for n in res.notes)
    code, res = port_source(EDGE["widgets_in_function"], "x")
    assert "b = ui.Label(n, parent=root)" in code and res.grade == "review"


def test_same_name_twice_keeps_both_widgets():
    code, _ = port_source(EDGE["same_name_twice"], "x")
    assert code.count("ui.Label(") == 2


def test_cp1252_and_bom_files(tmp_path):
    p = tmp_path / "latin.py"
    p.write_bytes("# -*- coding: cp1252 -*-\nimport tkinter as tk\nroot = tk.Tk()\ntk.Label(root, text='caf\xe9').pack()\nroot.mainloop()\n".encode("cp1252"))
    r = port_file(str(p))
    assert r.grade != "failed" and r.out_path, r.error
    q = tmp_path / "bom.py"
    q.write_bytes(b"\xef\xbb\xbfimport tkinter as tk\nroot = tk.Tk()\ntk.Label(root, text='x').pack()\nroot.mainloop()\n")
    r = port_file(str(q))
    assert r.grade != "failed" and r.out_path, r.error


def test_huge_file_is_fast(tmp_path):
    import time
    body = "import tkinter as tk\nroot = tk.Tk()\n" + "".join(f"def f{i}(x):\n    return x + {i}\n" for i in range(3000)) \
        + "tk.Label(root, text='x').pack()\nroot.mainloop()\n"
    p = tmp_path / "huge.py"
    p.write_text(body)
    t = time.time()
    r = port_file(str(p))
    assert r.grade in ("review", "safe", "unsafe") and time.time() - t < 20


def test_missing_and_directory_inputs(tmp_path):
    assert port_file(str(tmp_path / "nope.py")).grade == "failed"
    assert port_file(str(tmp_path)).grade == "failed"


def test_no_write_into_read_only_folder(tmp_path):
    if os.geteuid() == 0:
        pytest.skip("root ignores directory permissions")
    d = tmp_path / "ro"
    d.mkdir()
    (d / "a.py").write_text(EDGE["plain_tkinter"])
    d.chmod(0o500)
    try:
        r = port_file(str(d / "a.py"))
        assert r.grade == "failed" or r.out_path is None
    finally:
        d.chmod(0o700)


# ------------------------------------------------------------------ the ten hardest components, run headless
COMPONENTS = {
    "Text": D("""
        import tkinter as tk
        root = tk.Tk()
        t = tk.Text(root, height=5)
        t.pack()
        t.insert("1.0", "hello")
        t.insert(tk.END, " world")
        t.tag_configure("b", foreground="red")
        body = t.get("1.0", tk.END)
        t.delete("1.0", tk.END)
        root.mainloop()
    """),
    "Canvas": D("""
        import tkinter as tk
        root = tk.Tk()
        c = tk.Canvas(root, width=200, height=100, bg="white")
        c.pack()
        r = c.create_rectangle(10, 10, 50, 50, fill="red")
        c.create_oval(60, 10, 90, 40)
        c.create_line(0, 0, 200, 100)
        c.move(r, 5, 5)
        c.bind("<Button-1>", lambda e: c.delete("all"))
        root.mainloop()
    """),
    "Menu": D("""
        import tkinter as tk
        root = tk.Tk()
        def quit_(): root.destroy()
        bar = tk.Menu(root)
        file = tk.Menu(bar, tearoff=0)
        file.add_command(label="Quit", command=quit_)
        file.add_separator()
        bar.add_cascade(label="File", menu=file)
        root.config(menu=bar)
        tk.Label(root, text="m").pack()
        root.mainloop()
    """),
    "Listbox": D("""
        import tkinter as tk
        root = tk.Tk()
        lb = tk.Listbox(root, height=4)
        lb.pack()
        for w in ("a", "b"):
            lb.insert(tk.END, w)
        def show(e=None):
            sel = lb.curselection()
            if sel:
                print(lb.get(sel[0]))
        lb.bind("<<ListboxSelect>>", show)
        show()
        root.mainloop()
    """),
    "Combobox": D("""
        import tkinter as tk
        from tkinter import ttk
        root = tk.Tk()
        cb = ttk.Combobox(root, values=["x", "y"], state="readonly")
        cb.pack()
        cb.set("x")
        cb.bind("<<ComboboxSelected>>", lambda e: print(cb.get()))
        print(cb.current())
        root.mainloop()
    """),
    "Notebook": D("""
        import tkinter as tk
        from tkinter import ttk
        root = tk.Tk()
        nb = ttk.Notebook(root)
        nb.pack(fill="both", expand=True)
        p1 = ttk.Frame(nb)
        p2 = ttk.Frame(nb)
        nb.add(p1, text="One")
        nb.add(p2, text="Two")
        ttk.Label(p1, text="first").pack()
        ttk.Label(p2, text="second").pack()
        root.mainloop()
    """),
    "Radiobutton": D("""
        import tkinter as tk
        root = tk.Tk()
        v = tk.StringVar(value="a")
        tk.Radiobutton(root, text="A", variable=v, value="a").pack()
        tk.Radiobutton(root, text="B", variable=v, value="b").pack()
        def go(): print(v.get())
        tk.Button(root, text="go", command=go).pack()
        go()
        root.mainloop()
    """),
    "Spinbox": D("""
        import tkinter as tk
        root = tk.Tk()
        s = tk.Spinbox(root, from_=1, to=10)
        s.pack()
        print(int(s.get()) + 1)
        root.mainloop()
    """),
    "Toplevel_and_dialogs": D("""
        import tkinter as tk
        from tkinter import filedialog, messagebox, simpledialog
        root = tk.Tk()
        def pick():
            p = filedialog.askopenfilename(title="x")
            if p and messagebox.askyesno("Sure?", p):
                n = simpledialog.askstring("Name", "?")
                top = tk.Toplevel(root)
                tk.Label(top, text=n).pack()
                messagebox.showinfo("done", "ok")
        tk.Button(root, text="pick", command=pick).pack()
        pick()
        root.mainloop()
    """),
    "Treeview_Scrollbar_Style": D("""
        import tkinter as tk
        from tkinter import ttk
        root = tk.Tk()
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=24)
        tree = ttk.Treeview(root, columns=("a", "b"), show="headings")
        tree.heading("a", text="A")
        tree.insert("", "end", values=(1, 2))
        sb = ttk.Scrollbar(root, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left")
        sb.pack(side="right", fill="y")
        for item in tree.get_children():
            tree.delete(item)
        root.mainloop()
    """),
}


@pytest.mark.parametrize("name", sorted(COMPONENTS))
def test_component_translates_and_compiles(name):
    code, res = port_source(COMPONENTS[name], name)
    assert code is not None, (name, res.grade, res.error, [n["msg"] for n in res.notes])
    compile(code, name, "exec")
    body = code.split("\n", 4)[-1]
    assert "ui.Placeholder(" not in body                       # 0.4.0: all ten are real widgets now
    assert "# TODO" not in code
    if name == "Toplevel_and_dialogs":                        # 0.5.2: file/ask dialogs are real, blocking calls
        assert "ui.askopenfilename(" in body and "ui.askstring(" in body and "ui.ask(" in body
    assert res.grade in ("safe", "review"), (res.grade, [n["msg"] for n in res.notes])


core = None
try:
    from tk4k import _core as core  # noqa: F811
except ImportError:
    pass


@pytest.mark.skipif(core is None, reason="compiled core not built")
@pytest.mark.parametrize("name", sorted(COMPONENTS))
def test_component_runs_headless_and_reports(name, capsys):
    import tk4k
    from tk4k.testing import Harness
    code, _ = port_source(COMPONENTS[name], name)
    box = {}

    def fake(self):
        h = Harness(self)
        h.step(4)
        h.screenshot()
        box["ok"] = True
        h.close()
        raise SystemExit(0)
    orig = tk4k.Window.run
    tk4k.Window.run = fake
    tk4k.dialog_answers[:] = [None]       # a dialog before mainloop would wait for a person: answer "cancel"
    try:
        with pytest.raises(SystemExit):
            exec(compile(code, name, "exec"), {"__name__": "__main__", "__file__": name})
    finally:
        tk4k.Window.run = orig
        tk4k.dialog_answers[:] = []
    assert box.get("ok")

@pytest.mark.skipif(core is None, reason="compiled core not built")
def test_widgets_created_in_a_loop_really_appear():
    import tk4k
    from tk4k.testing import Harness
    code, _ = port_source(EDGE["widgets_in_loop"], "x")
    seen = {}

    def fake(self):
        h = Harness(self)
        h.step(3)
        seen["n"] = sum(1 for c in self._children if isinstance(c, tk4k.Button))
        h.close()
        raise SystemExit(0)
    orig = tk4k.Window.run
    tk4k.Window.run = fake
    try:
        with pytest.raises(SystemExit):
            exec(compile(code, "x", "exec"), {"__name__": "__main__", "__file__": "x"})
    finally:
        tk4k.Window.run = orig
    assert seen["n"] == 3


def test_translating_a_translated_file_is_a_clean_skip():
    code, _ = port_source(EDGE["plain_tkinter"], "a")
    again, res = port_source(code, "a_tk4k")
    assert again is None and res.grade == "skipped"
