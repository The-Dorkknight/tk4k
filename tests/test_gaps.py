"""0.5.0: the gaps left open in 0.4.x, each checked by what it draws or what it fires."""
import base64
import io
import struct
import zlib

import pytest

pytest.importorskip("tk4k._core")
import tk4k as ui  # noqa: E402
from tk4k._image import load_rgba  # noqa: E402
from tk4k.testing import Harness  # noqa: E402

PIL = pytest.importorskip("PIL.Image")


def png_bytes(w, h, rgb, mode="RGB"):
    im = PIL.new(mode, (w, h), rgb)
    b = io.BytesIO()
    im.save(b, "PNG")
    return b.getvalue()


def has_colour(img, rgb, tol=40, box=None):
    im = img.convert("RGB")
    if box:
        im = im.crop(box)
    for c in im.getdata():
        if all(abs(c[i] - rgb[i]) <= tol for i in range(3)):
            return True
    return False


# ----------------------------------------------------------------- images
@pytest.mark.parametrize("mode,fmt", [("RGB", "PNG"), ("RGBA", "PNG"), ("L", "PNG"), ("P", "PNG"),
                                      ("P", "GIF"), ("RGB", "PPM")])
def test_decoders_match_pillow(mode, fmt):
    im = PIL.new("RGB", (23, 7))
    for x in range(23):
        for y in range(7):
            im.putpixel((x, y), (x * 11 % 256, y * 37 % 256, (x * y) % 256))
    im = im.convert(mode) if mode != "P" else im.quantize(16)
    b = io.BytesIO()
    im.save(b, fmt)
    w, h, px = load_rgba(b.getvalue())
    ref = PIL.open(io.BytesIO(b.getvalue())).convert("RGBA").tobytes()
    assert (w, h) == (23, 7) and px == ref


def test_photoimage_on_label_button_canvas(tmp_path):
    p = tmp_path / "red.png"
    p.write_bytes(png_bytes(40, 30, (220, 20, 20)))
    green = ui.PhotoImage(data=base64.b64encode(png_bytes(30, 30, (20, 200, 20))))
    clicks = []
    with ui.Window("img", size=(420, 300)) as win:
        red = ui.PhotoImage(file=str(p))
        ui.Label(image=red)
        b = ui.Button(image=green, on_click=lambda: clicks.append(1))
        cv = ui.Canvas(200, 80, bg="#ffffff")
        cv.create_image(100, 40, image=ui.PhotoImage(data=base64.b64encode(png_bytes(20, 20, (20, 20, 220)))))
    h = Harness(win)
    h.step(4)
    img = h.screenshot()
    assert has_colour(img, (220, 20, 20)) and has_colour(img, (20, 200, 20)) and has_colour(img, (20, 20, 220))
    assert red.width() == 40 and red.height() == 30 and red.zoom(2).width() == 80
    h.click(b)
    assert clicks == [1]
    h.close()


# ----------------------------------------------------------------- canvas tag_bind
def test_canvas_tag_bind_fires_and_drags():
    got = []
    with ui.Window("tb", size=(400, 260)) as win:
        cv = ui.Canvas(300, 150)
        a = cv.create_rectangle(10, 10, 60, 60, fill="red", tags="box")
        cv.create_oval(200, 10, 250, 60, fill="blue", tags="ball")
        cv.tag_bind("box", "<Button-1>", lambda e: got.append(("box", e.x, e.y)))
        cv.tag_bind("ball", "<Button-1>", lambda e: got.append(("ball",)))
        cv.tag_bind("box", "<B1-Motion>", lambda e: got.append("drag"))
    h = Harness(win)
    h.step(4)
    x0, y0, _w, _h = cv.rect
    h.click_at(x0 + 30, y0 + 30)
    assert got and got[0][0] == "box"
    h.click_at(x0 + 120, y0 + 100)  # empty space: nothing
    assert len(got) == 1
    h.click_at(x0 + 225, y0 + 35)
    assert got[-1] == ("ball",)
    # drag starting on the box
    h._pos(x0 + 30, y0 + 30)
    h._core.test_mouse_button(0, True)
    h.step(2)
    h._pos(x0 + 90, y0 + 40)
    h.step(2)
    h._core.test_mouse_button(0, False)
    h.step(2)
    assert "drag" in got
    assert cv.find_closest(35, 35) == (a,) and cv.bbox("box")[0] <= 10
    h.close()


