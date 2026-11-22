# Research record: tk4k.classic (skin for real Tk) and tk4k-tk (bundled Tk)

*2026-11-20, for TK 4K 0.1.2. Plan: `docs/COMPAT_PLAN.md`. Numbers: `measurements.md`. Pictures: `shots/`. Raw: `metrics/`.*

## Question

After v1's plan (re-create Tk on TK 4K, 6-18 months), Matthew asked for something more efficient: hook Tk's awkward but
fundamental parts instead of re-implementing them. Then: "if we are just reskinning Tk, are we gaining anything?"

## What was tried

1. **Prior art** (web): `tkinter-embedded` on PyPI bundles Tcl/Tk 9 as a pip package, but only for CPython 3.13 on macOS and
   marked alpha. undroidwish runs Tk on SDL2 (X11 emulation with AGG/FreeType; Linux, Windows, macOS, BSDs, Haiku; Wayland
   supported). sdl2x11emulation (MIT) implements the X11 API on SDL for Tk.
2. **Size of real Tk** in python-build-standalone CPython 3.12.13: libtcl9.0.so 2.3 MB, libtcl9tk9.0.so 3.1 MB (X11 linked in;
   no system X libraries needed), script libraries about 3.4 MB, `_tkinter` 128 KB.
3. **The skin** (`src/tk4k/classic/`): option-database defaults for classic widgets, a `tk4k` ttk theme built at start-up from
   TK 4K's palette with rounded elements drawn as PNGs by a 40-line pure-Python writer, named fonts pointed at an installed family.
4. **Screenshots and measurements** of 9 programs, plain vs skinned, plus sv-ttk for comparison (`scripts/classic_shot.py`).
5. **Bundled Tk wheel** (`scripts/build_tk_wheel.py`): Tcl/Tk + `_tkinter` + tkinter + turtle, RUNPATH patched with patchelf;
   installed into Pythons that have no tkinter.

## Results

- The skin works on all 9 programs without changing them: a beginner tk.* app, a ttk form, matplotlib-in-Tk, PIL, a canvas
  game, turtle, IDLE, a CustomTkinter app and a ttkbootstrap app (the last two keep their own look, by design).
- Cost: +25-40 ms to first frame, +1-2 MB memory, idle CPU unchanged.
- `tk4k-tk` wheels: 3.6 MB each for CPython 3.12, 3.13, 3.14. Tested: 3.12 (Ubuntu's system Python, no tkinter) and 3.13 (a
  source-built Python, no tkinter): tkinter imports, apps run, the 8 skin tests pass. 3.14 built, not tested.
- sv-ttk (needs a code change) also restyles classic widgets, but on this Linux it fell back to a bitmap font.
- Tk idles as cheaply as TK 4K native and used less memory here (about 40 MB vs 117 MB): see `measurements.md`.

## Bugs found and fixed while doing this

| Bug | How it showed up | Fix |
|---|---|---|
| Skin start-up cost 0.5 s | first-frame time 0.57 s vs 0.06 s | rounded images from an exact distance formula (1 sample per pixel instead of 16): 10 images in 4 ms |
| `tkinter.Tcl()` crashed the skin | IDLE failed with `invalid command name "winfo"` | skip interpreters that have no Tk loaded |
| Second `Tk()` in one program stayed unskinned | a test failed: Python reused the id of a destroyed interpreter | mark the window object, not the id |
| Canvas backgrounds were darkened (the docs said they were not) | a test failed; screenshots had hidden it because every test app set its own canvas colour | read Tk's default canvas colour first and pin it |
| Faint check/radio outlines (dark), invisible classic slider (light) | screenshots | lighter outline colour, trough uses the border colour |

## Not tested (and why)

- **Tk 8.6** (what Linux Mint 22 ships): older python-build-standalone builds with Tk 8.6.12 crash inside Xlib/xcb in this
  sandbox *even without the skin*, so they could not be used. Check on a real Mint machine:
  `sudo apt install python3-tk && pip install pytest && python3 -m pytest tests/test_classic.py` (from the repo, after
  `pip install` of the tk4k wheel).
- Real hardware, real desktops (Cinnamon, KDE, GNOME on Wayland), HiDPI screens, the ROG Ally, Windows, macOS.
- Interaction beyond start-up (menus opened, dialogs shown).
- Only trusted code was run (CPython's IDLE, packages from PyPI, test apps written for this study); cloned example code was not.
