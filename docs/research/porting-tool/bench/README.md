# What the tkinter -> TK 4K translator costs

Measured 2026-11-22 in the build container (2 vCPU, Xvfb, software renderer, Python 3.12, Tk 8.6).
Not measured on a real 7th-gen Core i3; the one-core run below (`taskset -c 0`) is the nearest stand-in.
Re-run: `xvfb-run -a python bench.py [corpus_dir]` (add `taskset -c 0` for one core). Raw output: `bench_result_*.txt`.

## 1. Translating (once, when you port)

| | Result |
|---|---|
| Our 33 test programs (45-70 lines each) | median 30 ms per file, slowest 86-101 ms |
| Whole corpus, 1,541 files incl. libraries | 199 s total, about 0.13 s per file; 27k-line PySimpleGUI.py took 20 s (grows with length) |
| Peak Python memory while porting one file | 0.9-2.0 MB (5 largest test programs) |
| Porter process peak RSS | 37 MB (mostly LibCST) |
| Output size | 15 % more lines than the input (header comments; code itself about the same) |
| One core instead of two | no real change (median 28 ms): the porter is single-threaded |

## 2. Running: the same app three ways

Three apps (log viewer with coloured tags, listbox with row colour, canvas drag-and-drop), each run as the
original tkinter program, as the porter's output file, and as a hand-written TK 4K program. Separate process each.

| | tkinter (Tk 8.6) | TK 4K, ported | TK 4K, hand-written | Porter's overhead |
|---|---|---|---|---|
| Start-up to first frame | 0.04-0.08 s | 0.03-0.04 s | 0.03-0.04 s | none measurable |
| Peak RSS | 37 MB | 115 MB | 115 MB | +0.3-0.6 MB |
| CPU per forced frame | ~0.1 ms * | 5.8-6.4 ms | 5.4-5.7 ms | +0.4-0.7 ms (+7-12 %) |
| CPU while idle | ~0 % | ~1 % ** | ~1 % ** | none |
| Translating at launch instead (`ported_at_launch`) | | +0.2-0.26 s start-up, +11 MB | | avoid: port once, ship the output |

\* tkinter redraws only what changed; TK 4K redraws the whole window, here with the CPU software renderer
(a GPU renderer would take most of that 5-6 ms off the CPU). Frames are only drawn when something happens.
\*\* Both sleep when idle; the ~1 % is the three frames the benchmark's own timer causes.

**Answer:** the translator adds almost nothing at run time: half a megabyte and about 10 % per frame, from the
runtime pack/grid layout and the tkinter-compatible methods. The real cost is TK 4K itself versus Tk:
about 78 MB more memory (SDL, renderer, Dear ImGui, font atlas) and a full-window redraw on every change.

## 3. Porting a whole folder (0.5.1)

Corpus: 613 files that mention tkinter, one process for the whole run.

| | Time |
|---|---|
| Before 0.5.1, in-process | 132 s |
| 0.5.1, one supervised worker, pinned to one core | 118 s (supervision itself costs ~1.5 %; the fast skip saves ~14 s) |
| 0.5.1, `--jobs 2` (without the fast skip) | 66 s |

All 613 reports and translated files are identical across these runs (paths and time stamps aside).
