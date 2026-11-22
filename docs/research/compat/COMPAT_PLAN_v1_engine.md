# (Superseded 2026-11-20 by docs/COMPAT_PLAN.md v2. Kept for the record.) TK 4K compatibility plan v1: run tkinter apps on a TK 4K engine

*Written 2026-11-20. Research data, tools and logs are in `docs/research/compat/` and `scripts/`.*

## 1. The goal

Take an existing tkinter app and run it on TK 4K with **no code change** (`python -m tk4k.run myapp.py`) or a one-line
change (`import tk4k.compat; tk4k.compat.install()` before importing tkinter). Two payoffs:

1. **Runs where Tk is missing.** Fedora's `python3-tkinter` subpackage carries tkinter *and* turtle, so on Bazzite-style
   immutable systems the whole thing is absent, not just Tcl/Tk. TK 4K needs no system packages.
2. **Instant facelift.** Old apps pick up TK 4K's themes, fonts and high-DPI scaling, with a "faithful" switch for apps
   that hard-code colours.

It will never be 100 %. The plan aims for "most small and medium apps, unchanged", measured, with a clear report for the rest.

## 2. What was measured (summary)

Full tables are in `docs/research/compat/`. Three kinds of evidence:

**Static scan** (`scripts/tk_scan.py`, reads code without running it) of 482 tkinter files from IDLE, Thonny, turtledemo,
a book of complete tkinter apps, the CustomTkinter / ttkbootstrap / TkinterMapView / tkinterdnd2 examples, and the
library code of seven popular add-ons.

- In **app code**, the 100 most-used classes + methods + modules fully cover **64 %** of files; 150 cover **86 %**; about 290
  cover all of them.
- Most-used widgets in apps: Label, Frame, Button, Tk, Entry, Canvas, PhotoImage, Text, StringVar, Menu. Geometry: `pack` in 40 %
  of all files (`fill`, `expand`, `side`), `grid` 18 %, `place` 13 %.
- Add-ons are everywhere in modern code: ttkbootstrap, PIL.ImageTk and CustomTkinter are the top three in app code.
- Raw Tcl (`tk.call`, `tk.eval`, `.tcl` files) is rare in apps (2-5 % of files) but common inside add-on libraries
  (ttkbootstrap, pygubu, tkinterdnd2). CustomTkinter, guizero, TkinterMapView and turtle use **none**.

**Runtime recording** (`scripts/tk_record.py`, wraps the object tkinter talks to and logs every command) of 8 programs under real
Tk 9.0: IDLE, turtledemo, a canvas game, a data-entry form, matplotlib-in-Tk, a CustomTkinter app, a ttkbootstrap app, turtle.

- **181 distinct Tk commands** (command + subcommand, after normalising) covered all eight. Per app: 12 (canvas game) to 73 (IDLE).
- **No app used `eval`**: every Tcl command went through tkinter's structured `call()`. Scripts only appear for themes (`source x.tcl`).
- Two C extensions reach *around* tkinter to Tk's C API through `interpaddr()`: **PIL** (`PyImagingPhoto`) and **matplotlib**
  (`mpl_blit_*`). No emulation can serve those; they need small Python-side adapters (section 5).
- CustomTkinter draws its widgets on Canvas (26 canvases and 26 frames in one small window): get Canvas right and CustomTkinter follows.
- Traffic is modest for Python: 900-1,000 commands per second at most (canvas game, CustomTkinter), plus many cheap value
  conversions (`getdouble` 12,000 calls in 4 s).

**Feasibility spike** (`scripts/spikes/fake_tkinter_spike.py`): CPython's **unmodified** tkinter and ttk packages ran on a
170-line Python stand-in for `_tkinter`, with no Tcl or Tk at all: options, `cget`, `w["text"]`, `configure()`, `StringVar.trace_add`,
button callbacks, `after`, pack and grid. Three small Tcl details had to be matched (pre-set `tk_version`, `_flatten` dropping
`None`, one-item lists used as command prefixes): exactly the kind of thing a conformance suite catches.

**Conformance suite available:** CPython's own `Lib/test/test_tkinter` and `Lib/test/test_ttk` contain **874 test methods**.
The interface underneath (`_tkinter`) is small: about 30 methods on one object plus a few module functions and constants.

## 3. The key decision: where to translate

