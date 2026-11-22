"""tk4k.port: translation, placeholders, alerts, logs and QR error reports.

Translation tests need only LibCST. Tests that run a translated app need the compiled core."""
import hashlib
import json
import os
import sys

import pytest

pytest.importorskip("libcst")
from tk4k import _alerts  # noqa: E402
from tk4k.port import port_file, port_source  # noqa: E402
from tk4k.port.__main__ import main as port_main  # noqa: E402

APPS = os.path.join(os.path.dirname(__file__), "port_apps")


@pytest.fixture(autouse=True)
def clean_events(monkeypatch):
    monkeypatch.setattr(_alerts, "install_alerts", lambda *a, **k: None)   # no log files or exit footers from test runs
    _alerts.reset()
    yield
    _alerts.reset()


def _copy(tmp_path, name):
    dst = tmp_path / name
    dst.write_text(open(os.path.join(APPS, name)).read())
    return str(dst)


def test_simple_app_translates_with_no_todo(tmp_path):
    r = port_file(_copy(tmp_path, "unit_converter.py"))
    assert r.grade == "review" and r.todo == 0 and r.error is None
    code = open(r.out_path).read()
    compile(code, "x", "exec")
    assert "import tk4k as ui" in code and "ui.install_alerts(app='unit_converter')" in code
    assert os.path.exists(r.report_path) and os.path.exists(r.log_path)
    assert json.load(open(r.report_path))["grade"] == "review"


def test_original_is_never_modified(tmp_path):
    p = _copy(tmp_path, "classic_widgets.py")
    before = hashlib.sha256(open(p, "rb").read()).hexdigest()
    port_file(p)
    assert hashlib.sha256(open(p, "rb").read()).hexdigest() == before


def test_unsupported_widgets_become_placeholders_not_deleted_lines(tmp_path):
    r = port_file(_copy(tmp_path, "classic_widgets.py"))
    assert r.grade == "unsafe"        # ttk.LabeledScale is still a placeholder (Message became a wrapped Label in 0.5.4)
    code = open(r.out_path).read()
    compile(code, "x", "exec")
    for cls in ("Spinbox", "Radio", "Listbox", "Scrollbar", "Menu"):   # 0.4.0: real widgets, not placeholders
        assert f"ui.{cls}(" in code
    assert "# TODO tk4k" not in code and "\n    pass" not in code   # no commented-out / emptied lines
    assert "people = ui.Spinbox(" in code and "ui.Placeholder('ttk.LabeledScale'" in code                             # variables later lines use still exist


def test_tkinter_calls_in_expressions_do_not_leave_names_behind():
    src = ("import tkinter as tk\nfrom tkinter import messagebox, filedialog\nroot = tk.Tk()\n"
           "b = tk.Button(root, text='x')\nb.pack(side=tk.LEFT)\n"
           "def go():\n    if messagebox.askyesno('t', 'q'):\n        p = filedialog.askopenfilename()\n"
           "        messagebox.showinfo('t', p)\nroot.mainloop()\n")
    code, res = port_source(src, "t")
    assert code is not None
    assert "tkinter" not in code.replace("tkinter.", "").replace("'tkinter", "")  # only inside ui.unsupported text
    compile(code, "t", "exec")
    assert "ui.unsupported('tkinter.messagebox.askyesno(...)'" in code
    assert "root.toast(p)" in code


def test_tkinter_constants_become_plain_values():
    src = ("import tkinter as tk\nroot = tk.Tk()\nlb = tk.Label(root, text='a')\nlb.pack(side=tk.LEFT)\n"
           "def f():\n    print(tk.END, tk.W)\nroot.mainloop()\n")
    code, _ = port_source(src, "t")
    assert "print('end', 'w')" in code


def test_class_based_ui_is_translated_in_imperative_mode(tmp_path):
    r = port_file(_copy(tmp_path, "class_based.py"))
    assert r.grade in ("review", "unsafe") and r.out_path           # 0.4.0: class-based apps are translated
    compile(open(r.out_path).read(), "x", "exec")


def test_broken_source_is_reported_not_raised(tmp_path):
    p = tmp_path / "broken.py"
    p.write_text("import tkinter\nroot = tkinter.Tk(\n")
    r = port_file(str(p))
    assert r.grade == "failed" and "SyntaxError" in r.error and r.out_path is None
    assert r.payload and os.path.exists(r.report_path)
    assert any(e["kind"] == "parse" for e in _alerts.events())


