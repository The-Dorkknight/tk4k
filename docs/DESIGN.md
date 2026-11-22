# TK 4K design

*Project started 2026-11-20 15:39. Written alongside v0.1.0.*

## 1. Goal and non-goals

**Goal.** Keep what makes Tk good (a widget tree you build in a few lines, shared variables, `after()`, small
and everywhere) and remove what makes it painful today: a dated look, awkward styling, and a dependency on
system packages that immutable Linux distros do not ship.

**Hard targets** (checked by `scripts/benchmark.py` and the tests):

| Target | Why | Status in v0.1.0 |
|---|---|---|
| Wheel under about 8 MB, no runtime dependencies | small zips, one-step install | 1.7 MB, none |
| Idle CPU about 0 %, no frames drawn when idle | battery, old CPUs | 0.2-0.3 % measured, 2 frames in 4 s |
| Works with no GPU | old/odd machines, VMs | software renderer fallback, tested |
| `pip install` with no system packages | Bazzite and friends | yes (Linux wheel tested in a clean venv) |
| Runs on a 7th-gen Core i3 | project standard | **not measured on one**; sandbox only |

**Non-goals for now:** exact tkinter compatibility, a rich-text widget, web views, 3D.

## 2. Architecture

```
  your Python code                      src/tk4k (pure Python)                core/core.cpp (C++17)
  ----------------                      ----------------------                ---------------------
  with ui.Window():          ->   Window / Row / Column / Grid        ->   SDL3 window + SDL_Renderer
      ui.Button(...)              Label Button Entry Checkbox               (GPU if there is one, else software)
  win.run()                       Slider Progress   (retained tree)          Dear ImGui draws the widgets
                                  Var, timers, post(), toasts                 pump(): SDL_WaitEventTimeout
                                  Theme                                        -> frame only when needed
```

- **Retained tree, immediate drawing.** Python owns a tree of widget objects (you can read and change any of them at
  any time). Each frame the core calls one Python function that walks the tree and calls thin primitives
  (`button`, `input_text`, ...) which draw with Dear ImGui. This is why the API can feel like Tk while the pixels
  come from a modern renderer.
- **The core is small on purpose** (`core.cpp`, about 500 lines): lifecycle, event loop, theme, fonts, widget primitives,
  and test hooks. Policy (layout rules, callbacks, timers) lives in Python where it is easy to change.
- **One module, many Pythons.** nanobind with the stable ABI: one `abi3` wheel covers Python 3.12+; CI builds normal
  wheels for 3.9-3.11.

## 3. The event loop (the part that makes idle cheap)

`Window.run()` repeats:

1. Work out how long it may sleep: until the next timer or animation step, or forever if nothing is scheduled.
2. `core.pump(draw, timeout)`: if nothing is pending, release the Python GIL and sleep in `SDL_WaitEventTimeout`
   (this is a real OS wait: 0 % CPU). Then read all events. Input events request **2 frames** (the second lets hover and
   focus states settle); `wake()` from Python requests 2 frames; animation uses `wake(1)`.
3. Draw the requested frames, then return.
4. Run, *outside* any drawing: posted calls, due timers, widget callbacks.

Consequences: no polling anywhere; a worker thread can call `win.post(fn)` or `Var.set()` and the loop wakes at once;
Dear ImGui's text-caret blink is switched off because a blinking caret would force redraws while typing.

## 4. Decisions

