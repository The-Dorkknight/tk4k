# Research record: the hard parts, and cheap ways to get them

*2026-11-21, for plan v3 (`docs/COMPAT_PLAN.md`).*

## Question
Matthew: a clean, mostly bug-free modern backbone that runs legacy tkinter apps, modular so odd parts are attached per program and
built only when needed. "I don't believe you commented on porting the parts which are too difficult." Find other cheap ways.

## Measured
- `tk-source-sizes.md`: Tk's subsystems in lines of code (Tk commit 679f101). Layout managers 3,301; bindings 2,866; option
  database 682; Text 15,380; Canvas 13,153; ttk 19,670; Tk's Tcl behaviour scripts 22,042; X11 layer 17,190.
- `text-canvas-usage.md`: which Text and Canvas methods appear in the 2026-11-20 corpus (31 + 20 files; small sample).

## Found (web, 2026-11-21)
- **ImGuiColorTextEdit**: original by Balázs Jákó (MIT) is unmaintained; Dear ImGui's own list of extensions names goossens's
  fork (2024-2026) as the maintained one, and pthom's Dear ImGui Bundle uses it. A code editor (syntax colouring, undo/redo,
  UTF-8), not a rich-text widget, so a base for editors rather than for every Text use.
- **IDLE's mock Text** (`Lib/idlelib/idle_test/mock_tk.py`, CPython main): 307 lines, pure Python, models a Text as a list of lines
  with Tk-style indices, insert/get/delete/compare, marks; ASCII-only by its own docstring.
- **Jim Tcl**: small Tcl (100-200 KB), BSD-2-clause, passes over 3,000 unit tests, "many Tcl programs run unmodified".
- **Embedding**: Tk's `Tk(use=...)` and frames with `container=True` embed foreign windows (documented in Python's tkinter docs; on
  some platforms only into Tk containers); the reverse (SDL drawing into a Tk frame via `SDL_WINDOWID` / `SDL_CreateWindowFrom`) is a
  long-standing pygame trick. Works on X11 and Windows; nothing for Wayland or macOS.
- **Tk in the browser**: wacl puts Tcl (not Tk) in WebAssembly; a CPython developer noted Tk does not build for WASM without a port to
  WebGL or SDL2. CloudTk shows unmodified Tk apps in a browser by remote display.
- **Converters**: no tkinter-to-other-toolkit converter found; QtPyConvert converts between Qt bindings only. Tk binding layers in
  Rust (tk, rstk, afrish) wrap a real Tk; none re-implements pack/grid.

## Conclusions
Port the small algorithmic parts exactly; rebuild the used subsets of Text and Canvas as optional modules on existing pieces; map
ttk styles; keep real Tk (tk4k.classic) as the safety net; port individual unusual apps instead of growing the toolkit.

## Limits
Small Text/Canvas sample; the scanner cannot count `insert`/`get`/`index`/`count`; effort figures are estimates for one part-time
developer, not measurements; nothing in plan v3 is built yet except the fallback (0.1.2).
