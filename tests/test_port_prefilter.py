"""The fast skip must never skip a file the full porter would translate."""
import glob
import os

import pytest

pytest.importorskip("libcst")
from tk4k.port import port_source  # noqa: E402
from tk4k.port._prefilter import nothing_to_translate  # noqa: E402

HERE = os.path.dirname(__file__)


@pytest.mark.parametrize("src", [
    "x = 1\n# tkinter is mentioned only here\n",
    "import tkinter as tk\nEND = tk.END\n",
    "import tkinter as tk\ndef f(e: tk.Event) -> None:\n    pass\n",
])
def test_skips_files_with_nothing_to_translate(src):
    assert nothing_to_translate(src)
    code, res = port_source(src, "x")
    assert code is None and res.grade == "skipped"


@pytest.mark.parametrize("src", [
    "import tkinter as tk\nroot = tk.Tk()\n",
    "from tkinter import *\nroot = Tk()\n",
    "from tkinter import Frame\nclass P(Frame):\n    pass\n",
    "import tkinter as tk\nmake = tk.Button\n",
    "tk = __import__('tkinter')\nroot = tk.Tk()\n",
    "import tkinter.ttk as ttk\ndef ui(p):\n    ttk.Label(p).pack()\n",
    "def broken(:\n    import tkinter\n",
])
def test_never_skips_anything_that_uses_tkinter(src):
    assert not nothing_to_translate(src)


def test_no_test_app_is_fast_skipped():
    files = glob.glob(os.path.join(HERE, "port_apps*", "**", "*.py"), recursive=True)
    assert files and not [f for f in files if nothing_to_translate(open(f).read())]
