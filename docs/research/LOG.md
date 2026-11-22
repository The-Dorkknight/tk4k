# TK 4K research and build log

Plain chronological log, newest last. Times are Europe/London.

## 2026-11-20

- **15:39** Project started (Sonnet). Decisions: SDL3 + Dear ImGui, Apache-2.0, repo `tk4k`.
- **15:41** SDL 3.4.8 built static in the sandbox with optional X11 extras switched off (missing dev packages).
- **15:46** First native build. **15:48** smoke test: typing, clicking, toast, screenshot all fine.
- **15:49** Fixed: Enter in a single-line field never fired (ImGui drops focus on Enter).
- **15:52** Found: wheel tagged abi3 but containing a 3.13-only module; fixed with `Development.SABIModule`.
- **15:56** Fixed: animation drew 40 fps instead of 20 (every wake asked for 2 frames).
- **16:05** v0.1.0 released (22 tests on 3.12 and 3.13).
- **16:21** (Opus) Compatibility research: static scan of 482 files / 13 projects; runtime Tcl recording of 8 programs.
  The first recording batch was **blocked by the safety check** (it ran example scripts from cloned repos and started a detached
  X server). Re-done with trusted code only and one xvfb-run per program.
- **16:30** Spike: CPython's unmodified tkinter ran on a 170-line Python `_tkinter` stand-in.
- **16:36** v0.1.1 released (plan v1: re-create Tk on TK 4K).
- **16:45** Matthew: "there's got to be a more efficient way". Research: undroidwish (Tk on SDL2), sdl2x11emulation,
  tkinter-embedded (bundled Tk, macOS-only wheel).
- **16:52** Matthew: Mint is the main Linux, Bazzite an edge case; "isn't a reskin just a prettier Tk?"
- **16:55-17:10** Built `tk4k.classic` (skin) and `tk4k-tk` (bundled Tk wheel). Bugs found and fixed: 0.5 s start-up cost,
  `Tcl()` crash, interpreter id reuse, Canvas darkened. Tk 8.6 could not be tested here (old standalone builds crash in xcb
  even without the skin). cp313 bundled wheel tested on a Python with no tkinter.
- **17:10** Plan v2 written (routes A/A+/B/C/D); v1 kept under `docs/research/compat/`.

## 2026-11-21

- **22:00** Matthew: wants a clean, modular backbone; odd parts attached per program, built as needed; asks what to do with the
  too-difficult parts and for more cheap options.
- **22:05** Measured Tk's source by subsystem (Tk commit 679f101) and Text/Canvas method usage from the 2026-11-20 scan.
- **22:10** Web research: ImGuiColorTextEdit forks, IDLE mock Text, Jim Tcl, Tk embedding (-use / SDL_WINDOWID), Tk/Tcl in WASM,
  converters. No tkinter converter found.
- **22:20** Plan v3 written (kernel + modules; port ~6,850 lines exactly, rebuild used subsets, fallback for the rest); v2 archived.
- **22:35** 0.1.3 test run: 3 launcher tests "failed" because the test copy left out the launcher files (test setup mistake, not
  a code fault); with the files copied: 22 passed + 1 skipped (Python 3.12, no Tk), 30 passed (3.13 + bundled Tk).
- **22:50** Matthew: doesn't need exact Tk behaviour, wants a cleaner, prettier alternative; asks if a porting app could be built.
  Answer: yes, one tool with rules hand-crafted per widget family (not per app).
- **23:00** Prior art read (not run): tk2ctk (GPL-3.0, LibCST, safe/review/unsafe grades), tkupgrade (MIT, unfinished).
  Google LLM-migration papers noted. No tkinter → other-toolkit converter besides these.
- **23:10** Spike `scripts/spikes/tk4k_port_spike.py` (LibCST). Bugs met: lazy qualified names, functions moved below the UI,
  NameError from anonymous unsupported widgets, catch-all wrongly catching `messagebox.showerror` (fixed).
- **23:25** unit_converter translates with grade review and 0 TODO, and runs in TK 4K (convert result and error toast checked by script).
  classic_widgets: unsafe, 25 TODO (Spinbox/Radiobutton/Listbox/Scrollbar/Menu).
- **23:35** Corpus run (270 files, parse only, 100 s). 57 % helper modules, 24 % class-based; of the 115 UI-building files
  only 23 % are flat scripts; 8 of those 27 translate today. Conclusion: add a *rename* mode on a pack/grid-compatible kernel.
