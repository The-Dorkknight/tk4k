> Superseded 2026-11-21 by docs/COMPAT_PLAN.md v3 (modular backbone). Kept for the record; tk4k.classic from this plan stays as the fallback module.

# TK 4K and existing tkinter apps: plan v2

*2026-11-20. Replaces v1 (`docs/research/compat/COMPAT_PLAN_v1_engine.md`), which planned to re-create Tk's behaviour on
TK 4K's renderer. Evidence: `docs/research/classic-skin/` (this plan) and `docs/research/compat/` (v1 research).*

**Targets.** Linux Mint is the main Linux (most hobbyists). Bazzite (immutable, Fedora-based) is an edge case.
Windows and macOS follow once CI builds exist.

## 1. The routes, cheapest first

| Route | What it is | Status | Cost |
|---|---|---|---|
| **A. Bridge: `tk4k.classic`** | Real Tk runs the app unchanged; a skin gives it TK 4K's look through Tk's own option database and a generated ttk theme | **Built (0.1.2)**, tested on Tk 9.0 | done; polish in weekends |
| **A+. Bundled Tk: `tk4k-tk` wheel** | Real Tcl/Tk 9 + tkinter in a 3.6 MB pip wheel, for Pythons that have no tkinter (Bazzite) | **Spike built** for CPython 3.12 / 3.13 / 3.14 (Linux x86-64) | CI per Python version and OS |
| **B. Upgrade: `tk4k.port`** | A source translator: rewrites common tkinter code into TK 4K code, leaves clear TODOs for the rest | Planned | weeks, after TK 4K has M1-M2 widgets |
| C. Tk on SDL | Keep Tk's code, replace its X11 layer with SDL (prior art: undroidwish, sdl2x11emulation) | Research only | months of C |
| D. Engine (v1 plan) | Re-implement Tk's behaviour on TK 4K | Shelved | 6-18 months |

## 2. "If we just reskin Tk, are we gaining anything? Isn't it just a prettier Tk?"

**Yes, route A is a prettier Tk, on purpose.** It is a cheap bridge, not the point of TK 4K. Measured honestly:

What A gains:
- **No code change.** `python -m tk4k.classic oldapp.py`. sv-ttk and ttkbootstrap give a nicer look too, but only if you edit
  the app to call them.
- **Classic `tk.*` widgets are covered** (option database), and explicit colours the app chose still win.
- **Fonts that exist.** It picks an installed family (Inter, Ubuntu, Noto Sans...). sv-ttk on this Linux fell back to a bitmap
  font, because its preferred fonts are not installed.
- **Dark or light from the desktop** (Mint/Cinnamon and GNOME via gsettings, macOS, Windows), or `TK4K_THEME=dark|light`.
- **On Bazzite: Tk at all**, as a 3.6 MB pip wheel in a venv, no sudo, no layering.
- **Cost:** +25-40 ms start-up, +1-2 MB memory, idle CPU unchanged (`docs/research/classic-skin/measurements.md`).

What A does **not** give (the reasons TK 4K exists):
- Native Wayland windows: Tk on Linux is X11, so it runs through XWayland on Bazzite/GNOME.
- GPU rendering and smooth animation, touch and controller input, rounded-everything modern widgets, runtime theme switching,
  a screen-less test harness.
- On Mint, the install problem barely exists (`sudo apt install python3-tk`), so there A is only a skin.

**An uncomfortable measurement:** in this sandbox an idle Tk app used about 40 MB, while TK 4K native used 117-119 MB under
X11 (mostly Mesa's software OpenGL that SDL loads; 23 MB without a window system). Tk idles just as cheaply as TK 4K. TK 4K
cannot claim to be "lighter than Tk" until that memory is fixed (open item in `docs/DESIGN.md`) and measured on real hardware.

**So the plan:** A + A+ give old apps a decent look and make them run on Bazzite, today, cheaply. **B is how old apps really get
upgraded**: it turns them into TK 4K apps, which is where the new behaviour (Wayland, GPU, touch, tests) comes from.

## 3. What each user does

| Situation | Steps |
|---|---|
| Mint (main): run an old app with the new look | `sudo apt install python3-tk` once, `pip install tk4k`, then `python3 -m tk4k.classic app.py` |
| Bazzite (edge) / any Python without tkinter | in a venv: `pip install tk4k_tk-…-cp3XX….whl tk4k-….whl`, then `python -m tk4k.classic app.py` |
| A developer who wants the look permanently | add `import tk4k.classic; tk4k.classic.install()` before creating the window |
| Switch it off / pick a mode | `TK4K_CLASSIC=0`, `TK4K_THEME=dark` or `light`, `TK4K_ACCENT=#ff8800` |

## 4. Route B: `tk4k.port` (the real upgrade)

A source-to-source translator (Python's own `ast` module; no runtime magic):
1. **Scan** with `scripts/tk_scan.py`: which tkinter features does the app use? (Already built.)
2. **Translate the common subset**: `Tk` → `Window`, `Label/Button/Entry/Checkbutton/Scale/Progressbar` → TK 4K widgets,
   `StringVar/IntVar/BooleanVar` → `Var`, `after` → `after`, `pack/grid` → `Row/Column/Grid` (the layout part needs care),
   `command=` → `on_click=`, `messagebox` → TK 4K dialogs (M1).
3. **Leave a TODO comment** for everything else, with a link to the matching TK 4K feature (or "not available yet").
4. **Report** what changed and what was left.

The v1 research says the 100 most-used classes, methods and modules fully cover about 64 % of app files, 150 cover 86 %.
B becomes worthwhile once TK 4K has the matching widgets (roadmap M1-M2: combobox, radio, menus, dialogs, tabs, lists, tables,
canvas). Start: `Tk/Label/Button/Entry/Checkbutton/Scale/StringVar/after/pack` (most hobby tools).

## 5. Work list

| # | Item | Size |
|---|---|---|
| 1 | Test `tk4k.classic` on **Tk 8.6 on your Mint laptop** (could not be tested here, see the research notes) | 10 minutes |
| 2 | Test the `tk4k-tk` cp313/cp314 wheel on **the ROG Ally (Bazzite)** | 10 minutes |
| 3 | CI: build `tk4k-tk` wheels per Python version (Linux first; Windows and macOS already ship Tk with python.org Python) | 1-2 weekends |
| 4 | Skin polish: rounded Combobox/Spinbox fields, Treeview stripes, classic Scrollbar look, HiDPI check on a real screen | weekends |
| 5 | Messagebox / filedialog look (Tk's own dialogs on Linux are dated; option: use the desktop's portal or zenity when present) | 1 weekend |
| 6 | Route B prototype for the starter subset, after TK 4K M1 | 2-3 weekends |
| 7 | Fix TK 4K native memory (avoid loading GL when the software renderer is used) so it really is lighter | 1 weekend + measurement |

## 6. Risks

- **Tk 8.6 differences** (Mint ships 8.6): untested; ttk element images and PNG photos exist in 8.6, so it should work.
- **Apps that style themselves** (CustomTkinter, ttkbootstrap, IDLE's editor colours) keep their own look; by design.
- **Licences:** `tk4k-tk` redistributes Tcl/Tk (Tcl/Tk licence, BSD-style) and CPython's tkinter and turtle (PSF licence, one
  marked 6-line change). Both allow it with the notices kept, which the wheel does.
- **python-build-standalone binaries** are the source of `tk4k-tk`'s Tcl/Tk; a CI job should build from source or pin and check
  hashes before a public release.
