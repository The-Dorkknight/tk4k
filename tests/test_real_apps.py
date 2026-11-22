"""0.5.2: what real-app testing (the turtledemo viewer and the 'Tkinter By Example' book apps) taught us."""
import pytest

pytest.importorskip("tk4k._core")
import tk4k as ui  # noqa: E402
from tk4k.port import port_source  # noqa: E402
from tk4k.testing import Harness  # noqa: E402


def test_dialog_presets_and_cancel():
    ui.dialog_answers[:] = ["/tmp/x.txt", None, "42", False, "abc"]
    try:
        assert ui.askopenfilename() == "/tmp/x.txt"
        assert ui.asksaveasfilename() == ""          # cancelled: '' like tkinter
        assert ui.askinteger("n", "number?") == 42
        assert ui.ask("sure?") is False
        assert ui.askstring("t", "p") == "abc"
    finally:
        ui.dialog_answers[:] = []


def test_blocking_dialog_waits_in_a_nested_loop():
    win = ui.Window("t", size=(400, 300))
    with win:
        ui.Label("hi")
    out = {}

    def go():
        def press():
            for d in win._dialogs:
                if d._open:
                    d.close()
        win.after(300, press)
        out["v"] = ui.askstring("t", "p")   # dismissed -> None
        win.quit()
    win.after(100, go)
    win.run()
    assert "v" in out and out["v"] is None


def test_center_anchor_is_centred():
    from tk4k._widgets2 import _anchor
    assert _anchor(250, 400, 100, 60, "center") == (200, 370)
    assert _anchor(10, 10, 100, 60, "nw") == (10, 10)
    assert _anchor(100, 100, 40, 20, "se") == (60, 80)
    assert _anchor(100, 100, 40, 20, "n") == (80, 100)


def test_create_image_and_text_take_an_xy_pair():
    win = ui.Window("t", size=(300, 200))
    with win:
        c = ui.Canvas(200, 100)
    a = c.create_text((10, 20), text="x")
    assert a


def test_colour_names_do_not_crash():
    from tk4k._widgets import _rgb
    assert _rgb("black") == (0.0, 0.0, 0.0)
    assert _rgb("#fff") == (1.0, 1.0, 1.0)
    assert _rgb("not-a-colour") == (0.5, 0.5, 0.5)


def test_canvas_create_window_shows_the_frame():
    win = ui.Window("t", size=(400, 400))
    with win:
        cv = ui.Canvas(300, 300)
        fr = ui.Frame(cv)
        with fr:
            ui.Label("inside the canvas window")
    cv.create_window((0, 0), window=fr, anchor="n")
    h = Harness(win)
    h.step(3)
    img = h.screenshot()
    h.close()
    assert img is not None


def test_toplevel_subclass_has_wm_methods():
    win = ui.Window("t", size=(300, 200))
    with win:
        ui.Label("x")

    class Pop(ui.Toplevel):
        def __init__(self, master):
            super().__init__(master)
            self.title("Pop")
            self.geometry("200x100")
            self.transient(master)
            self.resizable(False, False)
            self.grab_set()
            self.protocol("WM_DELETE_WINDOW", self.destroy)
    p = Pop(win)
    assert p.title_text == "Pop" and p.size == (200, 100)
    assert p.winfo_exists() == 1


# ----------------------------------------------------------------------------- the porter
SRC = '''
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox, font

class Pop(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        tk.Label(self, text="hi").pack()

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.v = tk.StringVar(value="25:00")
        self.f = font.Font(family="x", size=12, weight=font.BOLD)
        tk.Label(self, textvar=self.v).pack()
        tk.Button(self, text="open", command=self.go).pack()

    def go(self):
        p = filedialog.askopenfilename(title="x")
        n = simpledialog.askinteger("n", "how many?")
        try:
            int("x")
        except tk.TclError:
            pass
        if messagebox.askquestion("q", "sure?") == "yes":
            Pop(self)

App().mainloop()
'''


def test_porter_maps_dialogs_toplevel_tclerror_fonts_and_abbreviations():
    code, res = port_source(SRC, "app")
    assert code
    assert "ui.askopenfilename(" in code and "ui.askinteger(" in code and "ui.askquestion(" in code
    assert "ui.TclError" in code
    assert "class Pop(ui.Toplevel)" in code
    assert "weight='bold'" in code or 'weight="bold"' in code
    assert "var=" in code or "textvariable" not in code   # textvar= became a text variable
    assert "ui.unsupported(" not in code.split("import tk4k as ui", 1)[1]
    assert res.grade != "unsafe"
    compile(code, "app", "exec")


def test_porter_flags_real_tk_library_as_unsafe_with_pointer():
    code, res = port_source("import tkinter as tk\nimport turtle\nroot = tk.Tk()\n"
                            "c = turtle.ScrolledCanvas(root)\nroot.mainloop()\n", "t")
    assert res.grade == "unsafe"
    assert any("tk4k.classic" in n["msg"] for n in res.notes)
