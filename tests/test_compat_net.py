"""0.5.5: the run-time safety net and the tkinter methods real programs call most."""
import os

import pytest

import tk4k as ui
from tk4k import _alerts
from tk4k.testing import Harness


@pytest.fixture
def win():
    w = ui.Window("t", size=(400, 300))
    yield w
    w._stop()


def _events(kind="unsupported"):
    return [e for e in _alerts.events() if e["kind"] == kind]


# --------------------------------------------------------------------------- the safety net
def test_a_tkinter_method_tk4k_lacks_is_a_logged_noop(win):
    _alerts.reset()
    lab = ui.Label("x", parent=win)
    assert lab.winfo_atomname(1) == 0
    assert lab.winfo_visualsavailable() == 0          # winfo_* answers a number
    assert lab.image_cget("x", "y") is None
    lab.image_cget("x", "y")
    hits = [e for e in _events() if "image_cget" in e["detail"]]
    assert len(hits) == 1 and hits[0]["count"] == 2     # logged once, counted


def test_typos_and_private_names_still_raise(win):
    lab = ui.Label("x", parent=win)
    with pytest.raises(AttributeError):
        lab.confgure(text="typo")
    with pytest.raises(AttributeError):
        lab._no_such_internal
    assert not hasattr(lab, "_no_such_internal")


def test_strict_mode_brings_the_attributeerror_back(win, monkeypatch):
    monkeypatch.setenv("TK4K_STRICT_API", "1")
    with pytest.raises(AttributeError, match="tkinter method TK 4K does not have"):
        ui.Label("x", parent=win).image_cget("a", "b")


def test_tcl_access_says_what_to_do(win):
    with pytest.raises(ui.TclError, match="tk4k.classic"):
        win.tk.call("tk", "scaling")
    with pytest.raises(ui.TclError):
        ui.Frame(win).tk.eval("info patchlevel")


def test_menu_style_font_image_have_the_net_too():
    for obj in (ui.Menu(), ui.Style(), ui.Font(), ui.PhotoImage(width=2, height=2)):
        assert callable(getattr(obj, "xposition" if isinstance(obj, ui.Menu) else "configure", None))
    assert ui.Menu().xposition(0) is None


# --------------------------------------------------------------------------- Window
def test_attributes_was_a_noop_and_now_remembers(win):
    win.attributes("-topmost", True)
    assert win.attributes("-topmost") == 1.0
    win.wm_attributes("-alpha", 0.5)
    assert win.attributes("-alpha") == 0.5


def test_update_runs_timers_like_a_game_loop(win):
    hits = []
    win.after(0, lambda: hits.append(1))
    Harness(win)
    for _ in range(20):
        win.update()
        if hits:
            break
    assert hits == [1]


def test_update_after_destroy_raises_tclerror(win):
    Harness(win)
    win.update()
    win.destroy()
    with pytest.raises(ui.TclError, match="destroyed"):
        win.update()


def test_report_callback_exception_hook_is_used(win):
    seen = []
    win.report_callback_exception = lambda exc, val, tb: seen.append(exc)
    h = Harness(win)
    win.strict = False
    win.after(0, lambda: 1 / 0)
    h.step(3)
    assert seen == [ZeroDivisionError]


def test_wm_calls_with_no_meaning_are_remembered(win):
    win.transient(None)
    win.iconname("short")
    assert win.iconname() == "short"
    win.overrideredirect(True)
    assert win.overrideredirect() is True
    win.maxsize(800, 600)


# --------------------------------------------------------------------------- Widget basics
def test_winfo_and_conversions(win):
    f = ui.Frame(win)
    lab = ui.Label("x", parent=f)
    assert lab.winfo_rgb("red") == (65535, 0, 0)
    assert lab.winfo_pathname().startswith(".")
    assert lab.winfo_parent() == f.winfo_pathname()
    assert lab.winfo_fpixels("1i") == 72.0 and lab.winfo_pixels("2.54c") == 72
    assert lab.getboolean("yes") is True and lab.getint("0x10") == 16
    with pytest.raises(ui.TclError):
        lab.getboolean("perhaps")
    lab.setvar("myvar", 3)
    assert lab.getvar("myvar") == 3
    lab.bell()


def test_frame_quit_ends_the_window(win):
    f = ui.Frame(win)
    f.quit()
    assert win._quitting


def test_virtual_events_from_event_add(win):
    got = []
    t = ui.TextArea(parent=win)
    t.bind("<<Shout>>", lambda e: got.append(e.widget))
    t.event_add("<<Shout>>", "<Control-y>")
    assert t.event_info("<<Shout>>") == ("<Control-y>",)
    from tk4k._widgets import _fire_virtual
    _fire_virtual(win, "<<Shout>>")
    Harness(win).step(2)
    assert got == [t]


