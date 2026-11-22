"""TK 4K tests. Run: python -m pytest tests -q   (needs the built native module on the path)

Everything here runs without a screen: SDL's 'dummy' video driver + the software renderer.
"""
import os
import subprocess
import sys
import textwrap
import threading
import time

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("TK4K_RENDERER", "software")

import tk4k as ui  # noqa: E402
from tk4k.testing import Harness  # noqa: E402

SRC = os.path.join(os.path.dirname(__file__), "..", "src")


@pytest.fixture
def make():
    made = []

    def _make(build, **kw):
        with ui.Window("t", size=kw.pop("size", (420, 300)), theme=kw.pop("theme", "dark"), **kw) as win:
            ctx = build(win)
        h = Harness(win)
        made.append(h)
        return h, ctx

    yield _make
    for h in made:
        h.close()


def test_button_click_runs_callback_once(make):
    hits = []
    h, b = make(lambda w: ui.Button("Go", on_click=lambda: hits.append(1)))
    h.click(b)
    assert hits == [1] and b.clicks == 1


def test_entry_typing_binding_and_backspace(make):
    v = ui.Var("")
    seen = []
    h, e = make(lambda w: ui.Entry(var=v, on_change=seen.append))
    h.click(e)
    h.type("abc")
    assert v.get() == "abc" and e.text == "abc" and seen[-1] == "abc"
    h.key("backspace")
    assert v.get() == "ab"


def test_entry_submit_on_enter_and_readonly(make):
    got = []
    h, (e, ro) = make(lambda w: (ui.Entry(on_submit=got.append), ui.Entry("fixed", readonly=True)))
    h.click(e)
    h.type("hi")
    h.key("enter")
    assert got == ["hi"]
    h.click(ro)
    h.type("zzz")
    assert ro.text == "fixed"


def test_checkbox_toggles_and_notifies(make):
    seen = []
    h, c = make(lambda w: ui.Checkbox("on?", on_change=seen.append))
    assert c.checked is False
    h.click(c)
    assert c.checked is True and seen == [True]
    h.click(c)
    assert c.checked is False and seen == [True, False]


def test_slider_drag_changes_value_within_range(make):
    h, s = make(lambda w: ui.Slider(10, 20, value=10, fmt="%.1f"))
    h.drag(s, 0.1, 0.9)
    assert 10 <= s.value <= 20 and s.value > 17


def test_var_trace_fires_only_on_change_and_label_follows(make):
    v = ui.Var("a")
    log = []
    v.trace(log.append)
    h, lab = make(lambda w: ui.Label(v))
    v.set("b")
    v.set("b")  # unchanged: no second call
    h.step(2)
    assert log == ["b"]


def test_row_column_grid_layout_geometry(make):
    def build(w):
        with ui.Row() as r:
            a, b = ui.Button("A", width=60), ui.Button("B", width=60)
        with ui.Column() as c:
            d, e = ui.Button("D"), ui.Button("E")
        with ui.Grid(columns=2, weights=[1, 1]) as g:
            g1, g2, g3, g4 = (ui.Button(t) for t in "1234")
        return a, b, d, e, g1, g2, g3, g4

    h, (a, b, d, e, g1, g2, g3, g4) = make(build)
    assert a.rect[1] == b.rect[1] and b.rect[0] > a.rect[0] + a.rect[2] - 1  # side by side
    assert d.rect[0] == e.rect[0] and e.rect[1] > d.rect[1]                  # stacked
    assert g1.rect[0] == g3.rect[0] and g2.rect[0] == g4.rect[0]             # columns line up
    assert g1.rect[1] == g2.rect[1] and g3.rect[1] > g1.rect[1]              # rows line up


def test_disabled_button_ignores_clicks_and_hidden_is_not_drawn(make):
    hits = []
    h, (b, hidden) = make(lambda w: (ui.Button("x", on_click=lambda: hits.append(1)), ui.Button("y")))
    h.click(b)
    assert hits == [1]
    b.enabled = False
    h.step(3)
    h.click(b)
    assert hits == [1]
    hidden.visible = False
    h.step(3)
    before = hidden.rect
    b.enabled = True
    h.step(3)
    assert hidden.rect == before  # not redrawn while invisible


def test_callback_errors_are_reported_not_fatal_when_not_strict(make, capsys):
    h, b = make(lambda w: ui.Button("boom", on_click=lambda: 1 / 0))
    h.win.strict = False
    h.click(b)
    assert "ZeroDivisionError" in capsys.readouterr().err
    h.step(2)  # still alive