- **23:45** Research record `docs/research/porting-tool/`, design `docs/PORT_TOOL_DESIGN.md`, paper section 13, version 0.1.4.
- **22:40** Matthew: "Great, please build. Commenting out unknown is a disaster. Alerting and logging is essential, especially when this
  is a prototype. Let's build in QR error reports." Uploaded `errcode-0.2.0-wip.zip` (PolyForm Noncommercial).
- **22:42** Read ErrCode (plugin, `define_app` 900-999 codes, `EC2-` digit reports, segno QR). Licence conflict with Apache-2.0, so
  it is an optional add-on, never bundled.
- **22:50** Built `tk4k._alerts`, `ui.Placeholder`, `ui.unsupported`, `ui.install_alerts`; moved the spike to `src/tk4k/port/`; rewrote
  the rewriter so no line is deleted (calls, constants, expressions). Bugs met: submodule import failed without the compiled core
  (module `__getattr__` raised ImportError), LibCST's `ParserSyntaxError` was classed as a crash, test runs left a footer/log from
  `install_alerts` (tests now stub it), a stray ZeroDivisionError event at exit came from another test file's callback test.
- **22:52** classic_widgets now runs (67.20 after clicking Calculate); QR PNG decoded with OpenCV; Linux launcher run for real.
- **22:55** Corpus: 265 files, 43 s, 0 failed; 2 safe, 6 review, 19 unsafe, 238 skipped. 36 tests pass in a fresh venv (22 without LibCST).
- **23:59** 0.2.0 wheel rebuilt, paper section 13 rewritten, package zipped.

## 2026-11-21 - bug and edge-case sweep, ten hard components
- **00:10** Sweep of `tk4k.port` with 22 edge sources (star imports, CRLF, cp1252/BOM, empty, syntax error, null bytes, python2 print,
  loops, functions, rebinding, deep nesting, modern syntax). Never raises; output always compiles. Bugs found and fixed:
  star imports were "skipped" (now a static Tk 9.0 name table), bare `mainloop()` became unsupported (now `root.run()`),
  rebinding one variable silently dropped the first widget (now kept, with a note), cp1252/BOM sources failed (encoding detection),
  widgets created in loops/functions left only unsupported calls (now real widgets, "creation order" approximation noted).
- **00:20** Ten hard components (Text, Canvas, Menu, Listbox, Combobox, Notebook, Radiobutton, Spinbox, Toplevel+dialogs,
  Treeview+Scrollbar+ttk.Style): all translate, compile and run headless; each is graded "unsafe", with a visible placeholder or
  `unsupported` call and no commented-out code. 51 edge/port tests pass; corpus 265 files, 0 crashes (2 safe, 6 review, 19 unsafe, 238 skipped).
- Honest result: the porter degrades safely, but those ten components are NOT yet supported widgets. ErrCode's UI needs several of them,
  so the practical test is a hand-built TK 4K UI plus new native widgets (see 0.3.0).
- **01:10** 0.3.0: TextArea, Dropdown, Table, QRView, clipboard; ErrCode window built in TK 4K (330 lines), 98 ErrCode tests + 88 tk4k tests pass;
  OpenCV reads the QR off the rendered screen. Bug found by the real app: `set_theme` before start segfaulted (fixed + test).
  Limits: no file dialogs, font lacks block characters, Linux only, Windows/Mac untested.

## 2026-11-22 - five easy, five moderate, lessons, ten hardest
- **10:10** 10 new realistic apps through the 0.3.0 porter: 5 ran, 3 crashed at run time, 2 class-based were skipped. Causes:
  (1) class-based apps unsupported, (2) the UI block was hoisted ahead of module-level loops/functions that use it (NameError),
  (3) `widget.pack()` / `bind()` / `title()` on widgets or windows the translator could not see (AttributeError),
  (4) `Var.trace_add` missing, (5) Progressbar `maximum` ignored, integer Scale showed 2 decimals.
- **10:35** Lessons applied: a run-time compatibility layer in TK 4K (pack/grid/config/bind/protocol), and a porter imperative mode that keeps the
  program's structure. Re-run: 10/10 run, all graded review. Corpus 265 files: 0 failed.
