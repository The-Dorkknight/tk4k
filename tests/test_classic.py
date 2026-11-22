"""tk4k.classic (TK 4K look for unmodified tkinter apps on real Tk).

Needs a tkinter with Tk and a display (e.g. xvfb-run); skipped otherwise.
"""
import os
import zlib

import pytest

tkinter = pytest.importorskip("tkinter")
if not os.environ.get("DISPLAY") and os.name != "nt" and not os.environ.get("WAYLAND_DISPLAY"):
    pytest.skip("needs a display (try xvfb-run)", allow_module_level=True)

from tkinter import ttk  # noqa: E402

import tk4k.classic as classic  # noqa: E402
from tk4k._theme import Theme  # noqa: E402
from tk4k.classic._png import png_bytes, rounded_rect  # noqa: E402


@pytest.fixture
def root(monkeypatch):
    monkeypatch.setenv("TK4K_THEME", "dark")
    classic.install()
    r = tkinter.Tk()
    yield r
    r.destroy()
    classic.uninstall()


def test_ttk_theme_is_installed_and_used(root):
    assert ttk.Style(root).theme_use() == "tk4k"


def test_classic_widgets_get_theme_defaults_but_explicit_options_win(root):
    t = Theme.make(dark=True)
    plain = tkinter.Label(root, text="x")
    red = tkinter.Label(root, text="x", bg="#ff0000")
    assert plain.cget("background").lower() == f"#{t.bg:06x}"
    assert red.cget("background").lower() == "#ff0000"


def test_canvas_background_is_left_alone(root):
    c = tkinter.Canvas(root)
    assert c.cget("background").lower() != f"#{Theme.make(dark=True).bg:06x}"


def test_light_theme(monkeypatch):
    monkeypatch.setenv("TK4K_THEME", "light")
    classic.install()
    r = tkinter.Tk()
    try:
        assert tkinter.Frame(r).cget("background").lower() == f"#{Theme.make(dark=False).bg:06x}"
    finally:
        r.destroy()
        classic.uninstall()


def test_switch_off(monkeypatch):
    monkeypatch.setenv("TK4K_CLASSIC", "0")
    classic.install()
    r = tkinter.Tk()
    try:
        assert ttk.Style(r).theme_use() != "tk4k"
    finally:
        r.destroy()
        classic.uninstall()


def test_tcl_only_interpreter_is_skipped():
    classic.install()
    try:
        t = tkinter.Tcl()  # no Tk loaded: must not raise
        assert t.eval("expr {1+1}") == "2"
    finally:
        classic.uninstall()


def test_named_fonts_point_at_an_installed_family(root):
    import tkinter.font as tkfont
    fam = tkfont.nametofont("TkDefaultFont", root=root).actual("family")
    assert fam.lower() in {f.lower() for f in tkfont.families(root)}


def test_png_writer_produces_a_valid_png():
    import base64
    data = base64.b64decode(rounded_rect(20, 12, 4, 0x336699, 0xffffff))
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    assert png_bytes(1, 1, bytearray(b"\x00\x00\x00\xff"))[12:16] == b"IHDR"
    idat = data[data.index(b"IDAT") + 4:]
    assert len(zlib.decompressobj().decompress(idat[:-4])) >= 12 * (20 * 4 + 1)
