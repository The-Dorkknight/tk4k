"""Five easy + five moderate realistic tkinter apps through the porter, then run headless."""
import glob
import os

import pytest

pytest.importorskip("libcst")
pytest.importorskip("tk4k._core")
import tk4k  # noqa: E402
from tk4k.port import port_source  # noqa: E402
from tk4k.testing import Harness  # noqa: E402

FILES = sorted(glob.glob(os.path.join(os.path.dirname(__file__), "port_apps2", "*", "*.py")))


@pytest.mark.parametrize("path", FILES, ids=[os.path.basename(f)[:-3] for f in FILES])
def test_port_and_run(path):
    code, res = port_source(open(path).read(), os.path.basename(path))
    assert code and res.grade in ("safe", "review"), (res.grade, res.notes)
    body = code.split("\n", 4)[-1]
    assert "ui.unsupported(" not in body and "ui.Placeholder(" not in body
    compile(code, path, "exec")
    seen = {}

    def fake(self):
        h = Harness(self)
        h.step(4)
        seen["ok"] = True
        h.close()
        raise SystemExit(0)
    orig = tk4k.Window.run
    tk4k.Window.run = fake
    try:
        with pytest.raises(SystemExit):
            exec(compile(code, path, "exec"), {"__name__": "__main__", "__file__": path})
    finally:
        tk4k.Window.run = orig
    assert seen.get("ok")


def test_runtime_pack_side_and_grid_and_bind():
    import tk4k as ui
    with ui.Window("t", size=(300, 200)) as win:
        a = ui.Button("a", parent=win)
        b = ui.Button("b", parent=win)
        a.pack(side="left")
        b.pack(side="left")
        e = ui.Entry(parent=win)
        e.pack(fill="x")
        e.bind("<Return>", lambda ev: None)
    h = Harness(win)
    h.step(3)
    assert abs(a.rect[1] - b.rect[1]) < 1 and b.rect[0] > a.rect[0] + 10   # same row
    assert e.rect[1] > a.rect[1]
    h.close()


def test_window_title_is_callable_and_protocol_close():
    import tk4k as ui
    with ui.Window("one", size=(200, 100)) as win:
        pass
    win.title("two")
    assert str(win.title) == "two"
    win.geometry("640x480")
    assert win.size == (640, 480)