- **11:05** Ten hardest hand-ported to real widgets (examples/hardest/), plus native code: menus, tabs, radio, spin, popups, tree, canvas
  (draw lists), `key_pressed`. Bugs found on the way: theme colours missing for menu bar / table header / tabs (dark on dark), `Widget.config`
  crashed on a style name, assignment to `tk.Tk.some_hook` produced uncompilable code (now guarded).
- Honest limits: no native OS dialogs (in-app ones, callback style: they cannot block); Text tags/colours, editable Combobox, Treeview drag/drop,
  Canvas images/tags-bbox/scroll not done; grid/pack are approximations (no real size negotiation); Linux only, Windows/Mac untried.

## 2026-11-22 - the next ten hardest, through the porter
Programs: OptionMenu, Menubutton, ttk.PanedWindow, Text tags, Canvas tag_bind + after() animation, Entry validatecommand,
<Key> with keysym, Toplevel grab_set/wait_window, Scale in a LabelFrame grid, Treeview tags + scrollbar.
First pass: 3 placeholders (n01-03), 1 false "unsafe" (n07), 5 runtime crashes (n01 aside: n05 tag_bind, n06 register, n09 columnconfigure(weight=), n10 tag_configure).
Teachable bugs:
1. Positional constructor args were dropped for hard widgets (OptionMenu(root, var, *values) lost var and values).
2. A convenience alias (`columnconfigure = focus_set`) hid a signature mismatch; any tkinter method stubbed by aliasing must take *a, **k.
3. The static grader and the runtime layer disagreed (OK_WINDOW lacked methods the runtime already had): keep one list.
4. Methods that exist but silently store (tag_bind, tag_configure) are a different gap from missing ones; they are logged, not drawn.
After fixes: 10/10 run headless, grades review.  Not done: tag_bind firing, Treeview/Text tag painting.

