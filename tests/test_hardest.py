"""The ten hardest tkinter components, hand-ported to TK 4K (examples/hardest/), driven headless."""
import importlib.util
import os

import pytest

pytest.importorskip("tk4k._core")
from tk4k.testing import Harness  # noqa: E402

HERE = os.path.join(os.path.dirname(__file__), "..", "examples", "hardest")
NAMES = sorted(f[:-3] for f in os.listdir(HERE) if f.startswith("h") and f.endswith(".py"))


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def find(w, cls):
    out = []
    for c in getattr(w, "_children", []):
        if isinstance(c, cls):
            out.append(c)
        out += find(c, cls)
    return out


@pytest.mark.parametrize("name", NAMES)
def test_every_hand_port_opens_and_draws(name):
    m = load(name)
    h = Harness(m.win)
    h.step(4)
    h.screenshot("/tmp/shots/%s.png" % name)
    h.close()


def test_text_edit_api():
    m = load("h01_text")
    h = Harness(m.win); h.step(2)
    m.t.insert("end", " world")
    assert m.t.get("1.0", "end-1c") == "hello world"
    m.t.delete("1.0", "end")
    assert m.t.text == ""
    h.close()


def test_canvas_items_and_click_clears():
    m = load("h02_canvas")
    h = Harness(m.win); h.step(3)
    assert len(m.c.find_all()) == 4 and m.c.coords(m.rect)[:2] == [15.0, 15.0]
    x, y, w, hh = m.c.rect
    h.click_at(x + 20, y + 20); h.step(3)
    assert m.c.find_all() == ()
    h.close()


def test_menu_command_runs():
    m = load("h03_menu")
    h = Harness(m.win); h.step(3)
    m.file.entries[0][2]()
    h.step(2)
    assert m.note.text == "New chosen"
    h.close()


def test_listbox_select_by_click():
    m = load("h04_listbox")
    h = Harness(m.win); h.step(3)
    x, y, w, hh = m.lb.rect
    h.click_at(x + 20, y + 14 + 24); h.step(3)   # second row
    assert m.lb.curselection() == (1,) and m.shown.text == "beta"
    h.close()


def test_combobox_api():
    m = load("h05_combobox")
    h = Harness(m.win); h.step(2)
    assert m.cb.get() == "x" and m.cb.current() == 0
    m.cb.set("z")
    assert m.cb.current() == 2
    h.close()


def test_notebook_has_two_pages_and_switches():
    m = load("h06_notebook")
    h = Harness(m.win); h.step(3)
    assert [m.nb._title(c) for c in m.nb._children] == ["One", "Two"]
    m.nb.select(1); h.step(3)
    assert m.nb.index == 1
    h.close()


def test_radio_click_changes_var():
    m = load("h07_radiobutton")
    h = Harness(m.win); h.step(3)
    r = find(m.win, type(m.win._children[0]))[1]   # second radio
    x, y, w, hh = r.rect
    h.click_at(x + 8, y + hh / 2); h.step(3)
    assert m.v.get() == "b" and m.out.text == "b"
    h.close()


def test_spinbox_limits():
    m = load("h08_spinbox")
    h = Harness(m.win); h.step(2)
    assert m.s.get() == "1"
    m.s.value = 5
    assert int(m.s.get()) + 1 == 6
    h.close()


def test_dialog_chain_runs_through():
    m = load("h09_dialogs")
    h = Harness(m.win); h.step(3)
    m.pick(); h.step(4)
    assert m.win._dialogs and m.win._dialogs[-1]._open
    m.got_file("/tmp/x.txt"); h.step(3)
    m.got_yes("/tmp/x.txt"); h.step(3)
    m.got_name("report"); h.step(4)
    assert any(d.title_text == "report" for d in m.win._dialogs)
    h.close()


def test_file_dialog_lists_a_real_folder(tmp_path):
    from tk4k import ask_open_file
    import tk4k as ui
    (tmp_path / "a.log").write_text("x")
    (tmp_path / "sub").mkdir()
    got = {}
    with ui.Window("t", size=(300, 200)) as win:
        pass
    h = Harness(win); h.step(2)
    d = ask_open_file(win, lambda p: got.setdefault("p", p), start=str(tmp_path))
    h.step(4)
    lb = find(d, ui.Listbox)[0]
    assert lb.items[0] == ".." and "sub/" in lb.items and "a.log" in lb.items
    lb.sel = [lb.items.index("a.log")]
    find(d, ui.Button)[0].on_click()
    h.step(3)
    assert got["p"] == str(tmp_path / "a.log")
    h.close()


def test_tree_api_and_click():
    m = load("h10_treeview")
    h = Harness(m.win); h.step(3)
    assert len(m.tree.get_children("")) == 2
    docs = m.tree.get_children("")[0]
    assert m.tree.item(m.tree.get_children(docs)[0], "text") == "report.txt"
    m.tree.selection_set(docs)
    m.tree.delete(m.tree.get_children("")[1])
    assert len(m.tree.get_children("")) == 1
    h.close()