# ----------------------------------------------------------------- Text tags
def test_text_tags_colour_when_disabled():
    with ui.Window("tt", size=(420, 220)) as win:
        t = ui.TextArea(height=150)
    t.tag_configure("err", foreground="#e01010")
    t.tag_configure("ok", background="#10c010")
    t.insert("end", "plain line\n")
    t.insert("end", "error line\n", "err")
    t.insert("end", "fine line\n", "ok")
    t.insert("1.0", "Header\n")  # inserting before shifts the tags
    assert t.get(*t.tag_ranges("err")) == "error line\n"
    t.config(state="disabled")
    h = Harness(win)
    h.step(4)
    img = h.screenshot()
    assert has_colour(img, (224, 16, 16), 60) and has_colour(img, (16, 192, 16), 30)
    t.tag_remove("err", "1.0", "end")
    assert t.tag_ranges("err") == ()
    t.delete("1.0", "2.0")
    assert t.get(*t.tag_ranges("ok")) == "fine line\n"
    h.close()


# ----------------------------------------------------------------- editable Combobox
def test_editable_combobox_types_and_picks():
    v = ui.Var("")
    picked = []
    with ui.Window("cb", size=(400, 200)) as win:
        d = ui.Dropdown(["apple", "pear"], editable=True, var=v, on_change=lambda i, t: picked.append(t))
    h = Harness(win)
    h.step(4)
    x, y, w, hh = d.rect
    h.click_at(x + 20, y + hh / 2)
    h.type("kiwi")
    assert d.get() == "kiwi" and v.get() == "kiwi" and picked == []
    v.set("pear")
    h.step(2)
    assert d.get() == "pear" and d.current() == 1
    h.close()


# ----------------------------------------------------------------- Treeview
def test_tree_tags_move_identify_multiselect():
    with ui.Window("tv", size=(420, 320)) as win:
        tv = ui.Tree(columns=("n",), selectmode="extended", height=240)
    tv.tag_configure("hot", background="#d02020", foreground="#ffffff")
    rows = [tv.insert("", "end", text=f"row {i}", values=(i,), tags=("hot",) if i == 2 else ()) for i in range(5)]
    folder = tv.insert("", "end", text="folder", open=True)
    tv.insert(folder, "end", text="inside")
    h = Harness(win)
    h.step(4)
    img = h.screenshot()
    assert has_colour(img, (208, 32, 32), 30)
    # identify_row from widget-relative y, as an event would give it
    _x, wy, _w, _h = tv.rect
    sc = h._core.ui_scale()
    top, bot, iid = tv._rowy[3]
    assert tv.identify_row((top + bot) / 2 - wy / sc) == iid == rows[3]
    tv.move(rows[0], folder, 0)
    assert tv.parent(rows[0]) == folder and tv.index(rows[0]) == 0 and tv.get_children(folder)[0] == rows[0]
    with pytest.raises(ValueError):
        tv.move(folder, rows[0], 0)
    tv.selection_set(rows[1])
    tv.selection_add(rows[3])
    assert tv.selection() == (rows[1], rows[3])
    tv.selection_toggle(rows[1])
    assert tv.selection() == (rows[3],)
    assert tv.tag_has("hot") == (rows[2],) and tv.item(rows[2])["tags"] == ["hot"]
    h.close()


def test_tree_mouse_binding_gives_identify_row():
    seen = []
    with ui.Window("tvb", size=(420, 320)) as win:
        tv = ui.Tree(columns=("n",), height=240)
    ids = [tv.insert("", "end", text=f"row {i}", values=(i,)) for i in range(4)]
    tv.bind("<ButtonRelease-1>", lambda e: seen.append(tv.identify_row(e.y)))
    h = Harness(win)
    h.step(4)
    top, bot, iid = tv._rowy[2]
    sc = h._core.ui_scale()
    x, _y, w, _h = tv.rect
    h.click_at(x + w / 3, (top + bot) / 2 * sc)
    assert seen and seen[-1] == ids[2]
    h.close()