| | A. Python-level shim | **B. Replace `_tkinter` (recommended)** | C. Real Tcl + Tk commands on ImGui |
|---|---|---|---|
| What | Write our own `tkinter` package whose classes map onto tk4k widgets | Keep CPython's tkinter Python code; provide our own `_tkinter` that answers Tk commands and draws with TK 4K | Embed a real Tcl interpreter; register Tk's commands implemented on TK 4K |
| Prior art found | Brython's tkinter port (stopped: Text too hard, blocking dialogs impossible in a browser); Pyroom's browser engine (internals not published) | None found | None found |
| tkinter API covered | Only what we rewrite (tkinter + ttk are ~16,600 lines of Python) | All of it, for free: tkinter, ttk, messagebox, simpledialog, scrolledtext, font, turtle | All of it |
| Add-ons that call `tk.call()` | Break | Work, if the commands exist | Work |
| Tcl scripts (`eval`, `source theme.tcl`) | Break | Need a small Tcl subset (later layer) | Work |
| C extensions via `interpaddr()` (PIL, matplotlib) | Adapters | Adapters | Still adapters (no real Tk C API) |
| Conformance tests | Must write our own | CPython's 874 tests apply directly | Same |
| Size / build | Small | Small (pure Python first) | + Tcl library per platform (about 2 MB, plus building it everywhere) |
| Cost | Highest (rewrite tkinter's behaviour *and* Tk's) | Middle (implement Tk's behaviour once) | Middle-high (Tcl embedding, C glue) |

**Recommendation: B**, with a later, optional "mini-Tcl" layer (section 4, L5) for theme scripts. B gives every tkinter-based
toolkit (CustomTkinter, guizero, PySimpleGUI, pygubu, appJar, easygui, turtle, Zelle `graphics.py`, Tkinter-Designer output) a
route to TK 4K without anyone touching their code. It also lets us measure progress honestly with CPython's own tests.

The work in B is implementing **Tk's behaviour** (widgets, geometry managers, events, `wm`/`winfo`, images, fonts, ttk styles)
in Python on top of TK 4K's renderer. That is real work, but it is bounded by the 181 commands measured so far.

## 4. Architecture (layers)

```
 existing app  ─ import tkinter ─▶  CPython tkinter / ttk  (unchanged; bundled copy when the system has none)
                                         │  tkapp.call("button", ".!button", "-text", "Hi") ...
                                         ▼
 L1  tk4k.compat._tkinter      the ~30-method tkapp object: call, createcommand, variables + traces, after,
                               value conversion (getint/getdouble/splitlist), thread hand-off, TclError
 L2  Tk object model           widget registry (paths, classes, option tables with Tk's defaults and option
                               database), pack / grid / place algorithms, bindtags + event sequences + virtual
                               events, focus, grab, wm / winfo, images, fonts, ttk::style
 L3  Renderer bridge           draws the laid-out tree with TK 4K's core: absolute positions, clipping, Canvas
                               display lists, Text runs, Treeview rows, multiple windows, cursors, native dialogs
 L4  Ecosystem adapters        PIL.ImageTk, matplotlib TkAgg, ttkbootstrap (msgcat, images), tkinterdnd2 (SDL drops)
 L5  Mini-Tcl (later)          enough Tcl to `source` theme packages (sv-ttk, azure, ttkthemes) and simple `eval`s
 L6  Tools                     tk_scan (report card), tk_record (record real Tk), differential replay, conformance runner
```

**Loader options:** `python -m tk4k.run app.py` (no code change), `tk4k.compat.install()` (one line), or an environment switch
`TK4K_TKINTER=tk4k|real|auto` (`auto`: use real Tk when present, TK 4K when not). If the system has no tkinter package, a
bundled copy of CPython's tkinter (PSF licence, notices kept) is used.

**Core (C++) additions this needs:** absolute positioning and clip rectangles; multiple native windows (Toplevel); a draw-list
API for Canvas items; text measuring and font loading by family, size and weight; image textures that can be updated in place;
cursors; native file / colour / message dialogs (SDL3 has file dialogs and message boxes); a re-entrant event pump for
`update()`, `wait_window()`, `wait_variable()` and modal dialogs.

**Two display modes:** *Modern* (default): classic options such as `relief`, `bd` and default colours map onto the TK 4K theme,
and explicit colours are honoured. *Faithful*: Tk's own look (flat-ish rendering of reliefs, Tk default colours) for apps that
draw their own visuals.

## 5. Ecosystem: what comes for free, what needs an adapter

| Package | How it touches Tk | Plan |
|---|---|---|
| turtle, idlelib, tkinter.scrolledtext / simpledialog / messagebox | Pure Python over tkinter | Free with B (needs Canvas, Text, dialogs) |
| CustomTkinter | Pure tkinter, draws on Canvas; no raw Tcl | Free once Canvas is solid (milestone C3) |
| guizero, PySimpleGUI (tk port), appJar, easygui, Zelle graphics, Tkinter-Designer output | Pure tkinter | Free |
| pygubu (designer `.ui` files) | tkinter + some `tk.call`/`eval` | Mostly free; check its `eval`s |
| ttkbootstrap | ttk styles, `tk.call`, PIL images, `::msgcat` | ttk::style layer + small `msgcat` command + PIL adapter |
| **PIL.ImageTk** | C hook via `interpaddr()` | Adapter: replace `ImageTk.PhotoImage.paste` with "convert to RGBA, put into our photo image" |
| **matplotlib TkAgg** | C blit via `interpaddr()` | Adapter: replace the `_backend_tk.blit` helper with an RGBA copy into our photo image |
| sv-ttk, azure, ttkthemes | `.tcl` theme scripts | L5 mini-Tcl, or translate the best-known themes into TK 4K themes |
| tkinterdnd2, tkinterweb, tkcalendar | Native Tk extension packages / pure ttk | tkcalendar free; tkinterdnd2 via SDL drop events; tkinterweb unsupported |

## 6. Milestones (app-driven, from the recordings)

Building commands in "most popular first" order makes no app work until about 100 commands are done, because every app has a
tail of its own. Building **app by app**, always taking the app that needs the fewest new commands, gives a ladder
(`docs/research/compat/build-order.md`):

| Milestone | Target that must run unchanged | New Tk commands | Running total | Also needs | Rough effort (part-time) |
|---|---|---|---|---|---|
| **C0** Engine | The spike's script, drawn on screen; scanner report card CLI; conformance runner wired up | - | - | L1 + loader + bundled tkinter | 2-3 weekends |
| **C1** Canvas | canvas game, then turtle | 12, then 22 | 34 | Canvas items, tags, coords, bindings, `after` | 1-1.5 months |
| **C2** Plots and pictures | matplotlib-in-Tk, PIL picture viewer | 20 | 54 | photo images, PIL + matplotlib adapters, Scale, Checkbutton | 3-5 weekends |
| **C3** Classic apps | turtledemo, the data-entry form | 18 + 23 | 95 | Menu, PanedWindow, Listbox, basic Text, ttk Notebook / Combobox / Treeview / Progressbar, native dialogs | 2-3 months |
| **C4** CustomTkinter | CustomTkinter examples | 22 | 117 | Canvas tags / stacking, Entry details, fonts | 1 month |
| **C5** ttkbootstrap | ttkbootstrap gallery | 31 | ~150 | ttk::style element / layout / map, msgcat | 1-2 months |
| **C6** IDLE-class apps | IDLE starts and edits | 33 | ~180 | full Text widget (indices, marks, tags, `count`, `dlineinfo`), menus | 2-4 months |
| **C7** Polish | 80 % of CPython's 874 tkinter / ttk tests pass; report cards for public apps | - | - | L5 mini-Tcl for themes (optional) | ongoing |

Realistic totals: C0-C4 (most hobby tools, plots, CustomTkinter apps) in about **6-9 months part-time**; IDLE-class editors
**12-18 months**. Milestones are ordered so each one is useful on its own.

## 7. Testing strategy

1. **Conformance:** run CPython's tkinter and ttk tests against `tk4k.compat`; track the pass count per release
   (the tests that need real X11 behaviour get an expected-failure list).
2. **Differential replay:** record an app on real Tk with call *and* return values (extend `tk_record.py`), replay the same calls
   against TK 4K, compare answers (geometry answers within a tolerance).
3. **Report card:** `python -m tk4k.compat.scan app.py` says "N % of this app's tkinter features are supported, these M are not"
   before anyone runs anything (Pyroom's browser runner does something similar).
4. **Golden screenshots** of the recorded test apps in both display modes.

## 8. Risks

| Risk | Why it matters | Mitigation |
|---|---|---|
| Geometry fidelity | Apps assume Tk's exact pack / grid results and read `winfo` sizes | Implement Tk's published algorithms, not approximations; differential tests |
| Text widget | IDLE / Thonny / editors depend on indices, marks, tags, `count`, `dlineinfo` | Its own milestone (C6); consider basing it on an existing ImGui editor (ImGuiColorTextEdit is MIT) after checking its Unicode support |
| Fonts and metrics | Tk sizes fonts in points; layouts depend on text widths | Load real fonts by family through the core; map Tk's default fonts |
| Blocking calls | `messagebox`, `wait_window`, `update()` run nested loops | Re-entrant pump in the core; tests for nested modal loops |
| Threads | Many apps touch widgets from worker threads (8 % of files import threading) | Same rule as real `_tkinter`: hand calls to the UI thread and wait |
| C extensions | Anything using `interpaddr()` bypasses the engine | Per-package adapters; scanner flags unknown ones |
| Look | Some apps hard-code Tk colours or draw their own widgets | Faithful mode |
| Licence | Bundled CPython tkinter is PSF-licensed | Keep the PSF licence and a changes note in `THIRD_PARTY_NOTICES.md` |
| Scope creep | Tk is 30 years deep | App-driven milestones; publish report cards; say "unsupported" clearly |

## 9. Next steps

1. C0: move the spike into `src/tk4k/compat/` as a real engine skeleton (L1 + loader + bundled tkinter), behind
   `TK4K_TKINTER=tk4k`.
2. Wire CPython's tkinter tests into CI as an informational job (expect near-zero passes at first; the count is the progress bar).
3. Ship `tk_scan` as `python -m tk4k.compat.scan` with a readable report card, and run it over your own tkinter projects to
   add them to the ladder.
4. Core work for C1: absolute positioning, Canvas draw lists, a second window.
