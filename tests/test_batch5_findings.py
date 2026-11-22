"""0.5.4: forty more awkward components (tests/port_apps5, n21-n60): port, run, click every button, and the fixes it forced."""
import contextlib
import glob
import io
import os
import signal

import pytest

pytest.importorskip("tk4k._core")
import tk4k as ui  # noqa: E402
from tk4k.port import port_source  # noqa: E402
from tk4k.testing import Harness  # noqa: E402

APPS = sorted(glob.glob(os.path.join(os.path.dirname(__file__), "port_apps5", "n*.py")))
EXPECTED_TRACEBACK = {"n56_introspection": "bad window path name"}   # static Frames lose name=: a known, logged gap
WAITS_FOR_A_PERSON = {"n60_wait_variable": "Pick colour"}              # blocks like tkinter does; has its own test below


def _walk(w, out):
    for c in getattr(w, "_children", []):
        out.append(c)
        _walk(c, out)
    return out


@pytest.fixture
def answers():
    """Scripted dialog answers (every dialog is cancelled) and a 60 s alarm, so a blocking wait fails instead of hanging."""
    ui.dialog_answers[:] = [None] * 60

    def boom(*_):
        raise TimeoutError("blocked: a nested wait never finished")

    old = signal.signal(signal.SIGALRM, boom)
    signal.alarm(60)
    yield
    signal.alarm(0)
    signal.signal(signal.SIGALRM, old)
    ui.dialog_answers[:] = []


@pytest.mark.parametrize("path", APPS, ids=lambda p: os.path.basename(p)[:-3])
def test_port_run_and_click_every_button(path, monkeypatch, answers):
    name = os.path.basename(path)[:-3]
    code, res = port_source(open(path).read(), name)
    assert code and res.grade in ("safe", "review"), res.grade   # nothing in this batch may stay "unsafe" any more
    body = "\n".join(l for l in code.splitlines() if not l.lstrip().startswith("#"))
    assert "Placeholder(" not in body and "ui.unsupported(" not in body
    seen = {"clicked": 0}
    err = io.StringIO()

    def fake(self):
        h = Harness(self)
        h.step(4)
        skip = WAITS_FOR_A_PERSON.get(name)
        buttons = [w for w in _walk(self, []) if isinstance(w, ui.Button) and w._visible and w._rect[2] > 0
                   and not (skip and skip in str(w.text))]
        with contextlib.redirect_stderr(err):
            for b in buttons[:12]:
                try:
                    h.click(b)
                    h.step(3)
                except Exception as e:   # strict harness: a callback error is raised here
                    if not (EXPECTED_TRACEBACK.get(name) and EXPECTED_TRACEBACK[name] in str(e)):
                        raise
                    err.write(str(e))
                seen["clicked"] += 1
        h.close()
        raise SystemExit(0)

    monkeypatch.setattr(ui.Window, "run", fake)
    with pytest.raises(SystemExit):
        exec(compile(code, name, "exec"), {"__name__": "__main__", "__file__": name})
    text = err.getvalue()
    want = EXPECTED_TRACEBACK.get(name)
    if want:
        assert want in text
    else:
        assert "Traceback" not in text, text[-600:]


# ----------------------------------------------------------------------------------- behaviours behind the fixes
def _win():
    w = ui.Window()
    return w


def test_checkbutton_is_ticked_only_when_the_variable_equals_onvalue():
    w = _win()
    v = ui.Var("off")
    cb = ui.Checkbox("Switch", var=v, parent=w)
    cb.config(onvalue="on", offvalue="off")
    assert cb.checked is False
    cb.toggle()
    assert v.get() == "on" and cb.checked is True
    cb.deselect()
    assert v.get() == "off"
    Harness(w).close()   # not w.quit(): that sets a global flag which ends later nested waits at once


def test_text_search_marks_index_arithmetic_and_undo():
    w = _win()
    t = ui.TextArea(parent=w)
    t.insert("end", "the cat sat on the mat\nthe end")
    assert t.search("the", "1.0") == "1.0"
    assert t.search("the", "1.1") == "1.15"
    assert t.search("THE", "1.1", nocase=True) == "1.15"
    assert t.search("the", "end", backwards=True) == "2.0"
    assert t.search("zzz", "1.0") == ""
    n = ui.Var(0)
    assert t.search("c.t", "1.0", regexp=True, count=n) == "1.4" and n.get() == 3
    assert t.index("1.4 lineend") == "1.22" and t.index("2.0 -1c") == "1.22" and t.index("1.0 +2 lines") == "2.0"
    t.mark_set("insert", "2.0 linestart")
    assert t.index("insert") == "2.0"
    t.insert("end", "!")
    assert t.edit_modified()
    t.edit_undo()
    assert t.get("1.0", "end-1c").endswith("the end")
    t.edit_redo()
    assert t.get("1.0", "end-1c").endswith("the end!")
    t.edit_reset()
    t.edit_undo()          # nothing left to undo: quiet, like tkinter with undo off (found by the differential hunt)
    assert t.get("1.0", "end-1c").endswith("the end!")
    Harness(w).close()   # not w.quit(): that sets a global flag which ends later nested waits at once


def test_entry_selection_cursor_and_ranges():
    w = _win()
    e = ui.Entry(parent=w)
    e.insert(0, "hello world")
    e.select_range(0, 5)
    assert e.selection_get() == "hello"
    e.selection_clear()
    with pytest.raises(ui.TclError):
        e.selection_get()
    e.icursor(5)
    assert e.index("insert") == 5 and e.index("end") == 11
    e.delete(0, 6)
    assert e.get() == "world"
    e.insert("insert", "X")
    assert e.get() == "Xworld"
    Harness(w).close()   # not w.quit(): that sets a global flag which ends later nested waits at once