# --------------------------------------------------------------------------- generic bindings
def test_enter_leave_right_click_and_label_click(win):
    seen = []
    with win:
        lab = ui.Label("hover me")
        btn = ui.Button("x")
    lab.bind("<Enter>", lambda e: seen.append("enter"))
    lab.bind("<Leave>", lambda e: seen.append("leave"))
    lab.bind("<Button-1>", lambda e: seen.append("click"))
    btn.bind("<Button-3>", lambda e: seen.append(("right", e.num)))
    h = Harness(win)
    h.hover(lab)
    h.step(2)
    h.click(lab)
    h.hover(None)
    h.step(2)
    h.right_click(btn)
    assert "enter" in seen and "leave" in seen and "click" in seen and ("right", 3) in seen


def test_configure_event_has_the_size(win):
    sizes = []
    with win:
        c = ui.Canvas(200, 100)
    c.bind("<Configure>", lambda e: sizes.append((e.width, e.height)))
    Harness(win).step(3)
    assert sizes and sizes[0][0] > 0


def test_key_binding_on_a_widget_goes_to_the_window(win):
    with win:
        c = ui.Canvas(100, 100)
    c.bind("<Left>", lambda e: None)
    assert "Left" in win._binds


# --------------------------------------------------------------------------- Menu
def test_menu_entryconfig_index_delete_insert_invoke():
    m = ui.Menu()
    hits = []
    m.add_command(label="Open", command=lambda: hits.append("open"))
    m.add_separator()
    m.add_command(label="Quit", command=lambda: hits.append("quit"))
    assert m.index("end") == 2 and m.index("Quit") == 2 and m.type(1) == "separator"
    m.entryconfig("Open", state="disabled")
    assert m.entrycget(0, "state") == "disabled"
    m.invoke(0)
    m.invoke("Quit")
    m.insert_command(0, label="New", command=lambda: hits.append("new"))
    m.invoke(0)
    m.delete(1)
    assert [e[1] for e in m.entries] == ["New", "", "Quit"]
    assert hits == ["quit", "new"]


def test_menu_checkbutton_and_radiobutton_invoke():
    m, v, r = ui.Menu(), ui.Var(False), ui.Var("a")
    m.add_checkbutton(label="Wrap", variable=v)
    m.add_radiobutton(label="B", variable=r, value="b")
    m.invoke(0)
    m.invoke(1)
    assert v.get() is True and r.get() == "b"


def test_right_click_popup_menu_is_drawn(win):
    m = ui.Menu()
    m.add_command(label="Copy")
    with win:
        lab = ui.Label("x")
    h = Harness(win)
    m.tk_popup(10, 10)
    h.step(3)
    assert m in win.__dict__.get("_popmenus", [])
    assert m._render_popup is not None


# --------------------------------------------------------------------------- Text, Canvas, Listbox and friends
def test_text_compare_count_replace_ranges_dump_edit(win):
    t = ui.TextArea(parent=win)
    t.insert("1.0", "hello world\nsecond line")
    assert t.compare("1.0", "<", "2.0") and not t.compare("2.0", "==", "1.0")
    assert t.count("1.0", "end") == (len("hello world\nsecond line") + 1,)   # tkinter counts its implicit final newline
    assert t.count("1.0", "end", "lines") == (2,)    # tkinter: end is line 3
    assert t.count("1.0", "1.end", "lines") is None   # and a zero count is None
    t.replace("1.0", "1.5", "HELLO")
    assert t.get("1.0", "1.5") == "HELLO"
    t.tag_add("x", "1.6", "1.11")
    assert t.tag_nextrange("x", "1.0") == ("1.6", "1.11")
    assert t.tag_prevrange("x", "end") == ("1.6", "1.11")
    assert t.dump("1.0", "end")[0] == ("text", "HELLO world\n", "1.0")
    t.edit("modified", False)
    assert t.edit_modified() is False


def test_canvas_find_moveto_scale_and_text_items(win):
    c = ui.Canvas(200, 200, parent=win)
    a = c.create_rectangle(10, 10, 20, 20)
    b = c.create_rectangle(100, 100, 150, 150)
    assert c.find_enclosed(0, 0, 50, 50) == (a,)
    assert c.find_above(a) == (b,) and c.find_below(b) == (a,)
    assert c.find("withtag", b) == (b,)
    c.moveto(a, 30, 40)
    assert c.coords(a)[:2] == [30.0, 40.0] or c.bbox(a)[:2] == (30, 40)
    c.scale(b, 100, 100, 2, 2)
    assert c.coords(b) == [100.0, 100.0, 200.0, 200.0]
    t = c.create_text(5, 5, text="abc")
    c.insert(t, "end", "d")
    c.dchars(t, 0)
    assert c.itemcget(t, "text") == "bcd"
    assert c.canvasx(12) == 12.0


