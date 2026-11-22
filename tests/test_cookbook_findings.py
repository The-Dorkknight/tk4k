"""0.5.3: what a whole real project taught us (Tkinter GUI Application Development Cookbook: 65 files, run and clicked)."""
import pytest

pytest.importorskip("tk4k._core")
import tk4k as ui  # noqa: E402
from tk4k.port import port_source  # noqa: E402
from tk4k.testing import Harness  # noqa: E402


def _run_headless(win, steps=3):
    h = Harness(win)
    h.step(steps)
    return h


# ------------------------------------------------------------------------------------------- the porter
def test_kwargs_forwarding_and_star_values_and_constants():
    src = '''
import tkinter as tk
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.v = tk.StringVar()
        self.arrows = (tk.NONE, tk.FIRST, tk.LAST, tk.BOTH)
        tk.OptionMenu(self, self.v, *self.arrows).pack()
        self.make(name="header", text="hello")
        self.c = tk.Canvas(self)
        self.c.delete(tk.ALL)
        self.c.itemconfig(tk.CURRENT, fill="red")
    def make(self, **options):
        tk.Label(self, **options).pack(padx=20, pady=5, anchor=tk.W)
App().mainloop()
'''
    code, res = port_source(src, "a")
    assert code and res.grade != "unsafe"
    assert "ui._with_options(" in code and "options)" in code
    assert "[*self.arrows]" in code
    assert "'first'" in code and "'all'" in code and "'current'" in code
    assert "ui.Label(options" not in code            # the **options used to land as a positional text


def test_messagebox_functions_passed_as_values_become_real_dialogs():
    src = '''
import tkinter as tk
import tkinter.messagebox as mb
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.make(mb.askyesno, "t", "m")
    def make(self, dialog, title, msg):
        tk.Button(self, text=title, command=lambda: print(dialog(title, msg))).pack()
App().mainloop()
'''
    code, res = port_source(src, "a")
    assert "ui.askyesno" in code and "ui.unsupported" not in code.split("import tk4k as ui", 1)[1]
    assert res.grade != "unsafe"


# ------------------------------------------------------------------------------------------- run time
def test_var_trace_old_and_new_forms_and_remove():
    win = ui.Window("t", size=(300, 200))
    with win:
        ui.Label("x")
    h = _run_headless(win, 2)
    v = ui.Var("a")
    seen = []
    v.trace("w", lambda *a: seen.append(("old", a[2])))
    tid = v.trace_add("write", lambda *a: seen.append(("new", a[2])))
    v.set("b")
    h.step(2)                                         # trace callbacks run between frames
    assert seen == [("old", "write"), ("new", "write")]
    v.trace_remove("write", tid)
    seen.clear()
    v.set("c")
    h.step(2)
    assert seen == [("old", "write")]
    got = []
    v.trace(lambda x: got.append(x))                 # TK 4K's own one-argument form still works
    v.set("d")
    h.step(2)
    assert got == ["d"]
    h.close()


def test_window_wm_calls_take_any_arguments():
    win = ui.Window("t", size=(300, 200))
    win.update("idletasks")
    win.iconbitmap("x.ico")
    win.option_add("*font", "helvetica 10")
    win.attributes("-topmost", 1)


def test_default_root_a_widget_without_a_parent_joins_the_window():
    win = ui.Window("t", size=(300, 200))
    f = ui.Frame()
    assert f.master is win and f in win._children


def test_size_attribute_of_the_program_does_not_break_the_window():
    class App(ui.Window):
        def __init__(self):
            super().__init__("t", size=(320, 240))
            self.size = ui.Var("10")                 # the program's own attribute, like tkinter code does
    a = App()
    assert a.size.get() == "10"
    _run_headless(a).close()
    assert a._size == (320, 240)


def test_toplevel_subclass_with_its_own_open_and_close():
    win = ui.Window("t", size=(300, 200))
    log = []

    class Form(ui.Toplevel):
        def __init__(self, master):
            super().__init__(master)
            self.name = ui.Var("")

        def open(self):                               # overrides TK 4K's own open(); must not be called by __init__
            log.append("user open")
            return self.name.get()

        def close(self):
            log.append("user close")
    f = Form(win)
    assert log == [] and f.open() == "" and f.winfo_exists() == 1


def test_mainloop_does_not_call_a_users_run_method():
    ran = []

    class App(ui.Window):
        def run(self):                                # the usual `def run(self): self.mainloop()`
            ran.append("run")
            self.mainloop()
    app = App()
    orig = ui.Window.run
    ui.Window.run = lambda self: ran.append("loop")
    try:
        app.run()
    finally:
        ui.Window.run = orig
    assert ran == ["run", "loop"]                     # no recursion


def test_notebook_event_fires_when_first_shown_and_traversal_is_accepted():
    win = ui.Window("t", size=(400, 300))
    seen = []
    with win:
        tabs = ui.Tabs()
        with tabs:
            with ui.Tab("One"):
                ui.Label("a")
            with ui.Tab("Two"):
                ui.Label("b")
    tabs.bind("<<NotebookTabChanged>>", lambda e: seen.append(1))
    tabs.enable_traversal()
    _run_headless(win, 4).close()
    assert seen == [1]


def test_menu_radiobutton_sets_its_variable():
    m = ui.Menu()
    v = ui.Var("a")
    m.add_radiobutton(label="B", variable=v, value="b")
    m.invoke(0)
    assert v.get() == "b"


def test_canvas_reports_tks_default_size_before_the_first_frame():
    win = ui.Window("t", size=(500, 400))
    with win:
        c = ui.Canvas()
    assert (c.winfo_width(), c.winfo_height()) == (378, 265)


def test_blocking_dialog_functions_passed_around():
    ui.dialog_answers[:] = [False, True]
    try:
        assert ui.askyesno("t", "m") is False
        assert ui.askokcancel("t", "m") is True
    finally:
        ui.dialog_answers[:] = []