| # | Decision | Why | Cost / trade-off |
|---|---|---|---|
| D1 | Own thin core on SDL3 + Dear ImGui (not a fork of Dear PyGui, not a call-compatible Tk clone) | DPG is a finished product with its own model; a Tk clone drags in decades of quirks. A thin core keeps ownership small | We write every widget we want |
| D2 | `SDL_Renderer` + ImGui's SDL renderer backend, not OpenGL directly | One code path gives GPU when present and a software renderer when not; no OpenGL requirement | Less raw speed than hand-tuned GL; fine for UI |
| D3 | Retained Python tree | Tk-like feel; easy to inspect/test; callbacks can change the tree safely | A little Python work per frame (only when a frame is drawn) |
| D4 | Callbacks are queued and run after the frame | Prevents "tree changed during drawing" bugs; makes errors catchable | One-frame delay before a click's effect is visible (2 frames settle anyway) |
| D5 | Apache-2.0 | Matthew's aim: give it to the community and get credit. Apache keeps `NOTICE` (credit) attached when redistributed | Not "noncommercial"; deliberate |
| D6 | SDL downloaded by CMake at build time, not vendored | SDL source is about 55 MB; the zip stays small | Offline builds need `TK4K_SDL_DIR` |
| D7 | Bundle Inter Regular (Latin subset, 24 KB) | A modern look with no system fonts | Other scripts (CJK, Arabic...) need a fallback font: not done |
| D8 | Caret blink off | Zero idle redraws | Solid caret; configurable later |
| D9 | Theme = one dataclass of 12 colours + shape numbers | Restyle an app by changing a few numbers; matches "Tk styling is awkward" | No per-widget style overrides yet |
| D10 | Test hooks in the core (fake mouse/keys/text, screenshot) | Everything is testable on a headless machine | Fake input skips real OS input paths (IME etc.) |

## 5. What is in v0.1.0 (milestone M0)

Window, Row, Column, Grid, Label (text or `Var`, dim, wrapped), Button (primary style), Entry (hint, password, read-only,
`on_change`, `on_submit`), Checkbox, Slider, Progress (value or "busy"), Separator, Spacer, `Var` + `trace`,
`after`/`after_idle`/`after_cancel`, `post`, `toast`, `visible`/`enabled` on every widget, dark/light/auto/custom themes,
the test `Harness`, the demo gallery, three launchers.

## 6. Roadmap

| Milestone | Contents | Honest size |
|---|---|---|
| **M1** | Combobox, Radio, menus, native file/folder dialogs and message boxes (SDL3 has these), tooltips, grid spans, per-widget style overrides, release wheels for Windows and macOS from CI | 3-6 weekends |
| **M2** | Notebook (tabs), Listbox, Table, Splitter panes, basic Canvas (lines, shapes, text, images), keyboard navigation polish, controller/touch navigation for handhelds | 2-3 months part-time |
| **M3** | Docs site, example gallery, a real app ported (e.g. Tk Anywhere or ChargeGlance) as proof | 2-4 weekends |
| **M4** | Multi-line Text widget, screen-reader support (AccessKit), optional `tkinter` compatibility shim, extra fonts | 3-6 months part-time |

## 7. Risks and open items

1. **Untested platforms:** Windows, macOS and Wayland were not available. HiDPI handling follows SDL/ImGui's documented approach
   but is unverified. The CI workflow has never run.
2. **Memory:** 117-121 MB peak in the X11 sandbox, mostly Mesa's software GL stack loaded by SDL at start-up (55 MB of `libLLVM`),
   against 23 MB with SDL's dummy driver. Investigate SDL hints / build options to avoid loading GL when the software
   renderer is requested.
3. **7th-gen i3 not measured.** Single-core pinning in the sandbox is only a rough proxy.
4. **Text input:** IME and dead-key input are SDL's; untested. An `Entry` whose `Var` is changed by code while focused may not
   update on screen until focus leaves.
5. **Accessibility:** none today. This will limit adoption in some places; it is M4 work, and hard.
6. **SDL's dummy driver polls** instead of blocking (about 2 % CPU while idle in tests); real windowing backends block.
7. **`OFL.txt`** in the font folder came from a Debian copyright file; replace with upstream before 1.0.
8. **Maintenance load** for one volunteer is the main risk. Mitigation: keep the core tiny, keep the API small, keep the tests honest.

## 8. Test strategy

- 22 tests: unit-style tests through the `Harness` (clicks, typing, layout geometry, themes, errors, timers, threads) and
  child-process tests of the real `run()` loop (idle frames and CPU, busy bar stops redrawing when hidden, worker thread).
- The same suite runs against the **installed wheel** in a clean virtual environment, on Python 3.12 and 3.13.
- The Linux launcher is tested end to end under Xvfb (creates its venv, installs the wheel, opens the demo, closes itself).
- Manual checks still needed: a real GPU, Windows, macOS, a 7th-gen Core i3, Wayland, high-DPI, IME.