def test_callback_errors_stop_strict_runs(make):
    h, b = make(lambda w: ui.Button("boom", on_click=lambda: 1 / 0))
    with pytest.raises(ZeroDivisionError):
        h.click(b)


def test_tree_can_change_inside_a_callback(make):
    def build(w):
        col = ui.Column()
        with col:
            btn = ui.Button("add", on_click=lambda: ui.Label("new", parent=col))
        return col, btn

    h, (col, btn) = make(build)
    h.click(btn)
    h.step(2)
    assert len(col._children) == 2


def test_theme_switch_changes_pixels(make):
    h, _ = make(lambda w: ui.Label("x"))
    dark = h.screenshot().getpixel((300, 200))
    h.win.set_theme("light")
    light = h.screenshot().getpixel((300, 200))
    assert dark != light and sum(light[:3]) > sum(dark[:3])


def test_custom_theme_accent(make):
    t = ui.Theme.make(dark=True, accent=0xFF0000)
    h, b = make(lambda w: ui.Button("red", primary=True), theme=t)
    x, y, w, hh = b.rect
    px = h.screenshot().getpixel((int(x + 4), int(y + hh / 2)))
    assert px[0] > 180 and px[1] < 90 and px[2] < 90


def test_after_and_post_run_on_ui_thread_and_cancel_works(make):
    h, _ = make(lambda w: ui.Label("x"))
    log = []
    tid = h.win.after(0, log.append, "gone")
    h.win.after_cancel(tid)
    h.win.after(0, log.append, "kept")
    h.win.post(log.append, "posted")
    h.step(2)
    assert log == ["posted", "kept"]


def test_post_from_worker_thread(make):
    v = ui.Var(0)
    h, _ = make(lambda w: ui.Label(v))
    t = threading.Thread(target=lambda: h.win.post(v.set, 42))
    t.start()
    t.join()
    h.step(2)
    assert v.get() == 42


def test_toast_appears_then_disappears(make):
    h, _ = make(lambda w: ui.Label("x"))
    h.win.toast("hello toast", seconds=0.2)
    h.step(2)
    assert h.win._toasts
    time.sleep(0.3)
    h.step(2)
    assert not h.win._toasts


# ----------------------------------------------------------- real loop, in a child process
def _child(code: str, timeout=60):
    env = dict(os.environ, PYTHONPATH=SRC, SDL_VIDEODRIVER="dummy", TK4K_RENDERER="software")
    r = subprocess.run([sys.executable, "-c", textwrap.dedent(code)], env=env, capture_output=True,
                       text=True, timeout=timeout)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def test_idle_window_draws_almost_nothing_and_uses_almost_no_cpu():
    out = _child("""
        import time, tk4k as ui
        from tk4k import _core
        with ui.Window("idle", size=(400, 300)) as win:
            ui.Label("hello"); ui.Entry(); ui.Button("b")
        win.after(3000, win.quit)
        c0 = time.process_time(); w0 = time.monotonic()
        win.run()
        cpu, wall = time.process_time() - c0, time.monotonic() - w0
        print(f"{cpu / wall * 100:.2f} {_core.frame_count()} {wall:.2f}")
    """)
    cpu_pct, frames, wall = map(float, out.split())
    assert wall >= 2.9
    assert frames <= 12, f"idle window drew {frames} frames"
    assert cpu_pct < 8.0, f"idle CPU {cpu_pct}%"   # includes start-up; steady idle is ~0


def test_busy_bar_redraws_only_while_visible():
    out = _child("""
        import time, tk4k as ui
        from tk4k import _core
        with ui.Window("busy", size=(300, 120)) as win:
            bar = ui.Progress(None)
        win.after(1000, lambda: setattr(bar, "visible", False))
        win.after(2500, win.quit)
        win.run()
        print(_core.frame_count())
    """)
    frames = int(out)
    assert 10 < frames < 60  # ~20/s for 1 s, then nothing for 1.5 s


def test_worker_thread_can_drive_ui_in_real_loop():
    out = _child("""
        import threading, time, tk4k as ui
        v = ui.Var(0)
        with ui.Window("w", size=(300, 120)) as win:
            ui.Label(v)
        def work():
            for i in range(1, 6):
                time.sleep(0.05); win.post(v.set, i)
            win.post(win.quit)
        threading.Thread(target=work, daemon=True).start()
        win.run()
        print(v.get())
    """)
    assert out == "5"
