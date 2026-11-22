# tk4k.port: design (0.2.0: restructure mode, placeholders, alerts and QR reports built; rename mode and AI pass not yet)

Translate tkinter apps into TK 4K apps, report honestly what it couldn't do, and always leave something that runs.
The evidence behind this design is in `docs/research/porting-tool/README.md`; the prototype is `scripts/spikes/tk4k_port_spike.py`.

## Use

```
python -m tk4k.port my_app.py                  # writes my_app_tk4k.py + my_app_tk4k.report.json, prints the grade
python -m tk4k.port my_app.py --mode rename    # class-based apps: keep pack/grid, swap to tk4k.compat widgets
python -m tk4k.port src/ --check               # grade a whole folder, change nothing
```
The original is never modified. Output is written only if it compiles. A GUI wrapper (drop a file, see the grade and the side-by-side screenshots) comes later.

## Pipeline

1. **Parse** with LibCST (lossless). Resolve names with `QualifiedNameProvider`.
2. **Classify** the file. A flat script, or `__main__`/`main()`, goes to *restructure*. Widget subclasses go to *rename*.
   A helper module with no window gets rewritten usages only.
3. **Apply rules.** These are data, one entry per widget family:
   target, option renames, value transforms, dropped options (noted as approximations) and usage rewrites.
4. **Layout.** In *restructure*, grid becomes `ui.Grid` and pack becomes nested Row/Column (the cavity algorithm, with end lists for
   BOTTOM/RIGHT), while place stays a TODO. In *rename*, layout calls are left alone (the `tk4k.compat` kernel runs them).
5. **Unsupported widgets** become **`ui.Placeholder` widgets** that keep the variable name and answer `.get()`; other unsupported calls become `ui.unsupported(...)`. Nothing is deleted or commented out. *(built, 0.2.0)*
6. **Report and alerts** *(built, 0.2.0)*: grade (`safe` / `review` / `unsafe` / `failed` / `skipped`), each item with its line, as text, JSON and log; a framed warning on stderr; a QR error report (`TK4K1-` string, or ErrCode `EC2-` if ErrCode is installed). At run time: log file, start-up toast, callback errors recorded, one exit summary.
7. **Optional AI pass** (off by default): send only the TODO lines with their context, show a diff, and apply nothing without a yes.

## What 0.2.0 built, and what is still open

Built: restructure mode (flat scripts), placeholders, `ui.unsupported`, logs, alerts, QR reports, launchers, 15 tests.
Open: *rename* mode (class-based apps, 59% of UI files in the corpus; needs the plan-v3 pack/grid kernel), `__main__`/`main()` wrapped windows (17%), the optional AI pass, a drop-a-file GUI, and every widget under "Next" below.

## Rule families (build order from the corpus)

| Done in spike | Next | Later |
|---|---|---|
| Tk, Frame, LabelFrame, Label, Button, Entry, Checkbutton, Scale, ttk.Progressbar, ttk.Separator, Vars, messagebox.show* | Text-lite, Canvas, Menu, Notebook | Listbox/Combobox, Radiobutton, Spinbox, PanedWindow, ttk.Style→Theme, ask*/file dialogs |

Each family ships with a pair of test apps (before and after) and a headless run in the Test Harness.

## Rules for the tool itself

- Cheap: parse-only, one core, about 0.4 s per file on this machine (270 files in 100 s). It prints a line per file so a big folder visibly progresses on a 7th-gen i3.
- Deterministic: same input, same output. No network unless the AI pass is switched on.
- Licences: Apache-2.0 code of our own. tk2ctk (GPL-3.0) is prior art to learn from, not to copy.

## TK 4K features it depends on

Label font size/weight · Row/Column align + end-pinning · integer Slider · modal dialog · SDL3 file dialogs ·
`tk4k.compat` pack/grid kernel (plan v3) for *rename* mode.
