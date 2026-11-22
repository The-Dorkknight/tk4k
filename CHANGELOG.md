# Changelog

All notable changes to TK 4K. Versions follow semantic versioning.

## 0.5.6 - 2026-11-22
**The differential hunt** (`tools/diffhunt`, docs/DIFFHUNT.md): the same call sequences run on real tkinter and on TK 4K,
every difference ranked by how often programs make that call. 2,649 sequences, about 4 seconds. Differences from real
tkinter outside the by-design list: 71 -> 27 (not held-out: fixed against the same sequences).
- Text: `get(..., "end")` has tkinter's trailing newline; `index/count/compare("end")`; bad indexes raise `TclError`;
  `sel.first/sel.last` without a selection raise; `search` wraps round; `edit_undo` on empty history is quiet; `see()` checks
  its index; `tag_names()` lists `sel`; a single zero `count` is `None`.
- Treeview: unknown ids raise `TclError("Item x not found")` everywhere; duplicate ids raise; auto ids are hex and count only
  auto ids; real `detach`; `set_children` replaces; `column()`/`heading()` read back; `set(iid, "#0")` raises.
- Scale snaps to whole numbers and clamps (porter passes `resolution=1` for tk.Scale, not ttk.Scale). Entry: insert cursor
  follows tkinter, bad index raises `TclError`. Listbox: `end` is the last row except for `index`/`insert`; active row follows
  inserts; bad index and out-of-range `itemconfig` raise. Combobox: `current()` is -1 without a match and checks its range;
  blank until chosen. `cget()` reads back what `config()` set, and tkinter's defaults for `state`, `bg`, `fg`, `relief`...
- Tests that had encoded the old behaviour were corrected; 12 new regression tests (`tests/test_diffhunt.py`).

