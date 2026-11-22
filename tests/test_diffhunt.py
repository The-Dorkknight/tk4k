"""Regression tests for differences found by tools/diffhunt (real tkinter is the answer key). Each case is one
sequence of calls whose result real tkinter fixed; these run without tkinter, so the answers are written out."""
import pytest
import tk4k as ui
from tk4k import tkbase


@pytest.fixture
def win():
    from tk4k.testing import Harness  # noqa: F401  (sets the dummy video driver)
    w = ui.Window()
    yield w


def test_text_end_index_and_trailing_newline(win):
    t = tkbase.Text(win)
    t.insert("end", "hello\nworld\nthird line")
    assert t.get("1.0", "end") == "hello\nworld\nthird line\n"
    assert t.get("1.0", "end-1c") == "hello\nworld\nthird line"
    assert t.index("end") == "4.0" and t.index("end-1c") == "3.10"
    assert t.get("end-1c") == "\n"
    assert t.compare("1.0", "<", "end")
    assert t.count("1.0", "end") == (len("hello\nworld\nthird line") + 1,)


def test_text_bad_index_raises_tclerror(win):
    t = tkbase.Text(win)
    for call in (lambda: t.get(0), lambda: t.insert(0, "x"), lambda: t.delete(0), lambda: t.index(0), lambda: t.see(0),
                 lambda: t.mark_set("m", 0)):
        with pytest.raises(ui.TclError):
            call()


def test_text_search_wraps_and_tag_names_has_sel(win):
    t = tkbase.Text(win)
    t.insert("end", "hello world")
    assert t.search("o", "end") == "1.4"
    assert t.tag_names()[0] == "sel"


def test_treeview_unknown_item_is_tclerror(win):
    tv = tkbase.Treeview(win)
    for call in (lambda: tv.item("zz"), lambda: tv.get_children("zz"), lambda: tv.delete("zz"), lambda: tv.selection_set("zz"),
                 lambda: tv.parent("zz"), lambda: tv.move("zz", "", 0), lambda: tv.insert("zz", "end"), lambda: tv.focus("zz"),
                 lambda: tv.see("zz"), lambda: tv.set("zz")):
        with pytest.raises(ui.TclError):
            call()


def test_treeview_auto_ids_are_hex_and_only_count_auto_ids(win):
    tv = tkbase.Treeview(win)
    tv.insert("", "end", iid="mine")
    assert tv.insert("", "end") == "I001"
    for _ in range(9):
        last = tv.insert("", "end")
    assert last == "I00A"
    with pytest.raises(ui.TclError):
        tv.insert("", "end", iid="mine")        # already exists


def test_treeview_detach_set_children_and_column_readback(win):
    tv = tkbase.Treeview(win)
    a, b = tv.insert("", "end", iid="a"), tv.insert("", "end", iid="b")
    tv.detach("a")
    assert tv.get_children() == ("b",)
    tv.move("a", "", 0)
    assert tv.get_children() == ("a", "b")
    tv.set_children("", "b")
    assert tv.get_children() == ("b",)
    assert tv.column("#0", "width") == 200
    tv.column("#0", width=80)
    assert tv.column("#0", "width") == 80


def test_scale_snaps_to_whole_numbers_and_clamps(win):
    s = tkbase.Scale(win, from_=0, to=10)
    s.set(5.5)
    assert s.get() == 6
    s.set(-3)
    assert s.get() == 0
    s.set(500)
    assert s.get() == 10


def test_entry_cursor_follows_inserts_and_bad_index_is_tclerror(win):
    e = tkbase.Entry(win)
    e.insert(0, "hello world")
    e.insert(0, "Z")
    assert e.index("insert") == 12
    with pytest.raises(ui.TclError):
        e.index("")


def test_listbox_end_means_last_row_except_for_index_and_insert(win):
    lb = tkbase.Listbox(win)
    lb.insert("end", "a", "b", "c", "d")
    lb.selection_set("end")
    assert lb.curselection() == (3,)
    assert lb.index("end") == 4 and lb.index("active") == 3
    with pytest.raises(ui.TclError):
        lb.insert("insert", "z")
    with pytest.raises(ui.TclError):
        lb.itemconfig(99, bg="red")
    lb.delete("end")
    assert lb.size() == 3


def test_combobox_current_is_minus_one_without_a_match(win):
    cb = tkbase.Combobox(win, values=("x", "y"))
    assert cb.current() == -1
    cb.current(1)
    assert cb.get() == "y"
    with pytest.raises(ui.TclError):
        cb.current(5)


def test_cget_reads_back_what_was_set_and_defaults(win):
    b = tkbase.Button(win, text="go")
    assert b.cget("state") == "normal" and b.cget("text") == "go"
    b.config(state="disabled", bg="red")
    assert b.cget("state") == "disabled" and b.cget("bg") == "red"


def test_text_selection_markers_raise_without_a_selection(win):
    t = tkbase.Text(win)
    t.insert("end", "hello")
    for call in (lambda: t.get("sel.first", "sel.last"), lambda: t.delete("sel.first", "sel.last"), lambda: t.index("sel.first")):
        with pytest.raises(ui.TclError):
            call()
    t.tag_add("sel", "1.1", "1.4")
    assert t.get("sel.first", "sel.last") == "ell"


def test_treeview_column_rejects_unknown_columns(win):
    tv = tkbase.Treeview(win, columns=("a", "b"))
    assert tv.column("a", "width") == 200
    with pytest.raises(ui.TclError):
        tv.column("nope", "width")
