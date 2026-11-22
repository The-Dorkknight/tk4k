# tk4k.classic measurements

Linux sandbox, 2 vCPU, Xvfb at 96 dpi, real Tk 9.0 (python-build-standalone CPython 3.12.13). Timeline per run: window up,
1.2 s settle, 3 s measured, screenshot. 'idle CPU' is the app's own process over those 3 s; classic_form (100 ms progress
timer), canvas_game (60 fps) and turtle_spiral are animating, so their numbers are not idle. First-frame times include
Python start-up; matplotlib's very first run builds its font cache (seconds) and is not comparable.

| app | plain: first frame / CPU / peak RSS | tk4k.classic dark: first frame / CPU / peak RSS |
|---|---|---|
| classic_widgets | 0.06 s / 0.24 % / 40 MB | 0.10 s / 0.28 % / 42 MB |
| classic_form | 0.06 s / 0.56 % / 41 MB | 0.09 s / 0.60 % / 43 MB |
| matplotlib_embed | 0.42 s / 0.29 % / 90 MB | 0.46 s / 0.46 % / 90 MB |
| canvas_game | 0.07 s / 1.37 % / 40 MB | 0.08 s / 1.50 % / 41 MB |
| pil_imagetk | 0.09 s / 0.31 % / 42 MB | 0.09 s / 0.40 % / 44 MB |
| ctk_app | 0.15 s / 0.89 % / 44 MB | 0.17 s / 0.66 % / 46 MB |
| ttkb_app | 0.16 s / 0.39 % / 62 MB | 0.17 s / 0.30 % / 63 MB |
| turtle_spiral | 0.08 s / 1.20 % / 43 MB | 0.12 s / 1.49 % / 44 MB |
| idle | 0.30 s / 0.41 % / 51 MB | 0.32 s / 0.40 % / 52 MB |

## Same apps on a Python with no tkinter, via the bundled-Tk wheel (tk4k-tk, 3.6 MB)

| app | first frame / CPU / peak RSS |
|---|---|
| classic_widgets | 0.09 s / 0.33 % / 40 MB |
| classic_form | 0.10 s / 0.69 % / 41 MB |
| turtle_spiral | 0.15 s / 1.18 % / 42 MB |

## For comparison: TK 4K native (from docs/benchmarks.md, same sandbox)

Idle window: 0.10 s to first frame, 0.20-0.34 % CPU, 117-119 MB peak RSS under X11 (Mesa software GL loaded by SDL;
23 MB with SDL's dummy driver). An always-redrawing 60 fps ImGui loop: 20-40 % CPU.