## 0.5.5 - 2026-11-22
Robustness round: think about the errors tkinter programs commonly hit, make TK 4K survive them, and teach the porter
to **predict** them. Tested on 194 tkinter programs never seen before (Codemy's course), predictions frozen first.
0.5.4 -> 0.5.5: failed to start 56 -> 42, programs with errors 75 -> 55, graded unsafe 100 -> 25. Everything left
either needs a module not installed here, fails the same way in real tkinter (empty entries, cancelled dialogs,
`selection()[0]` with nothing selected, Pillow 10 dropping `ANTIALIAS`), or is a hard wall the porter grades.
- **Porter: anticipation pass** (`tk4k/port/_anticipate.py`, docs/ANTICIPATION.md): per-line predictions with codes,
  levels (todo / approx / advice) and hints, grouped with counts: methods TK 4K lacks (by inferred widget type),
  argument shapes TK 4K would reject (`SIGNATURE`, checked against TK 4K's real signatures), bindings that never fire,
  `.tk.call`, place(), fonts, colours, ttk.Style, and common tkinter mistakes (`x = Label().pack()` then used,
  `time.sleep` in a callback, widgets touched from a thread, several Tk(), no mainloop). About 3 ms per file.
- **Porter: subclass name clashes renamed** (`self.text` in a Frame subclass, `self.error`/`self.theme` in a Tk
  subclass, `def add` ...), computed from TK 4K's own classes. **Subclasses of Canvas, Text, Listbox, Button, Label,
  Entry, Scale, Spinbox, Treeview, Combobox** inherit from `ui.tkbase.*`, which has tkinter's
  `(master, cnf, **options)` constructor. Python 2 names (Tkinter, tkMessageBox...) and `PIL.ImageTk` (new
  `tk4k.ImageTk`: PhotoImage from a Pillow image) are normalised line for line. `Grid.columnconfigure(root, ...)`
  becomes `root.columnconfigure(...)`; the program's own `ROUND`/`ACTIVE` beat star-imported constants (a `global ROUND`
  used to become `global 'round'`); static mode keeps the program's order when moved lines feed the layout, and no
  longer turns real TK 4K methods (`winfo_screenwidth`, `iconbitmap`) into `ui.unsupported`; tkinter.tix is a hard wall.
- **Run time: safety net.** A tkinter method TK 4K lacks (439 names, `tk4k/_tkapi.py`, generated from real tkinter) is
  a logged no-op returning a sensible default instead of an AttributeError; typos still raise;
  `TK4K_STRICT_API=1` restores the error. `widget.tk` raises a TclError that points to tk4k.classic.
- **Run time: the most-used missing methods, for real** (ranked by use in ~1,700 files): bell, getboolean/getint/
  getdouble, setvar/getvar, winfo_id/pathname/parent/manager/geometry/rgb/fpixels/pixels/pointerxy/screenwidth...,
  event_add/event_delete/event_info, wait_window, Frame.quit, pack_configure/grid_configure, pack({...});
  Text compare/count/replace/tag_nextrange/tag_prevrange/tag_cget/tag_raise/dump/mark_next/edit; Canvas canvasx/y,
  find/find_enclosed/above/below, addtag_*, moveto, scale, text-item insert/dchars/index; Listbox tkinter selection
  (selection_set adds, ranges, select_* names, curselection tuples as indices); Entry select_from/to; Menu
  entryconfig (state=disabled), delete, insert_*, index by label, synchronous invoke, **right-click tk_popup**;
  Spinbox `values=`; Treeview string ids (`iid=0`), bbox, identify_column/region, set_children; Notebook insert;
  Radio select/deselect; Scrollbar.get; Toplevel withdraw/deiconify/state/update; Window `update()` really pumps
  (game loops) and raises TclError after destroy, wm_* calls remembered, report_callback_exception honoured,
  resizable(width=, height=).
- **Run time: bindings on any widget**: `<Enter>`, `<Leave>`, `<Button-1/2/3>`, releases, `<Double-1>`,
  `<B1-Motion>`, Control/Shift clicks, `<MouseWheel>`, `<Configure>`, `<FocusIn>/<FocusOut>`, `<Map>`, `<Destroy>`;
  keys bound on a widget fire window-wide. Native core: `begin_popup`, `mouse_extra`, `item_focused`.
- **Bug found while reading:** `Window.attributes` was silently a no-op (an alias line further down replaced
  `attributes = wm_attributes`), so `-topmost`/`-alpha` never worked.
- Library lint as a test: no `self.X = ...` in TK 4K where X is also a method of that class (the bug class of
  0.5.2-0.5.4).
- Still approximate: place() layout, fonts, label/frame colours, ttk.Style, vertical Scales, Text embedded windows,
  overrideredirect. Not measured: the improved predictor on fresh code (the second unseen corpus was parsed, not run),
  real GPU, Windows, Mac, a real 7th-gen i3.

## 0.5.4 - 2026-11-22
Third round: **40 deliberately awkward components** (text search/marks/undo/embedding, canvas scan/arc/polygon, grid
spans, place, Scale resolution, Spinbox values, menu checks/radios/popup, nested PanedWindow, Message, ttk.Style,
Treeview sorting, Notebook states, variable trace modes, `after` loops, thread+queue, event info, bind levels,
`__getattr__` composites, lambda loops, nested classes, clipboard, `wm` methods, Toplevel stacks, fonts,
`simpledialog.Dialog`, Entry modes, Label image/compound, introspection, geometry info, option database, a scrolling
frame, `wait_variable`). First run: 40 ported in about 1 s (10 graded unsafe, 30 review), 3 failed to start, 20 of 40
apps raised errors (30 in all: 27 AttributeError, 1 ValueError, 2 NameError), 89 clicks. Now: 0 unsafe, 0 start failures,
125 clicks, one expected error left (`nametowidget` on a static Frame that lost its `name=`).
- Run time: Text `search` (regexp, nocase, backwards, count), marks, index expressions (`+3c`, `+2 lines`,
  `linestart/lineend`), synchronous undo/redo, `window_create`/`image_create` (recorded, not drawn); Entry
  `index/icursor/select_range/selection_*` and a real `delete(first, last)`; `Checkbutton onvalue/offvalue`;
  `Scale resolution`; `Progressbar mode/start/stop`; `Canvas.create_arc`; Listbox `active/anchor/activate/nearest`;
  Spinbox `invoke`; `pack_info/grid_info/place_info`, `slaves`, `grid_size`, `keys`, `winfo_class/name`,
  `nametowidget`, `state/instate`, `flash`, `bindtags`, clipboard, `option_get`, `wait_variable`, `wait_visibility`,
  `Var.trace_info`; widgets take `name=`; `font.families/nametofont`; new `SimpleDialog` (tkinter.simpledialog.Dialog).
- Packing: children are drawn in pack order (not creation order); `pack_forget`/`grid_remove` then `pack()`/`grid()`
  restore the old place; a window-holding canvas with an explicit height keeps it (the scrolling-frame idiom).
- Porter: `tk.Frame.__init__(self, master, **kw)` base calls, `isinstance(w, tk.Toplevel)`, `font` functions,
  `Button(command=)` / `Entry(show=)` through `config()`, `Message`, `Sizegrip`, `ScrolledText`, vertical `PanedWindow`.
- **Library bug found by test hygiene:** `Window.quit()` on a window that never started set the native, global quit flag,
  which ended a *later* window's nested wait. It is now only requested for a started window.
- **Name clashes, round 4:** `Dialog._win` shadowed the `Widget._win()` method, so `wait_variable` on a Toplevel failed.
  Renamed to `_owner`.
- Silent bugs only a screenshot showed: Checkbutton on/off values, pack order, Scale resolution, Canvas colour names,
  window-canvas height forced to 260 px, PanedWindow orientation.
- Still approximate: `place()` layout, Scale vertical/ticks/label, `ttk.Style`, embedded Text windows, font changes,
  Spinbox `values`, Canvas scrollregion for non-window canvases, `smooth` lines, non-convex polygon fill, shrink-wrapped
  window size, grid spans, `option_add` fonts, `indicatoron=0`, undo when `undo=False`.

## 0.5.3 - 2026-11-22
Second real-app round: a whole project, *Tkinter GUI Application Development Cookbook* (Packt, 65 files, 8 chapters,
modules that import each other). Ported as a folder, every app run, compared with real Tk 8.6 screenshots, and every
button clicked. First run: 56 of 65 started; now 63 (the other 2 are library modules with no main program).
- Porter: `tk.Label(self, **options)` forwarding (the options used to arrive as the label's *text*, printing a Python
  dict); `*values` into `OptionMenu`; tkinter's option abbreviation `textvar=`; dialog functions passed around as values
  (`create_button(mb.askyesno, ...)`); constants FIRST/LAST/CURRENT/ALL/ARC/ROUND/... Whole folder: 65 files graded
  "review", none "unsafe" (6 were), in 2 s with `--jobs 2`.
- Run time: a widget created without a parent joins the newest window (tkinter's default root); old-style
  `Var.trace("w", cb)` and a working `trace_remove`; `Window.update/iconbitmap/option_add` accept their arguments;
  `Menu.add_radiobutton`; `Notebook.enable_traversal`; `<<NotebookTabChanged>>` fires when a notebook is first shown;
  `Canvas.postscript` (says it cannot); Canvas defaults to Tk's own 378x265 and answers `winfo_width()` before the
  first frame; a canvas packed with fill/expand takes the free room; an Entry in a grid cell has Tk's natural width
  (it was a sliver).
- **Name clashes, round 3 (the biggest lesson):** user subclasses define their own `size`, `open`, `close` and `run`.
  TK 4K's own code called those names, so `class Form(tk.Toplevel): def open(self)` crashed in `__init__`, a
  `self.size = tk.StringVar()` broke the window, and `def run(self): self.mainloop()` would recurse. Internals now use
  private names (`_do_open`, `_do_close`, `_size`, `Window.run(self)`).
- Still approximate (see docs/research/LOG.md): label/frame background and foreground colours, `option_add` fonts,
  `place()`, grid row/column spans, Spinbox `values=`, shrink-wrapped window size.

## 0.5.2 - 2026-11-22
Real-app round: the turtledemo viewer from the standard library and the 34 programs of "Tkinter By Example"
(Dvlv, 2018) were run through the porter and compared with real Tk 8.6 screenshots.
- **Blocking dialogs.** `filedialog.askopenfilename/askopenfilenames/asksaveasfilename/askdirectory/askopenfile/
  asksaveasfile`, `simpledialog.askstring/askinteger/askfloat`, `colorchooser.askcolor` and
  `messagebox.askyesno/askokcancel/askretrycancel/askquestion/askyesnocancel` now open an in-app pop-up and *wait* for the
  answer (a nested event loop, `Window._wait_until`), returning what tkinter returns ('' or None on cancel). The
  porter maps them to `ui.<name>`. `ui.dialog_answers` pre-loads answers for tests and unattended runs.
- `Toplevel` subclasses (`class Pop(tk.Toplevel)`) port; Toplevel gained transient/resizable/protocol/grab_set/
  wait_window/... (the cause of all five "unsafe" grades in the book apps).
- `Canvas.create_window` (the scrollable-frame idiom) shows the frame in a scrolling region.
- `ui.TclError`; `font.BOLD/ITALIC/ROMAN`; colour names (`"black"`, `"lightgrey"`) accepted everywhere a colour is;
  `create_image((x, y))` / `create_text((x, y))` take a coordinate pair.
- **Two silent bugs found only by looking at screenshots:** the `"center"` anchor was read as `"ne"` (the word contains
  n and e), so canvas images landed in the wrong place; and Tk's abbreviated option `textvar=` was ignored, which
  dropped a timer label.
- Porter: libraries built on live tkinter objects (turtle, idlelib, PIL.ImageTk, customtkinter, ttkbootstrap, ...)
  are graded "unsafe" with a pointer to `python -m tk4k.classic`; the earlier "review" grade was too kind.
- Result on the book's 24 full programs: before 13 start, after 21 start (the other 3 are not valid Python or
  abridged snippets that were never self-contained). Content matches real Tk in the screenshots; backgrounds on
  labels, sidebar panes and vertical expand are still approximate (see docs/research/LOG.md).

## 0.5.1 - 2026-11-22
- Porter run safely on folders: every file is ported in a worker process watched by the parent. A file that crashes
  the interpreter, runs out of memory or hangs costs that file only (reported as failed with the reason; a fresh
  worker carries on). Memory cap per worker from the free RAM (60 %, 256 MB-2 GB), per-file `--timeout` (600 s),
  a "still working" heartbeat every 5 s with the worker's memory, a time-left estimate from this machine's own speed,
  workers die with the parent, and a `tk4k_port_summary.json` in the folder. `--jobs N` / `--jobs auto` (default 1),
  `--in-process` for the old behaviour. Test hook `TK4K_PORT_TEST=crash:NAME,hang:NAME,oom:NAME`.
- Fast skip: files that mention tkinter but only use its constants or type hints are skipped by Python's own `ast`
  parser before LibCST runs. Checked against the whole corpus: all 613 reports and translated files identical.
- Corpus (613 tkinter files, one core): 132 s -> 118 s; with `--jobs 2`: 66 s. One worker costs about 1.5 % over
  in-process. Not done (deliberately): replacing LibCST's name resolution (55 % of the time) with our own alias table;
  it is the part that gets aliases and `import *` right, and a slower safe one-off is preferred.

## 0.5.0 - 2026-11-22
- Closed the 0.4.x gaps:
  - Canvas `tag_bind` now fires (press, double, drag on motion only, release, enter, leave, motion) with item hit-testing;
    `bbox`, `find_overlapping`, `find_closest`, `gettags`, `tag_raise/lower`, `itemcget`, `type`; text items use tkinter anchors.
  - Images: `ui.PhotoImage` (file/data, base64 str or bytes, `zoom`, `subsample`, `put`, `get`) decodes PNG, GIF and PPM in
    pure Python (Pillow only for other formats); shown on Label, Button and `Canvas.create_image`. Native textures (SDL renderer).
  - Text tags: ranges follow inserts/deletes; foreground, background and underline drawn while the Text is read-only;
    `tag_add/remove/delete/names/ranges`, `index`.
  - Combobox editable by default like ttk (read-only with `state="readonly"`), `textvariable`, reloads a focused field.
  - Treeview: tag colours, `selectmode="extended"` (Ctrl/Shift), `move/index/parent/next/prev/exists`, `identify_row`,
    mouse bindings with event.x/.y (app-level drag-and-drop works), `open=`, `tag_has`, `tag_bind`.
- Third batch of ten hard programs (tests/port_apps4): all port and run. Teachable bugs fixed: `Treeview.parent()` and
  `Notebook.index()` clashed with TK 4K attributes (internal code now uses `.master`; `Tabs.index` is a callable int);
  `Frame(nb)` became a tab before `nb.add()`; Listbox `itemconfig` missing and `delete` left the selection on the wrong rows;
  `wm_attributes`, `event_generate`, `font.Font` added; Text `width=` (characters) kept.
- Benchmark of the translator's cost (docs/research/porting-tool/bench).
- `tk4k.classic` tests now pass on Tk 8.6 (Python 3.12) as well as Tk 9.0.
- Not done: per-tag fonts and colours while a Text is editable, `Text.tag_bind`, grid `rowspan`, theme font only,
  Treeview `detach`, animated GIF, timers that change nothing still redraw 2-3 frames.

## 0.4.1 - 2026-11-22
- README front page: xkcd #353 "Python" by Randall Munroe (CC BY-NC 2.5), hot-linked and credited; see THIRD_PARTY_NOTICES.
- Porter: the "next ten hardest" (tests/port_apps3) found 9 teachable bugs; fixed: OptionMenu -> Dropdown, Menubutton -> Button,
  PanedWindow -> Frame (+ `.add`), positional args of hard widgets now reach the rewriter, Window `bind/focus_set/protocol/register/
  columnconfigure/rowconfigure` are no longer graded unsafe.
- Runtime: `Canvas.tag_bind/tag_unbind`, `Tree.tag_configure/tag_bind`, `register()`, `columnconfigure(weight=)` on any container
  (it used to alias `focus_set` and crash on `weight=`).
- Known gaps: Canvas tag_bind callbacks are stored but not yet fired; Treeview tags are stored but not drawn; Text tags not coloured.

## 0.4.0 - 2026-11-22 (the ten hardest components are real widgets)

### Added
- Widgets: `Canvas` (retained items: line/rectangle/oval/polygon/text, move, delete, itemconfig, click/drag events), `Menu` (menu bar and drop-downs),
  `Tabs`/`Tab`, `Radio`, `Spinbox`, `Listbox`, `Tree` (hierarchy, columns, headings), `Dialog`/`Toplevel` (modal pop-ups),
  `Window.message / ask_yes_no / ask_string / ask_open_file` (callbacks, plus an in-app file chooser), `Style` and `Scrollbar` stand-ins,
  `Frame`/`LabelFrame`. `Dropdown` gained get/set/current, `TextArea` the Text methods (insert/get/delete with "1.0"/"end").
- **Run-time tkinter compatibility**: `.pack()/.grid()` (side, fill, row, column, columnspan, sticky, columnconfigure), `.config()/[]`, `.bind()`
  for Entry/Canvas/Listbox/Tree/Combobox, `Window.title()/geometry()/minsize()/protocol("WM_DELETE_WINDOW")/bind("<space>")/mainloop()`,
  `Var.trace_add`, `ui.mainloop()/toast()/ask()`.
- Porter **imperative mode**: class-based apps, loops, functions and any file using the new widgets keep their own structure with names swapped.
  Tested on 5 easy + 5 moderate realistic apps (`tests/port_apps2/`) and the ten hardest components (`examples/hardest/`, hand-ported).

### Changed
- Corpus (265 real tkinter files): review 6 -> 60, skipped 238 -> 126, failed 0.
- `Slider` shows whole numbers for integer ranges; `Progress` understands tkinter's `maximum`.

## 0.3.0 - 2026-11-22 (first real customer: ErrCode)

### Added
- Widgets: `TextArea` (multi-line), `Dropdown`, `Table` (columns, coloured rows, selection), `QRView` (square on/off matrix),
  `Label(color=...)`, `set_clipboard()` / `get_clipboard()`. Native: `text_colored`, `input_multiline`, `combo`, `begin/end_child`, `selectable`, `draw_matrix`, clipboard.
- ErrCode's window is built with TK 4K (see the ErrCode repo): the practical test of the toolkit.

### Fixed
- `Window.set_theme()` before the window opened crashed the process (native core not initialised). It is now remembered and applied at start.

## 0.2.0 - 2026-11-21 (the porting tool, built)

### Added
- **`tk4k.port`** (`python -m tk4k.port`, `tk4k-port`, launchers `TK4K-Port-*`): translates tkinter apps into TK 4K apps with LibCST.
  Output `NAME_tk4k.py`, `.report.json`, `.port.log`; grades safe / review / unsafe / failed / skipped; exit status 0 / 1 / 2.
  Folder mode with a progress line per file; `--check` writes nothing.
- **Nothing is deleted.** `ui.Placeholder` (new widget) replaces unsupported widgets; `ui.unsupported()` replaces unsupported calls
  and returns a null object so the program carries on. tkinter constants (`tk.END`, `side=tk.LEFT`) become plain values; calls in
  expressions (`if messagebox.askyesno(...)`) no longer leave undefined names behind.
- **Alerts, logs, QR error reports** (`tk4k._alerts`, `ui.install_alerts()`): the translated program logs to `NAME.tk4k.log`,
  toasts "N widgets are placeholders", prints one exit summary and a `TK4K1-...` report string, with a QR picture when `segno`
  is installed. If the optional ErrCode plug-in is installed the events are ErrCode codes 901-906 and the report is an `EC2-` string.
  `python -m tk4k.port --decode REPORT` reads either kind.
- Callback errors in a TK 4K window are now recorded in the same log and report.
- 15 tests (`tests/test_port.py`); launcher tests extended; optional extras `tk4k[port]`, `tk4k[qr]`.

### Changed
- The prototype `scripts/spikes/tk4k_port_spike.py` became `src/tk4k/port/engine.py` (removed from `scripts/spikes/`; in git history).
- Translating a file with a bad source or an internal error now produces a report and exit status 2 instead of a traceback; output is
  written only if it compiles, and atomically.
- Class-based UIs are refused cleanly ("skipped", nothing written) instead of producing a half-translated file.

## 0.1.4 - 2026-11-21 (research: the porting tool; library unchanged apart from the version)

### Added
- `scripts/spikes/tk4k_port_spike.py`: LibCST prototype that translates flat tkinter scripts into TK 4K apps, with a
  safe/review/unsafe grade, `# TODO tk4k:` markers and a JSON report.
- `docs/research/porting-tool/`: prior art and licences, the prototype's results (a translated app running in TK 4K, with screenshots),
  bugs found, and a 270-file corpus measurement (`corpus/grades.csv`).
- `docs/PORT_TOOL_DESIGN.md`: design for `tk4k.port` (restructure mode + rename mode, placeholders, optional AI pass).
- Log entries, research notes part 5, paper section 13 "Can a tool do the porting?".

## 0.1.3 - 2026-11-21 (plan and research; library unchanged apart from the version)

### Added
- `docs/COMPAT_PLAN.md` v3: modular backbone (kernel + drop-in modules + tk4k.classic fallback); what to port exactly
  (pack/grid/place/bindings/options, 6,849 lines of Tk's C), what to rebuild as subsets (Text, Canvas), what not to port.
- `docs/research/hard-parts/`: Tk source sizes by subsystem, Text/Canvas usage, prior art and cheap building blocks.
- Log entries, research notes part 4, paper section 12. Plan v2 moved to `docs/research/compat/`.

## 0.1.2 - 2026-11-20

### Added
- `tk4k.classic`: run unmodified tkinter apps on real Tk with TK 4K's look (`python -m tk4k.classic app.py`); option database for
  classic widgets, generated `tk4k` ttk theme with rounded elements (pure-Python PNG writer), installed-font selection, desktop
  dark-mode detection, `TK4K_THEME` / `TK4K_ACCENT` / `TK4K_CLASSIC` switches. 8 tests (`tests/test_classic.py`, need Tk + display).
- `scripts/build_tk_wheel.py` and `dist/tk4k_tk-…-cp313/cp314…whl`: real Tcl/Tk 9 + tkinter for Pythons without tkinter.
- `scripts/classic_shot.py`: screenshot + idle-cost harness for real tkinter apps.
- `docs/COMPAT_PLAN.md` v2 (v1 moved to `docs/research/compat/`), `docs/research/classic-skin/`, `docs/research/LOG.md`,
  research notes part 3, paper section 11.

### Changed
- `import tk4k` no longer fails when the compiled core is missing; `tk4k.classic` works without it, and native names raise a clear error.

### Fixed (in the new skin, before release)
- 0.5 s start-up cost; crash on `tkinter.Tcl()`; second `Tk()` left unskinned (id reuse); Canvas backgrounds darkened.

## 0.1.1 - 2026-11-20 (research and plan; no library behaviour changes)

### Added
- `docs/COMPAT_PLAN.md`: plan for running existing tkinter apps unchanged (replace `_tkinter`, reuse CPython's tkinter).
- Research data in `docs/research/compat/`: static scan of 482 tkinter files from 13 projects, runtime Tcl command logs
  of 8 programs under real Tk 9.0, an app-by-app build order, the corpus list and the test apps that were recorded.
- Tools: `scripts/tk_scan.py` + `tk_scan_report.py` (what tkinter features does this code use?),
  `scripts/tk_record.py` + `tk_record_report.py` + `tk_record_plan.py` (record what a running app asks of Tk),
  `scripts/tk_vocab.json` (tkinter/ttk vocabulary from Tk 9.0, so the scanner works without tkinter installed).
- `scripts/spikes/fake_tkinter_spike.py`: CPython's unmodified tkinter running on a Python stand-in for `_tkinter`.
- Research notes part 2 and a new paper section (10. "Next: old tkinter apps, unchanged").

### Changed
- Version strings to 0.1.1. The wheel's code is unchanged apart from the version.

## 0.1.0 - 2026-11-20 (alpha, first public build)

Project started 2026-11-20 15:39.

### Added
- Native core on SDL3 + Dear ImGui (SDL renderer: GPU when available, software fallback), blocking event loop, redraw only on change.
- Widgets: Window, Row, Column, Grid, Label, Button, Entry, Checkbox, Slider, Progress (value or busy), Separator, Spacer.
- `Var` with `.trace`, `after`/`after_idle`/`after_cancel`, thread-safe `post`, `toast`.
- Themes (dark, light, auto, custom `Theme`), bundled Inter font (Latin subset), high-DPI scaling (untested off Linux).
- `tk4k.testing.Harness`: fake clicks, typing and keys; screenshots; no screen needed.
- Demo gallery, hello example, benchmark script, click-and-launch launchers (Linux tested; Windows and macOS written, not run).
- 22 tests; stable-ABI wheel (`abi3`, Python 3.12+) tested on 3.12 and 3.13; CI workflow for other platforms (never run).

### Known issues
See README "Honest status" and docs/DESIGN.md section 7.