## 2026-11-22 (later) - closing the gaps, batch three, and what the translator costs
Gaps closed: canvas tag_bind firing + hit-testing, PhotoImage (pure-Python PNG/GIF/PPM -> SDL textures),
Text tag colours (read-only), editable Combobox, Treeview tag colours / multi-select / move / identify_row / mouse binds.
Each checked by pixels or callbacks in tests/test_gaps.py (decoders are byte-identical to Pillow's on 6 formats).
Batch three (port_apps4): PhotoImage, editable Combobox, log viewer, canvas DnD, tree DnD, listbox colours, dynamic
Notebook, live filter, grid form with font.Font, progress job with event_generate. First run: 6 ok, 4 crashes; after
fixes 10/10. Screenshots then showed two silent bugs that "ran fine": tabs off by one, Text squeezed to a sliver.
Teachable bugs:
1. Name clashes between tkinter methods and TK 4K attributes: Treeview.parent(iid) vs widget.parent;
   Notebook.index(tab) vs Tabs.index. Library code must use tkinter's own name for the container (.master).
2. Creating a child is not joining: Frame(nb) is not a tab until nb.add().
3. Event semantics: B1-Motion fired on the press frame (no motion). Compare positions.
4. A composite widget must record its whole rectangle (BeginGroup), not its last part (the arrow), or clicks miss.
5. Dear ImGui keeps its own buffer for a focused field: code that sets the value must ask it to reload.
6. tkinter's data= accepts base64 as bytes too; raw-bytes detection by magic number first.
7. "Runs without crashing" is not "works": look at the screenshot (2 of 10 were wrong but quiet).
8. Benchmark bug: my first "idle CPU" counted the window opening. Start the clock after the first frames.
Overhead: translator adds ~0.5 MB and ~10 % per frame at run time; 30 ms median to port a small app, ~0.13 s per
corpus file, 37 MB RSS for the porter. TK 4K vs Tk: +78 MB RSS, full-window software redraw ~5.5 ms vs Tk ~0.1 ms.
Also: Tk 8.6 became installable here (python3-tk for 3.12), so tk4k.classic was tested on 8.6 for the first time: passes.

## 2026-11-22 (later still) - making the porter safe and a bit faster
Terminology fixed: the *porter* (tk4k.port) converts source once, permanently, for every app; the *compatibility
layer* is the tkinter-style methods on TK 4K widgets that ported code calls at run time (pack/grid/config/bind);
tk4k.classic runs unchanged tkinter on real Tk with a modern theme. "Translator overhead" earlier mixed the first two.
Where the porter's time goes (2,376-line file): LibCST name resolution 55 %, positions 18 %, parsing 9 %, our rewrite 18 %.
Import cost 0.4 s once per process. In the corpus, files that are finally "skipped" were 41 % of the time.
Done: supervised worker processes (crash/hang/out-of-memory each tested with a hook), heartbeat, estimate, timeout,
memory cap, summary file; --jobs; a conservative ast pre-check (constants and type hints only -> skip).
Teachable: the first, looser pre-check let `make = tk.Button` through (a widget class stored to call later); a unit
test caught it before the corpus did. Rule now: outside type hints, any tkinter name that is not an ALL-CAPS constant
means "use the full porter". Verified identical on all 613 corpus reports and translated files, three ways
(in-process, 1 worker pinned to one core, 2 workers).
Not done: own name resolution (would roughly halve time, risks wrong output).

## 2026-11-22 (evening) - a real app, and a real book
Test 1: the standard library's turtledemo viewer (tkinter + turtle + idlelib). It cannot be ported: turtle.ScrolledCanvas
needs `master.tk` (the live Tcl interpreter), and idlelib the same. The porter had graded it "review"; now it detects
real-Tk libraries (a table of 17) and grades "unsafe" with the pointer to tk4k.classic, which runs it unchanged on Tk 8.6
with the modern look (screenshots in the paper). Corpus effect: 33 files moved review -> unsafe.
Test 2: "Tkinter By Example" (34 files). First run 13 start. Causes of the rest, in order of how much they taught:
1. `class X(tk.Toplevel)` was unsupported -> 5 apps graded unsafe at once. One mapping fixed all five.
2. Blocking dialogs: filedialog/simpledialog returned nothing. A nested event loop run from a callback (callbacks run
   outside the frame draw) makes them behave like tkinter. Answers can be pre-loaded for tests.
3. `Canvas.create_window` for the scrollable-frame idiom (2 apps).
4. Harness mistakes are findings too: apps open "assets/..." relative to the project root, not to Code/.
5. Silent bugs, found only by putting the real Tk screenshot next to ours: "center" in "center" matched both "n" and
   "e" in the anchor test (image in the wrong place); `textvar=` is a legal abbreviation of `textvariable` and was
   dropped (a missing label). Lesson: Tk accepts unambiguous option abbreviations; substring tests on option or
   anchor names are a trap.
6. Not valid Python is a legitimate "failed": one file in the book folder is a regex notes file.
Still approximate (seen in the side-by-side): label/frame background colours, `font=(None, 16)` sizes, sidebar panes made
of nested frames, vertical expand/fill of Text, a missing scrollbar on the canvas window.
Not measured: any real app on a real GPU, Windows or Mac.
Also noted: the static (simple-app) path of the porter still reports dialogs as ui.unsupported (graded unsafe, said out
loud); only the imperative path maps them to the new blocking dialogs. A dialog called before mainloop() waits for a
person, exactly as in tkinter; tests and unattended runs pre-load answers with `ui.dialog_answers`.
Full suite: 183 passed / 2 skipped (Python 3.12 with Tk), 175 passed / 3 skipped (3.13 without tkinter).

## 2026-11-22 (night) - a whole project: Tkinter GUI Application Development Cookbook
Chosen because it is multi-module and covers different ground from the last two rounds: ttk Treeview/Notebook/Combobox,
threads and `after`, canvas animation, custom composite widgets, `**kwargs` forwarding. (GitHub search needs a linked
account here; PyPI and `git clone` worked.) Method: port the folder with `--jobs 2`; copy every `X_tk4k.py` over `X.py`
so modules import each other's ported versions; run each app headless with a screenshot; run each original on real Tk 8.6;
look at all 60 pairs; then click every button in every ported app and collect callback errors.
Numbers: 65 files ported in 2 s (2 workers). 56 of 65 started at first, 63 now; the other 2 are library modules.
64 buttons clicked: 2 callback errors found, both fixed. Tests: 183 passed / 2 skipped before, 195 / 2 after (Python 3.12 with Tk); 187 / 3 on 3.13 without tkinter.
Teachable bugs, most important first:
1. Name clashes again (third time: parent/index, then size/open/close/run). Library code must call private names;
   a subclass written for tkinter will define `open`, `close`, `run`, `size`, `title`, `update` freely.
2. `**options` forwarding is everywhere in real code; the porter treated it as a positional argument.
3. `*values` into OptionMenu was packed as one list item (displayed as a Python tuple).
4. Default root: `ttk.Frame(None)` / `TtkCalendar()` with no master attaches to the one Tk window. A custom calendar
   widget was blank until that was handled.
5. Virtual events have a first-show behaviour: `<<NotebookTabChanged>>` fires when the notebook first appears.
6. Aliases with the wrong arity: `update = iconbitmap = option_add` (all `def update(self)`) crashed on arguments.
7. A function used as a value (`mb.askyesno` passed to a helper) is not a call: the call-only rewrite missed it.
8. Cheapest test of callbacks: click every button once. It found two crashes a screenshot never would.
9. Real Tk's `winfo_width()` after `update()` returns the real size; ours had no frame yet. Answer with the size the
   widget will have. Tk's default Canvas is 378x265 (10c x 7c).
Still approximate, seen in the pairs: background/foreground colours of Labels and Frames, `option_add` fonts, `place()`
and grid row/column spans (chapter 2's layout lessons look like a plain list), Spinbox `values=`, and windows that
shrink-wrap their content in Tk but keep a fixed size here. Not measured: GPU, Windows, Mac, a real 7th-gen i3.

## 2026-11-22 (late night) - forty awkward components (tests/port_apps5, n21-n60)
Method: write 40 small programs that each lean on one awkward corner of tkinter, port the folder, run every app headless,
click every button, then compare five of them (n25, n29, n31, n45, n59) with real Tk 8.6 screenshots (docs/img/batch5.png).
Numbers: 40 ported in about 1 s. First run: 10 unsafe / 30 review, 3 failed to start (`window_create`, `create_arc`,
`Button.flash`), 20 of 40 raised errors (30 errors: 27 AttributeError, 1 ValueError, 2 NameError), 89 clicks.
After fixes: 0 unsafe, 40 review, 0 start failures, 125 clicks, one error left (n56, `nametowidget` on a static Frame).
Tests: 245 passed / 2 skipped on 3.12 with Tk, 237 / 3 on 3.13 without tkinter.
Teachable findings, most important first:
1. Runs is not works. Six bugs ran cleanly and were only visible in pictures: Checkbutton onvalue/offvalue ignored; pack
   order followed creation order; Scale resolution ignored; Canvas colour names missing ("lightgreen"); a canvas that
   holds windows was forced to at least 260 px high; PanedWindow ignored orientation.
2. A global native flag leaks between windows: `Window.quit()` on an unstarted window ended a later window's nested wait.
   It surfaced only as a hang in the test suite after other tests had run. Lesson: any process-wide flag needs an owner.
3. Name clashes, fourth time: `Dialog._win` hid the `Widget._win()` method. Private names for all internals; this one
   needs a lint (any attribute assigned in the library that is also a method name).
4. The porter has two paths (static and imperative). Fixes had to be made twice, or in the shared helper (`_base_init`).
   `"__init__"[:1]` is "_", so a lower-case test sent base `__init__` calls to the unsupported bucket.
5. `visit_Call` adds call funcs to the skip set, so attribute rewrites for called functions belong in `leave_Call`.
   A second `visit_Call` defined later in the class silently replaced mine.
6. A Var trace is queued until the next frame, so anything that must be right immediately (undo, `edit_modified`) has to
   record synchronously.
7. Tests that call `quit()` on unstarted windows, or rebind module attributes (`ui.dialog_answers = ...`), do not do what
   they look like; mutate in place and close with the harness. A dialog that waits for a person must be answered by a timer.
Still approximate (see CHANGELOG 0.5.4). Not measured: real GPU, Windows, Mac, a real 7th-gen i3, phone QR scan, ROG Ally.

## 2026-11-22 (evening) - anticipating problems, and two unseen corpora (0.5.5)
Question: what errors do tkinter programs commonly hit, and can the porter see them coming?
Pondering first (no running): the classes of failure seen in five rounds were (1) a tkinter method TK 4K lacks ->
AttributeError, (2) a method with a different signature -> TypeError, (3) a program name colliding with TK 4K's own
state (`self.text`, `self.error`), (4) bindings that silently never fire, (5) things that need Tcl, and (6) mistakes
that fail in tkinter too. Ranking the missing methods by use in ~1,700 known files gave the implementation list; the
other ~190 tkinter names go to a logged no-op (the safety net). Ranking needs type inference: raw counts are full of
`str.replace`, `list.remove`, `logging.info`.
Held-out test 1: 194 programs from Codemy's tkinter course (no licence file: run here, never copied). Predictions
were written by the porter before any program ran. Baseline 0.5.4 in its own venv (the released wheel).
  0.5.4: started 130, failed to start 56, programs with errors 75, errors 81, unsafe 100.
  0.5.5 first contact: started 138, failed 48, with errors 60, errors 66, unsafe 73.
  0.5.5 after fixing what it taught: started 142, failed 42, with errors 55, errors 62, unsafe 25 (24-25 by run).
  Missing third-party modules: 31 programs (tkcalendar, openpyxl, mysql, pygame, pandas...); not TK 4K's business.
Prediction quality, first contact: of 11 TK 4K-caused problems, 4 predicted (36 %). Misses were argument shapes:
`resizable(width=False, height=False)`, `Treeview.insert(iid=0)` (tkinter makes ids strings), `itemconfig(lb.curselection())`
(Tk reads a 1-tuple as its item), `Grid.columnconfigure(root, ...)` with a star import, `help(colorchooser)`.
Precision: method predictions 2 made, 1 hit at run time (the other in an unclicked callback). Advice was noisy:
NO-MAINLOOP 11 of 11 wrong (bare `mainloop()` not counted), NONE-CHAIN 85 for 2 real uses (both in comments).
Fixed: 0 and 0 now. New check born from the misses: SIGNATURE (bind the call's argument shape to TK 4K's real
signature). Run over all ~900 tkinter files here it found 5 mismatches in 8 s; all fixed.
Held-out test 2: geekcomputers/Python (MIT), 46 tkinter files. The run was refused by the session's safety check,
reasonably: that collection includes keyloggers and network scripts, and running downloaded code unread is a risk.
So it was only parsed: 49 files ported in 8 s; it found two porter bugs: a program's own `global ROUND` was rewritten
to `global 'round'` (star-import constant), and `class Background(tk.Canvas)` was not supported (now `ui.tkbase`).
Recall of the improved predictor on fresh code is therefore NOT measured yet.
Teachable findings:
1. Most "incompatibilities" are argument shapes, not missing features. Check calls against real signatures.
2. A table generated from the real library (tkinter's 439 method names) beats a hand list, for the safety net and
   for prediction; and the prediction should use the same tables as the run time so they cannot drift apart.
3. Advice must be checked for precision as hard as warnings: two codes were wrong ~100 % of the time.
4. Alias lines are dangerous: `update_idletasks = lift = ... = attributes = update` silently replaced a real method.
5. Faithful errors count as compatibility: an empty Listbox selection now raises tkinter's own TclError message.
6. Some corpora should not be executed: parsing is enough for the porter half of the test.
Not measured: real GPU, Windows, Mac, a real 7th-gen i3, phone QR scan, ROG Ally.


## 2026-11-22 (night) - the differential hunt (0.5.6)
Idea: real tkinter 8.6 is installed here, so use it as the oracle instead of judging by eye. Same call sequence on a real Tk
widget and a TK 4K widget (via tkbase), compare returns, error kind, read-back state; ignore geometry.
- Built tools/diffhunt (core, variants, mine, rank, accepted). 1,538 generated sequences ran in 2-3 s; mining 4,595 corpus
  files (parse only) added 279 whole sequences and 375 call shapes: 2,649 sequences in 4 s.
- First run: 241 differences, 137 by design (layout, timer ids, option vocabulary, ids of binds) -> accepted list with reasons.
  Ranked by corpus use. 71 outside the list on released 0.5.5 (measured by running the hunt against the 0.5.5 source), 27 now.
- Biggest surprises: Text.get(...,"end") had no trailing newline since the start; Treeview raised KeyError for a missing item
  where tkinter raises TclError; `get(SEL_FIRST, SEL_LAST)` never raised, so "no selection" branches never ran; Scale did not snap.
- Two old tests encoded the wrong behaviour (undo on empty raising, count without the final newline) and were corrected.
- Comparator lessons: tkinter answers void calls with "", None or () depending on the widget (treated as equal); a miner that
  does not tell tk from ttk reports ttk-only methods (state, hide) - accepted with a reason; TK 4K's own TclError must count as tkinter's.
- Left: Text "@x,y" indexes, Spinbox bad-index errors and defaults, Canvas coords/itemcget details, Listbox anchor, Combobox.get after
  insert, ttk `state()`. Not held-out; recall on fresh code is NOT measured. Linux, Tk 8.6, Python 3.12 only.
