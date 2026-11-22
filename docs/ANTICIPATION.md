# What the porter predicts before a program runs

`python -m tk4k.port app.py` now reads the program twice: once to translate it, once to **predict** what will go
wrong. The prediction uses Python's own `ast` parser (a few milliseconds per file, about 8 s for 900 files on two
cores here), works out which variables hold which tkinter widgets (`root = Tk()`, `self.text = tk.Text(...)`,
`class Board(tk.Canvas)`), and checks every call against what TK 4K really has. Each finding goes into the report
(`.report.json`, `"anticipated": true`), the log and the terminal:

```
[tk4k.port]   predicted before running: 1 will not work, 5 will differ, 4 common tkinter mistakes
[tk4k.port]   ~ line 14: Text.peer_create() is a tkinter method TK 4K does not have yet: the call is skipped
```

Findings are grouped (one line per kind, with a count and the first line numbers), so a long program still gets a
short list. The knowledge comes from the same tables the run time uses (`tk4k/_tkapi.py`, generated from real
tkinter, and the TK 4K classes themselves), so the prediction cannot drift away from what the program will do.

## Levels

| level | meaning | effect on the grade |
|---|---|---|
| `todo` | will not work in TK 4K | `unsafe` |
| `approx` | runs, but differs from tkinter | `review` |
| `advice` | a common tkinter mistake that misbehaves **in tkinter too** | none |

## Codes

| code | level | what it means | what to do |
|---|---|---|---|
| `TCL` | todo | `.tk.call(...)`, `.tk.eval(...)`, `Tcl()`: talks to the Tcl interpreter, which TK 4K does not have | run with `python -m tk4k.classic`, or replace the Tcl command with Python |
| `SIGNATURE` | todo | TK 4K has the method but would reject these arguments (found `resizable(width=False)`) | report it: TK 4K should accept every call tkinter accepts |
| `API-MISSING` | approx | a tkinter method TK 4K lacks; the call is skipped and logged | check that part of the window |
| `API-VALUE` | approx | the same, and the program uses the return value (it gets a stand-in: 0, `()` or `None`) | check the code that uses the value |
| `BIND` | approx | an event sequence TK 4K never delivers (`<Triple-Button-1>`, `<B3-Motion>`...) | keys, `<<virtual>>`, buttons 1-3, double-click, Enter/Leave, Motion, B1-Motion, MouseWheel, Configure, FocusIn/Out, Map and Destroy all work |
| `EVENT-GEN` | approx | `event_generate("<Key>")`: only `<<virtual>>` events are delivered | call the handler directly |
| `PLACE` | approx | `place(x=, y=)`: positions are not used | use pack or grid where the position matters |
| `FONT` | approx | `font=` is recorded, the theme font is drawn | |
| `COLOUR` | approx | background colours of labels/frames/buttons are not drawn | Canvas and Text tag colours are |
| `STYLE` | approx | `ttk.Style` settings are ignored | `win.set_theme(...)`, or tk4k.classic |
| `SCALE` | approx | vertical Scale, ticks and labels drawn as a plain slider | |
| `SCROLLREGION` | approx | a Canvas scroll region only scrolls `create_window` widgets | |
| `SMOOTH` | approx | `smooth=` curves drawn as straight segments | |
| `INDICATOR` | approx | `indicatoron=0` drawn as a normal box/circle | |
| `TEXT-WINDOW` | approx | `Text.window_create`: the widget is not drawn inside the text | |
| `OVERRIDE` | approx | `overrideredirect()`: the window keeps its title bar | |
| `NONE-CHAIN` | advice | `x = Label(...).pack()` stores `None`, and `x` is used later | two lines: create, then pack |
| `SLEEP` | advice | `time.sleep()` in a button/bind callback freezes the window | `root.after(ms, fn)` |
| `THREAD` | advice | a thread touches widgets directly | set a Var, or `root.after(0, fn)` / `win.post(fn)` |
| `MULTI-TK` | advice | more than one `Tk()` | `Toplevel` for extra windows |
| `NO-MAINLOOP` | advice | `Tk()` but no `mainloop()`: only works inside IDLE | end with `root.mainloop()` |

The porter itself adds notes the prediction does not need to repeat: `PY2` (Python 2 module names updated),
`IMAGETK` (`PIL.ImageTk` became `tk4k.ImageTk`), renamed attributes in subclasses (below), and libraries that need
real tkinter widgets (turtle, idlelib, customtkinter, tkcalendar, tix...).

## Names a subclass must not take

TK 4K widgets keep their own state in public attributes that tkinter widgets do not have (`Window.error`,
`Window.theme`, `Frame.text`, `Canvas.bg`, `Tree.show`, `Listbox.items`...). A tkinter program's
`class Editor(tk.Frame)` with `self.text = tk.Text(self)` would quietly give the frame a title, and a
`class App(tk.Tk)` with `self.error = "..."` would stop the main loop. The porter finds these
(`_anticipate.class_renames`, computed from TK 4K's classes, not a hand list) and renames them inside that class:
`self.text` becomes `self.text_`, `def add(self)` becomes `def add_(self)`, and it says so in the report.

## How good is it?

Measured on 194 tkinter programs the project had never seen (Codemy's tkinter course), predictions frozen before
any program ran. Of the problems that turned out to be TK 4K's fault, **4 of 11 (36 %) were predicted** on first
contact; the misses were all about argument shapes (`resizable(width=False)`, integer Treeview ids, a Listbox index
given as a tuple, `Grid.columnconfigure(root, ...)`), which led to the `SIGNATURE` check and run-time fixes. Of the
first predictions, the method warnings were precise (2 made, 1 seen at run time, the other in an unclicked callback),
but two advice codes were noisy: `NO-MAINLOOP` was wrong 11 times out of 11 (a bare `mainloop()` from
`from tkinter import *` was not counted) and `NONE-CHAIN` fired 85 times for 2 real uses (both in comments). Both are
fixed: now 0 and 0 on the same files. A second unseen corpus (46 programs) was only parsed, not run: it contains
scripts that should not be executed unread. The recall of the improved predictor is therefore **not yet measured** on
fresh code. See docs/research/LOG.md (0.5.5).
