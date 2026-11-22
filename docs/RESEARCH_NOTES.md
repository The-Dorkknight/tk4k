# Research notes

*Written 2026-11-20 alongside TK 4K v0.1.0. Each claim says how it was checked.*

## Why Tk feels dated, and why people still use it

Checked: **from general knowledge, not re-verified in this session.**

- It ships with Python, so there is nothing to install on Windows and macOS, and the footprint is a few MB. That is the
  main reason it is everywhere.
- The classic widgets look like the 1990s; the themed set (`ttk`) helps, and add-ons such as CustomTkinter, ttkbootstrap and
  sv-ttk improve the look further.
- On Linux the Tk part is often a separate system package (for example `python3-tk`), and immutable distributions may not include
  it. This is the problem that started this project (Matthew's Bazzite experience; his Tk Anywhere app works around it).
- Styling and layout are workable but awkward: three geometry managers, string-typed options, separate classic and themed widgets.

## What already exists

| Project | What it is | How checked |
|---|---|---|
| Dear PyGui | Python GUI built on Dear ImGui with its own item/ID model, plots, node editor, themes | Web search this session: release notes show 2.x releases, with 2.1.1 described as a small maintenance release adding Python 3.14 support ([newreleases.io](https://newreleases.io/project/github/hoffstadt/DearPyGui/release/v2.1.1)); earlier notes talk about a new engine codenamed Pilot Light for Dear PyGui 2 and an earlier quiet period ([GitHub releases](https://www.github.com/hoffstadt/DearPyGui/releases)). So: alive, small team. |
| imgui-bundle | pip-installable Python (and C++) bindings for Dear ImGui plus many add-ons, with the Python API closely mirroring the C++ one | Web search this session ([PyPI](https://pypi.org/project/imgui-bundle/)). It exposes ImGui itself rather than a Tk-style retained widget tree; older release pages say its app runner defaults to GLFW + OpenGL3. |
| pyimgui | Older Cython bindings for Dear ImGui | Web search this session ([PyPI](https://pypi.org/project/imgui/)). |
| PySide6 / PyQt, wxPython, Kivy, Toga, FLTK bindings | Full toolkits | **From general knowledge.** Qt wheels are large (hundreds of MB installed); wxPython's Linux packaging is awkward; Kivy has its own look. Not re-measured. |

**Conclusion.** "Nobody has ever done an ImGui-based Python toolkit" is false: Dear PyGui and imgui-bundle exist and are good.
The gap TK 4K aims at is narrower: *a Tk-shaped retained API (Var, after, Row/Column/Grid), pip-only, tiny, ~0 % idle CPU,
software-rendering fallback, testable without a screen.* Whether that gap is worth filling is a call for users to make;
the first public release is the experiment.

## Dear PyGui's weak points, as discussed with Matthew (from general knowledge, not verified)

Needs a working graphics path; basic text editing and IME; no accessibility; not native-looking; redraws every frame by default;
small ecosystem; awkward complex layouts; platform quirks. TK 4K's answers: software fallback (built, tested), redraw only on
change (built, measured), native dialogs (M1), IME via SDL text input (untested), accessibility (M4, hard).

## What this session actually measured

All in one sandbox: Linux, 2 vCPU, Xvfb, Mesa software GL. See `docs/benchmarks.md` for the raw output.

- Steady-state idle: 0.2-0.5 % CPU, 2 frames in 4 seconds (the 2 frames come from the window being shown).
- Start-up to first frame: about 0.1 s (about 0.12 s pinned to one core).
- Install: wheel 1.69 MB; module 3.7 MB; font 24 KB.
- A moving progress bar costs 8-17 % of one core at 20 frames per second *in software rendering*; this is why animation is
  opt-in and only runs while the bar is visible. For comparison, redrawing at 60 frames per second all the time (what a
  typical immediate-mode loop does) measured 20 % (Mesa GLES) and 40.5 % (SDL software) of one core in the same sandbox.
- SDL's dummy driver polls (about 2 % CPU idle); real X11 blocks properly.
- Peak memory 117-121 MB under X11 (Mesa's software GL stack), 23 MB with the dummy driver.

## Things found while building (worth remembering)

- `nanobind_add_module(... STABLE_ABI)` silently built a normal (non-abi3) module until `Development.SABIModule` was added to
  `find_package(Python ...)`. The wheel was tagged `cp312-abi3` but contained a `cpython-313` file: it would have failed on 3.12.
  Caught by checking the file name inside the wheel. Verified fixed on Python 3.12 and 3.13.
- A single-line Dear ImGui text box drops focus the moment Enter is pressed, so "active and Enter pressed" never fires; use
  "active or just deactivated".
- Every wake-up asking for 2 frames made a 20 fps animation draw 40 fps; programmatic animation now asks for 1.
- Python's `-I` flag ignores `PYTHONPATH`, which is a trap when testing from a source tree.

## What would settle the open questions

A Windows PC and a Mac running the CI wheels; a real GPU box; a 7th-gen Core i3 running `scripts/benchmark.py`; a Wayland session;
someone using an input method editor; someone using a screen reader.

---

# Part 2: tkinter compatibility research (2026-11-20, for docs/COMPAT_PLAN.md)

Tools: `scripts/tk_scan.py` + `tk_scan_report.py` (static), `scripts/tk_record.py` + `tk_record_report.py` + `tk_record_plan.py`
(runtime), `scripts/spikes/fake_tkinter_spike.py` (feasibility). Data: `docs/research/compat/`.

## Prior art (web, this session)

- **Brython's tkinter port** (Pierre Quentel): a Python-level port for the browser; its README says some widgets (e.g. Text) were very
  difficult and blocking dialogs impossible in a browser, which is why it was not included in Brython.
- **Pyroom LaunchPad**: runs unmodified tkinter projects in the browser on Pyodide with its own "tkinter compatibility engine" and a
  checker that flags unsupported APIs before running. Internals are not published.
- **PySimpleGUI** has had tkinter, Qt, WxPython and web ports with the same API; its own docs describe the non-tkinter ports as less
  complete. Relevant lesson: a second backend for the same API is a long road.
- **modern_tk** (tmewett): a different idea (talks to a real Tcl/Tk over IPC), not a replacement.
- **No project was found that replaces `_tkinter` itself** with a non-Tk backend. Searched for pure-Python `_tkinter`
  replacements and Tk emulation; absence of results is not proof none exists.
- **matplotlib TkAgg** and **PIL.ImageTk** reach Tk's C API via `tk.interpaddr()` (`Tk_FindPhoto`, `Tk_PhotoPutBlock`): confirmed in
  their source as shown in search results and by the runtime logs (`mpl_blit_*`, `PyImagingPhoto`, `interpaddr` 6 calls).
- **Fedora** packages tkinter and turtle in `python3-tkinter` (its "Provides" list includes python3-tkinter and python3-turtle), so on
  Fedora-based Bazzite the Python side is missing too, not only Tcl/Tk.
- **ttkbootstrap** is the most-downloaded theme add-on (pepy.tech showed about 4.5 million total downloads in Sept 2026);
  CustomTkinter is also very widely used (exact counts not re-checked).
- **CPython** has 874 tkinter/ttk test methods (`Lib/test/test_tkinter`, `Lib/test/test_ttk`, checked out from GitHub main on
  2026-11-20) and `Modules/_tkinter.c` is 4,013 lines exposing about 30 tkapp methods.

## Findings that shaped the plan

1. **Apps vs libraries differ.** Library internals use far more of tkinter (and raw Tcl) than apps do. Plan app-first.
2. **Build app by app, not by popularity.** In popularity order no recorded app runs until ~100 commands exist; app by app, the first
   runs at 12 commands and each next app costs 18-33 more (`build-order.md`).
3. **Zero `eval` calls at runtime** in all recorded apps: the Tcl-language part can wait (themes are the exception).
4. **CustomTkinter is a Canvas client.** Canvas quality decides CustomTkinter support.
5. **Two C hooks** (PIL, matplotlib) need adapters whatever design is chosen.
6. **The spike worked**: CPython's tkinter runs unmodified on a Python `_tkinter` stand-in.

## Limits of this research

- The corpus is 13 open-source projects, chosen by hand; it leans towards libraries and IDEs. Matthew's own tkinter apps were not
  available here and should be scanned next.
- Runtime logs cover start-up plus 4 seconds without user interaction; real use adds commands (dialogs, menus, editing).
- Thonny only reached its first-run dialog in the recording window; it is excluded from runtime tables.
- Cloned example scripts were deliberately **not run** (untrusted code); the runtime set is CPython's own programs plus test apps
  written for this study in the most common shapes.
- Static counts are heuristics (method names are matched by name, not type); ambiguous names are reported separately.

---

# Part 3: the cheaper route (2026-11-20, for docs/COMPAT_PLAN.md v2)

Full record: `docs/research/classic-skin/README.md`; log: `docs/research/LOG.md`.

- **Prior art for reusing Tk instead of re-creating it:** tkinter-embedded (PyPI, 9.0.1.1, alpha: Tcl/Tk 9 bundled for tkinter;
  the only wheel listed is CPython 3.13 on macOS, 14.1 MB). undroidwish / AndroWish (Tk running on SDL2 through an X11
  emulation built on AGG and FreeType; most SDL2 platforms; Wayland supported). sdl2x11emulation (MIT, an X11 API on SDL meant
  for Tk). One participant in a 2023 discuss.python.org thread argued that a Python without tkinter is "broken", so nobody
  needs a pip-installable tkinter, which helps explain why there is almost no prior art for Linux.
- **Measured:** real Tcl/Tk is about 9 MB unpacked and a 3.6 MB wheel; a skinned Tk app costs +25-40 ms and +1-2 MB; Tk idles
  as cheaply as TK 4K native and used less memory in this sandbox (40 vs 117 MB).
- **Answer to "just a prettier Tk?":** yes, route A is; its value is no code change, classic widgets covered, real fonts,
  desktop dark mode, and Tk on Bazzite. Real upgrades come from translating apps to TK 4K (route B).
- **Untested:** Tk 8.6 (Mint's version), real desktops and hardware, cp314 wheel.

---

# Part 4: the hard parts (2026-11-21, for docs/COMPAT_PLAN.md v3)

Record: `docs/research/hard-parts/README.md`. Key numbers: Tk's layout managers + bindings + option database are ~6,850 lines of C
(port them exactly); Text, Canvas, ttk, Tk's behaviour scripts and the X11 layer are ~87,000 (do not port; rebuild the used subsets,
fall back for the rest). Cheap starting points found: IDLE's 307-line pure-Python Text model (PSF), the maintained goossens fork of
ImGuiColorTextEdit (MIT), Jim Tcl (BSD-2, 100-200 KB). No tkinter-to-other-toolkit converter exists.

# Part 5: the porting tool (2026-11-21, for docs/PORT_TOOL_DESIGN.md)

Record: `docs/research/porting-tool/README.md`. A LibCST prototype translates flat tkinter scripts into TK 4K apps with a
safe/review/unsafe grade. A real small app translated with no TODOs and ran. Over 270 corpus files, 59 % of UI-building files
are class-based and only 23 % are flat scripts, so the tool needs a second mode: rename onto `tk4k.compat` widgets that keep
pack/grid (tk2ctk's trick, made possible by plan v3's exact pack/grid port). Rules are hand-crafted once per widget family, never
per app. Unsupported widgets should become placeholders so the result always runs. Prior art: tk2ctk (GPL-3.0, idea only) and
tkupgrade (MIT). Google's migration studies support a rules-first, LLM-for-leftovers split.

# Part 6: nothing deleted, alerts and QR error reports (2026-11-21, 0.2.0)

Record: `docs/research/porting-tool/README.md` section 8. Commenting out what can't be translated breaks later lines and hides the
problem, so unsupported widgets become `ui.Placeholder` and other calls `ui.unsupported()` (null object); both go to the log, a
start-up toast, an exit summary and a QR error report (`TK4K1-` base32+zlib JSON, about 300 characters, QR version 11; or an ErrCode
`EC2-` string when ErrCode is installed). ErrCode is PolyForm Noncommercial, TK 4K is Apache-2.0: optional, never bundled.
Corpus re-run: 265 files, 0 failed; the 27 flat scripts all produce compilable output (not executed).