def test_compact_payload_round_trips_and_stays_small():
    for i in range(12):
        _alerts.note("placeholder", f"Spinbox s{i} is not in TK 4K yet", i)
    p = _alerts.compact_payload("myapp")
    assert p.startswith("TK4K1-") and all(c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567-0123456789" for c in p)
    d = _alerts.decode_payload(" ".join([p[:30], p[30:]]))
    assert d["app"] == "myapp" and len(d["e"]) == 8 and d["more"] == 4
    assert "placeholder" in _alerts.describe(d)
    assert len(p) < 500


def test_report_png_written_when_unsafe(tmp_path):
    pytest.importorskip("segno")
    r = port_file(_copy(tmp_path, "classic_widgets.py"))
    assert r.qr_path and os.path.getsize(r.qr_path) > 200
    ok = port_file(_copy(tmp_path, "unit_converter.py"))
    assert ok.qr_path is None                      # nothing wrong, no QR unless asked
    assert port_file(_copy(tmp_path, "unit_converter.py"), qr=True).qr_path


def test_errcode_report_when_errcode_is_installed(tmp_path):
    pytest.importorskip("errcode")
    r = port_file(_copy(tmp_path, "classic_widgets.py"))
    assert r.payload.startswith("EC2-")
    import errcode
    out = errcode.decode(r.payload)
    assert any("TK4K_TODO" in l or "903" in l for l in out.lines())


def test_cli_folder_grades_and_decode(tmp_path, capsys):
    for n in ("unit_converter.py", "classic_widgets.py", "class_based.py"):
        _copy(tmp_path, n)
    assert port_main([str(tmp_path), "--check", "--no-qr"]) == 1
    assert not [f for f in os.listdir(tmp_path) if "_tk4k" in f]          # --check writes nothing
    assert "3 files" in capsys.readouterr().err
    _alerts.note("todo", "Spinbox n", 3)
    assert port_main(["--decode", _alerts.compact_payload("x")]) == 0
    assert "Spinbox n" in capsys.readouterr().out


# ---------------------------------------------------------------- run translated apps (needs the compiled core)
core = pytest.importorskip("tk4k._core", reason="compiled core not built")


def _run_headless(path, script):
    import runpy
    import tk4k
    from tk4k.testing import Harness
    box = {}
    orig = tk4k.Window.run

    def fake(self):
        h = Harness(self)
        box["h"], box["win"] = h, self
        script(h, box["ns"])
        h.close()
        raise SystemExit(0)
    tk4k.Window.run = fake
    try:
        ns = {"__name__": "__main__", "__file__": path}
        box["ns"] = ns
        with pytest.raises(SystemExit):
            exec(compile(open(path).read(), path, "exec"), ns)
    finally:
        tk4k.Window.run = orig


def test_translated_app_with_placeholders_runs_and_reports(tmp_path):
    r = port_file(_copy(tmp_path, "classic_widgets.py"))
    seen = {}

    def script(h, ns):
        h.click(ns["bill"]); h.type("60")
        h.click(list(ns["btns"]._children)[0]); h.step(3)
        seen["result"] = ns["result"].get()
        seen["toasts"] = [t[0] for t in ns["root"]._toasts]
    _run_headless(r.out_path, script)
    assert seen["result"] == "Each pays 67.20"                      # the Spinbox placeholder answered get() with 1
    assert any("placeholders" in t for t in seen["toasts"])
    kinds = {e["kind"] for e in _alerts.events()}
    assert {"placeholder"} <= kinds


def test_translated_simple_app_matches_original_behaviour(tmp_path):
    r = port_file(_copy(tmp_path, "unit_converter.py"))
    seen = {}

    def script(h, ns):
        h.click(ns["entry"]); h.key("end")
        for _ in range(8):
            h.key("backspace")
        h.type("42195"); h.click(list(ns["buttons"]._children)[0]); h.step(3)
        seen["ok"] = ns["result"].text
        h.click(ns["entry"])
        for _ in range(8):
            h.key("backspace")
        h.type("abc"); h.click(list(ns["buttons"]._children)[0]); h.step(3)
        seen["toast"] = [t[0] for t in ns["root"]._toasts]
    _run_headless(r.out_path, script)
    assert seen["ok"] == "42.20 km  /  4219500.00 cm"
    assert "Please type a number" in seen["toast"]
    assert not _alerts.events()                                    # a clean port reports nothing at run time


def test_callback_errors_are_recorded(tmp_path):
    import tk4k
    with tk4k.Window("t") as w:
        w.strict = False
    w._fail(ValueError("boom"))
    assert any(e["kind"] == "callback" for e in _alerts.events())


def test_install_alerts_writes_log_and_prints_one_footer(tmp_path, monkeypatch, capsys):
    monkeypatch.undo()                                   # the real install_alerts for this test
    log = tmp_path / "app.tk4k.log"
    for k, v in list(_alerts._state.items()):
        _alerts._state[k] = {"installed": False, "footer_done": False, "qr": False, "errcode": None}.get(k, v)
    _alerts.install_alerts("demo", log_file=str(log), qr=False)
    try:
        _alerts.note("placeholder", "Spinbox 'n' is not in TK 4K yet", 7)
        _alerts.note("placeholder", "Spinbox 'n' is not in TK 4K yet", 7)       # repeat: counted, not logged twice
        _alerts.footer()
        _alerts.footer()                                                       # second call prints nothing
    finally:
        import logging
        h = _alerts._state["file_handler"]
        logging.getLogger("tk4k").removeHandler(h); h.close()
        _alerts._state["installed"] = False
        import atexit
        atexit.unregister(_alerts.footer)
    err = capsys.readouterr().err
    assert err.count("thing(s) to look at") == 1 and "x2" in err and ("TK4K1-" in err or "EC2-" in err)
    assert log.read_text().count("Spinbox") >= 1 and "original line 7" in log.read_text()
