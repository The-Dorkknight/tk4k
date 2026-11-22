# Corpus used for the tkinter compatibility research

Fetched 2026-11-20 as shallow clones of each project's default branch on GitHub (commit hashes were not kept;
re-running the scan later will give slightly different numbers). Only *read* by the static scanner; none of this
code was run.

| Project (GitHub) | Used as | tkinter files found |
|---|---|---|
| Dvlv/Tkinter-By-Example | apps (book of complete small apps) | 25 |
| thonny/thonny (`thonny/` package) | apps (a full IDE) | 64 |
| CPython 3.12 `idlelib` (IDLE, tests removed) | apps (a full IDE) | 54 |
| CPython 3.12 `turtledemo` | apps (demos) | 20 |
| TomSchimansky/CustomTkinter `examples/` | apps | 5 |
| israel-dryer/ttkbootstrap `gallery/` and `examples/` | apps | 14 + 10 |
| TomSchimansky/TkinterMapView `examples/` | apps | 8 |
| pmgagne/tkinterdnd2 `demos/` | apps | 4 |
| ParthJadhav/Tkinter-Designer (generated-code template) | apps | 1 |
| CustomTkinter, ttkbootstrap, guizero, pygubu, ttkthemes, TkinterMapView, tkinterdnd2 library code; CPython `turtle.py` | libraries | 277 |
| PySimpleGUI/PySimpleGUI, rdbende/Sun-Valley-ttk-theme | only in the "all" scan (little tkinter in the repo itself) | 2 + 2 |

Runtime recordings (`runtime-logs/`) were made with real Tk 9.0 (CPython 3.12.13 from python-build-standalone,
installed with `uv`) under Xvfb. For safety, only trusted code was run: CPython's own IDLE and turtledemo, Thonny and
packages installed from PyPI, and the small test apps in `recorded-apps/` written for this study in the most common
real-world shapes (data-entry form, canvas game, picture viewer, matplotlib-in-Tk, CustomTkinter, ttkbootstrap, turtle).
Each run lasted 4 seconds from start-up (Thonny 8 s, and it only reached its first-run dialog, so it is excluded from
the tables). Interaction after start-up will add more commands than these logs show.