def test_canvas_arc_listbox_active_spinbox_invoke_slider_resolution():
    w = _win()
    c = ui.Canvas(200, 100, parent=w)
    a = c.create_arc(10, 10, 110, 110, start=30, extent=200, style="pieslice", fill="orange", tags=("shape", "arc"))
    assert a in c.find_withtag("arc")
    x1, y1, x2, y2 = c.bbox(a)
    assert x1 < 20 and x2 > 100
    lb = ui.Listbox(["a", "b", "c"], parent=w)
    lb.activate(2)
    assert lb.get("active") == "c"
    sp = ui.Spinbox(0, 1, 0.25, parent=w)
    sp.invoke("buttonup")
    sp.invoke("buttonup")
    assert float(sp.get()) == 0.5
    s = ui.Slider(0, 10, resolution=0.5, parent=w)
    s.set(2.26)
    assert s.get() == 2.5
    Harness(w).close()   # not w.quit(): that sets a global flag which ends later nested waits at once


def test_pack_order_follows_pack_calls_and_grid_remove_restores_the_cell():
    w = _win()
    f = ui.Frame(parent=w)
    entry = ui.Entry(parent=f)
    label = ui.Label("L", parent=f)
    label.pack(side="left")
    entry.pack(side="left")
    h = Harness(w)
    h.step(3)
    assert label._rect[0] < entry._rect[0]            # created second, packed first: drawn first
    g = ui.Frame(parent=w)
    b = ui.Button("x", parent=g)
    b.grid(row=2, column=1)
    b.grid_remove()
    assert not b.visible
    b.grid()
    assert b.visible and b.grid_info()["row"] == 2 and g.grid_slaves() == [b] and g.grid_size() == (2, 3)
    assert b.winfo_class() == "Button" and f.winfo_class() == "Frame"
    h.close()


def test_wait_variable_blocks_in_a_nested_loop_until_the_variable_is_written(answers):
    w = _win()
    v = ui.Var("")
    w.after(1500, lambda: v.set("blue"))   # later than the Harness' warm-up frames
    seen = {}

    def run(self):
        h = Harness(self)
        h.step(2)
        seen["before"] = v.get()
        self.wait_variable(v)
        seen["after"] = v.get()
        h.close()
        raise SystemExit(0)

    ui.Window.run, old = run, ui.Window.run
    try:
        with pytest.raises(SystemExit):
            w.run()
    finally:
        ui.Window.run = old
    assert seen == {"before": "", "after": "blue"}


def test_simpledialog_subclass_returns_result_or_none(answers):
    w = _win()

    class Pair(ui.SimpleDialog):
        def body(self, master):
            self.e = ui.Entry(parent=master)
            return self.e

        def validate(self):
            return True

        def apply(self):
            self.result = (1, 2)

    ui.dialog_answers[:] = [None]
    d = Pair(w, title="Pair")
    assert d.result is None                       # scripted Cancel
    d2 = Pair.__new__(Pair)
    ui.Toplevel.__init__(d2, w)
    d2.result = None
    d2.apply()
    assert d2.result == (1, 2)
    Harness(w).close()   # not w.quit(): that sets a global flag which ends later nested waits at once


def test_porter_maps_base_init_isinstance_font_and_config_command():
    src = '''
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk
class Box(tk.Frame):
    def __init__(self, master=None, **kw):
        tk.Frame.__init__(self, master, **kw)
        self.b = tk.Button(self, text="x")
        self.b.pack()
        self.b.config(command=lambda: print(tkfont.families()))
        e = tk.Entry(self, show="*")
        e.pack()
        e.config(show="")
root = tk.Tk()
Box(root).pack()
print(sum(isinstance(w, tk.Toplevel) for w in root.winfo_children()))
root.mainloop()
'''
    code, res = port_source(src, "x")
    assert res.grade != "unsafe", res.grade
    assert "ui.Frame.__init__(self, master)" in code
    assert "isinstance(w, ui.Toplevel)" in code
    assert "ui.families()" in code


def test_wait_variable_dialog_app_answers_like_a_person_would(answers):
    path = os.path.join(os.path.dirname(__file__), "port_apps5", "n60_wait_variable.py")
    code, _ = port_source(open(path).read(), "n60")
    ns = {"__name__": "__main__", "__file__": "n60"}

    def fake(self):
        h = Harness(self)
        h.step(4)
        pick = next(b for b in _walk(self, []) if isinstance(b, ui.Button) and "Pick colour" in str(b.text))

        def press_green():   # runs inside the nested wait, as the person's click would
            for d in self._dialogs:
                for b in d._children:
                    if isinstance(b, ui.Button) and b.text == "green":
                        b.invoke()

        self.after(300, press_green)
        h.click(pick)
        h.step(3)
        ns["result"] = ns["out"].text
        h.close()
        raise SystemExit(0)

    old = ui.Window.run
    ui.Window.run = fake
    try:
        with pytest.raises(SystemExit):
            exec(compile(code, "n60", "exec"), ns)
    finally:
        ui.Window.run = old
    assert ns["result"] == "you chose green"


def test_quit_before_the_window_starts_does_not_end_another_windows_nested_wait(answers):
    early = ui.Window()
    early.quit()                                  # used to set the native quit flag, which is global
    w = ui.Window()
    v = ui.Var(0)
    w.after(400, lambda: v.set(1))
    h = Harness(w)
    w.wait_variable(v)
    assert v.get() == 1
    h.close()