def test_listbox_selection_is_tkinter_style(win):
    lb = ui.Listbox(["a", "b", "c", "d"], parent=win)
    lb.selection_set(1)
    lb.selection_set(3)
    assert lb.curselection() == (1, 3)          # selection_set adds, as in tkinter
    lb.selection_clear(0, "end")
    lb.select_set(0, 2)
    assert lb.curselection() == (0, 1, 2) and lb.selection_includes(1)
    lb.select_clear(1)
    assert lb.curselection() == (0, 2)


def test_entry_select_from_to(win):
    e = ui.Entry(parent=win)
    e.insert(0, "abcdef")
    e.select_from(1)
    e.select_to(4)
    assert e.select_present()


def test_radio_select_tabs_insert_var_initialize(win):
    v = ui.Var("")
    r = ui.Radio("A", "a", var=v, parent=win)
    r.select()
    assert v.get() == "a"
    r.deselect()
    assert v.get() == ""
    tabs = ui.Tabs(win)
    one, two = ui.Frame(tabs), ui.Frame(tabs)
    tabs.add(one, text="one")
    tabs.insert(0, two, text="two")
    assert tabs._pages() == [two, one]
    v.initialize(5)
    assert v.get() == 5


def test_tree_set_children_reorders(win):
    t = ui.Tree(("a",), parent=win)
    ids = [t.insert("", "end", text=str(i)) for i in range(3)]
    t.set_children("", *reversed(ids))
    assert list(t.get_children("")) == list(reversed(ids))


def test_imagetk_shim_takes_a_pillow_image():
    Image = pytest.importorskip("PIL.Image")
    from tk4k import ImageTk
    im = Image.new("RGB", (4, 3), (255, 0, 0))
    p = ImageTk.PhotoImage(im)
    assert (p.width(), p.height()) == (4, 3)
    assert bytes(p.px[:4]) == b"\xff\x00\x00\xff"
    p2 = ImageTk.PhotoImage(image=im.resize((8, 6)))
    assert p2.width() == 8
    assert ImageTk.getimage(p).size == (4, 3)


# --------------------------------------------------------------------------- found on unseen code (0.5.5 held-out run)
def test_treeview_ids_are_strings_like_tkinter(win):
    t = ui.Tree(("a",), parent=win)
    got = t.insert("", "end", iid=0, values=("x",))
    assert got == "0"
    t.insert("", "end", iid=1, values=("y",))
    assert t.exists(0) and t.item(1)["values"] == ("y",)
    t.selection_set(0)
    assert t.selection() == ("0",)
    t.delete(0)
    assert t.get_children() == ("1",)
    Harness(win).step(2)            # drawing used to fail on int ids (push_id)


def test_listbox_accepts_curselection_tuples(win):
    lb = ui.Listbox(["a", "b", "c"], parent=win)
    lb.selection_set(1)
    lb.itemconfig(lb.curselection(), fg="grey")
    lb.delete(lb.curselection())
    assert lb.get(0, "end") == ("a", "c")
    with pytest.raises(ui.TclError, match="bad listbox index"):
        lb.delete(())                # nothing selected: tkinter's own error


def test_spinbox_values_list(win):
    s = ui.Spinbox(values=("John", "Paul", "George"), parent=win)
    assert s.get() == "John"
    s.invoke("buttonup")
    s.invoke("buttonup")
    s.invoke("buttonup")
    assert s.get() == "George"        # stops at the end unless wrap=True
    s.config(values=("x", "y"))
    assert s.get() == "x"
    Harness(win).step(2)


def test_resizable_keywords_and_query(win):
    win.resizable(width=False, height=False)
    assert win.resizable() == (0, 0)
    win.wm_resizable(True, True)
    assert win.resizable() == (1, 1)


def test_pack_grid_place_take_a_dict_too(win):
    with win:
        a = ui.Label("a")
    a.pack({"side": "left"})
    assert a.pack_info()["side"] == "left"
    a.pack_configure(side="right")
    assert a.pack_info()["side"] == "right"


def test_toplevel_withdraw_deiconify_and_state(win):
    top = ui.Toplevel(win)
    top.withdraw()
    assert top.state() == "withdrawn" and not top._open
    top.deiconify()
    assert top.state() == "normal" and top._open
    top.destroy()


def test_focus_drag_and_destroy_bindings(win):
    seen = []
    with win:
        e = ui.Entry()
        lab = ui.Label("drag me")
    e.bind("<FocusIn>", lambda ev: seen.append("in"))
    e.bind("<FocusOut>", lambda ev: seen.append("out"))
    lab.bind("<B1-Motion>", lambda ev: seen.append("drag"))
    lab.bind("<Destroy>", lambda ev: seen.append("gone"))
    h = Harness(win)
    h.click(e)
    h.step(2)
    h.click(lab)
    h.drag(lab, 0.2, 0.8)
    lab.destroy()
    h.step(2)
    assert "in" in seen and "out" in seen and "drag" in seen and "gone" in seen
