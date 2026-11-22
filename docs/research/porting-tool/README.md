# Research record: a tkinter → TK 4K porting tool

**Update (0.2.0, same day): the prototype was built into the package as `tk4k.port`. Section 8 describes what changed: placeholders instead of deleted lines, logging and alerts, and QR error reports. Sections 1-7 are the research and prototype record; the prototype's file (`scripts/spikes/tk4k_port_spike.py`) is now `src/tk4k/port/engine.py`.**

2026-11-21. Question from Matthew: *"Could a porting app be built, or would each plugin need to be handcrafted?"*
Short answer, now backed by a working prototype and a corpus measurement: **build the tool, but hand-craft its rules once per
widget family.** The tool is generic (parse, resolve names, apply rules, report); the rules are small, hand-written and testable.
Neither the tool nor the rules need to be written per app.

Everything here was measured in this session unless it says otherwise. Nothing from the prior-art repos was run (they were read only).

## 1. Prior art

| Project | Licence | What it does | What we take from it |
|---|---|---|---|
| Donny-GUI *tkinter-to-customtkinter-converter* (tk2ctk), 2026 | GPL-3.0 | LibCST rewriter, tkinter → CustomTkinter; mapping tables; leaves `# TODO tk2ctk:` markers; grades each file safe / review / unsafe; writes a JSON report | The *shape* (markers, grades, report). **No code copied**: GPL can't go into an Apache-2.0 project. |
| rdbende *tkupgrade*, 2023 | MIT | `ast` + the `refactor` library, tkinter → Tukaan; unfinished | Confirms the idea is wanted; `ast` loses comments, so not our base. |
| QtPyConvert | MIT | Converts between Qt bindings (PyQt4/5, PySide) | Shows rule-table migrators work when the two APIs are close. Not tkinter. |
| Anything else converting tkinter to another toolkit | – | None found | – |

Why tk2ctk gets away with being simple: CustomTkinter keeps `pack`/`grid`, so it renames widgets and never touches layout.
TK 4K has no `pack`, so a TK 4K translator has to *restructure* layout. That's the hard bit (section 4).

## 2. Building blocks

- **LibCST** (MIT). A lossless concrete syntax tree, so comments and formatting of untouched code survive.
  `QualifiedNameProvider` resolves `tk.Button`, `tkinter.Button` and `from tkinter import *` to the same name;
  `PositionProvider` gives line numbers for the report. Gotcha found: in current LibCST,
  `resolve()` returns lazy values that must be *called* first (`"LazyValue is not iterable"`).
- **Rules as data.** One dict entry per widget: target class, option renames (`command→on_click`, `from_→lo`,
  `textvariable→var`), value transforms (`Progressbar value / maximum`), options dropped with an "approx" note.
- **LLMs for the leftovers.** Google's internal migration study (arXiv 2504.09691) covers 39 migrations and 595 changes:
  74.45 % of code changes and 69.46 % of edits were LLM-generated, and developers estimated about 50 % time saved.
  A second Google write-up reports up to 89 % in some cases.
  In both, deterministic tooling finds and checks the work and the model fills the gaps. That's the split we want:
  the rule engine does the common 80 %, and the TODO markers are good prompts for an optional AI pass.

## 3. The prototype (became `src/tk4k/port/engine.py` in 0.2.0)

About 600 lines. Scope on purpose: UIs built in straight-line module-level code; the widgets TK 4K 0.1.x has; pack and grid.

Pipeline: **analyse** (find widgets, parents, chained `.pack()`/`.grid()`, title/geometry, column weights) →
**build a tree** → **emit** `with ui.Window(...)` / `ui.Grid` / `ui.Row` / `ui.Column` → **rewrite usages** → **report**.

Usage rewrites that work:

| tkinter | TK 4K |
|---|---|
| `entry.get()` / `delete(0, END)` / `insert(0, x)` | `entry.text` / `entry.text = ""` / `entry.text = x` |
| `scale.get()` / `.set(v)` | `.value` |
| `label.config(text=…)`, `w["state"]=…` | attribute assignment |
| `bar["value"] = 70` (maximum 100) | `bar.value = (70) / 100` |
| `messagebox.showinfo/showwarning/showerror` | `root.toast(msg)` (approximation) |
| `messagebox.ask*`, file dialogs | TODO (needs a modal dialog in TK 4K) |
| `root.mainloop()` / `root.destroy()` | `root.run()` / `root.quit()` |
| `StringVar(value=…)` etc. | `ui.Var(…)` |

### Results on two hand-written test apps

- **unit_converter.py** (grid form, pack button bar, vars, `after`, `messagebox.showerror`, `ttk.Progressbar`):
  **grade review**, 17 items translated, 5 approximations, **0 TODO**.
  The translated app runs in TK 4K unchanged. A scripted test typed 42195 and clicked Convert, giving
  "42.20 km / 4219500.00 cm" and a full bar. Typing "abc" then gave the toast "Please type a number".
  ![original Tk, Tk + skin, translated](img/uc_compare.png)
- **classic_widgets.py** (tip calculator using Spinbox, Radiobutton, Listbox, Scrollbar, Menu): **grade unsafe**,
  20 items translated, 7 approximations, 25 TODO lines. Every TODO is a widget TK 4K doesn't have yet.

Both originals, the translations and the JSON reports are in `examples/`.

### Bugs found while building it

1. LibCST lazy values (above).
2. Function definitions were moved below the UI block. Fixed: only simple statements that touch widgets move.
3. Unsupported widgets created anonymously (`tk.Radiobutton(...).pack()`) were left in place and crashed with a NameError.
   Fixed with a catch-all: any line still resolving to tkinter becomes a TODO.
4. That catch-all then also caught `messagebox.showerror`, because the bare module name `messagebox` resolves to tkinter.
   Fixed by ignoring the module name when the call is one the rules handle.
5. **Design flaw in the spike (fixed in 0.2.0, section 8):** turning a line into a TODO can delete a variable that later lines need
   (`each = total / people.get()`). Recommended fix: emit a **placeholder widget** (a labelled box saying
   "Spinbox: not in TK 4K yet" with a `.get()` that returns the original default), so the app still runs and shows its gaps.

## 4. Layout: the part that needs real thought

- **grid** maps almost 1:1 onto `ui.Grid(columns, weights)`, with Spacers for empty cells. Spans and `sticky` are approximate.
- **pack** is Tk's "cavity" algorithm: each widget takes a strip off one side of the space left over.
  A run of same-side widgets becomes one Row or Column, and a change of side starts a nested one. `side=BOTTOM/RIGHT` widgets
  go into an "end" list, which needs end-pinning in TK 4K's Row/Column (missing today, so marked approximate).
  `expand/fill` map onto grow weights.
- **place** has no translation; it stays a TODO, or would need an absolute-position container.
- Candidate engine if TK 4K's own layout grows: **Clay** (zlib licence, a single C header, flexbox-like, very cheap).

## 5. Corpus measurement: how much real code could it take today?

The spike was run (parse only, nothing executed) over every tkinter-using `.py` in the 8 app-like repos of the
2026-11-20 corpus: Tkinter-By-Example, Tkinter-Designer, the CustomTkinter and TkinterMapView examples, tkinterdnd2,
ttkbootstrap, the stdlib (IDLE, turtledemo) and Thonny. Script: `corpus/run_corpus.py`. Per-file results: `corpus/grades.csv`.
The 270 files took 100 s on one core.

| What the file is | Files | Share |
|---|---:|---:|
| Helper or library module: uses tkinter, makes no window | 155 | 57 % |
| UI built in **widget subclasses** (`class App(tk.Frame)`) | 63 + 1 | 24 % |
| Flat script, window at module level (**what the spike handles**) | 27 | 10 % |
| Window made under `if __name__ == "__main__":` | 11 | 4 % |
| Window made inside `main()` | 9 | 3 % |
| Window made inside a class method | 4 | 1 % |

Of the **115 files that build a UI**: 27 are flat scripts (23 %), about 68 are class-based (59 %), and 20 are inside main()/`__main__` (17 %).

Of the 27 flat scripts: **1 safe + 7 review (30 %) translate and run today**; 19 are unsafe. Their blockers, by number of files:
Canvas and Text (3 each), ttk.Style (3), Notebook (2), Menu (2), then Listbox, Combobox, PanedWindow and Menubutton (1 each).

Caveat: this corpus is library-heavy (ttkbootstrap and Thonny are toolkits and IDEs). Small hobby tools are probably
flatter than this, but the corpus doesn't show that.

### What the numbers mean

1. **Class-based UIs are the main job.** A translator that only restructures flat scripts reaches about a quarter of real UI code.
2. Restructuring a class-based app is fragile, because widgets are made in `__init__`, packed in other methods and reached through `self.`.
   The cheap way in is tk2ctk's trick: **don't restructure, rename.** If TK 4K offers `tk4k.compat` widgets that accept
   `pack()`/`grid()`/`place()` (the plan-v3 kernel ports exactly those algorithms), a class-based app translates by renaming
   classes and options, line by line, with no layout surgery.
3. `__main__`/`main()` wrapping (17 %) is an easy extension of the spike: analyse that block as if it were module level.
4. The next widgets, in the order real code needs them: Text-lite, Canvas, Menu, Notebook, Listbox/Combobox, then ttk.Style → theme.

## 6. Conclusions for TK 4K

- **Build one tool, `tk4k.port`, with two modes.**
  - *Restructure* turns flat scripts into idiomatic `with ui.Window()` code. This is the spike.
  - *Rename* turns class-based apps into `tk4k.compat` widgets that keep pack/grid. It needs the plan-v3 kernel.
- **Hand-craft rules per widget family, not per app.** Each family is a data entry plus a few usage rewrites plus a test pair.
  The prototype's families took minutes each once the engine existed.
- **Always produce a runnable app.** Unsupported widgets become placeholders, not deleted lines (bug 5). The JSON report and
  TODO markers can go to an optional LLM pass, which is opt-in, local or remote, and never silent.
- **TK 4K features the translator is waiting for:** label font size/weight, Row/Column alignment and end-pinning, an integer
  Slider (`resolution=1`), a modal ask/yes-no dialog, file dialogs (SDL3 has native ones), Text-lite, Canvas, Menu, Notebook.

## 8. Built in 0.2.0: nothing deleted, always logged, QR error reports

Matthew's reaction to the spike's design flaw: *"commenting out unknown is a disaster. Alerting and logging is essential
especially when this is a prototype. Let's build in QR error reports."* Done:

**Placeholders.** `ui.Placeholder(kind, name=, default=, line=, visible=)` is a new TK 4K widget: a greyed-out box
("Spinbox people: not in TK 4K yet") that answers `.get()` with a sensible default, stores `.set()`, and swallows every other
call (`insert`, `config`, `yview`, `add_command` ...) after recording it. Widgets that were never packed (Menu, fonts, styles)
are created hidden. Children of a placeholder are moved to the window with a note. `ui.unsupported(what, line)` replaces any
other tkinter call, including ones inside `if` conditions and `return`s, and returns a null object (any attribute, call or index
gives another null object), so the next line doesn't crash. tkinter constants (`tk.END`, `side=tk.LEFT`, `tk.W`) become plain
values, which also fixed `pack(side=tk.LEFT)` being read as `top`.

**Three layers of alerting.**
1. *While translating:* a framed warning on stderr with the grade, the first 8 problems with line numbers, and the file paths.
   Exit status 0 / 1 / 2. A folder run prints a heartbeat line per file.
2. *While running the result:* the log file `NAME.tk4k.log` (every event, timestamped), a toast on start-up
   ("7 widget(s) in this app are placeholders"), callback errors recorded, and one exit summary with the report string.
3. *Reports:* `NAME_tk4k.report.json`, and a QR error report.

**QR error report.** `TK4K1-` + base32(zlib(json)), A-Z/2-7 only so it uses QR alphanumeric mode. At most 8 events × 32 characters,
so a typical report is about 300 characters (QR version 11, 61×61 modules). The PNG was read back with OpenCV's QR detector and
decoded to the full report (`python -m tk4k.port --decode`). Written when the grade is unsafe or failed, or with `--qr`. The terminal
QR is printed when the string is ≤ 400 characters.

**ErrCode (uploaded `errcode-0.2.0-wip.zip`).** Read in full. If `import errcode` works, TK 4K registers six app codes
(901 placeholder, 902 unsupported call, 903 todo, 904 parse failure, 905 translator crash, 906 callback error), records events with
`errcode.record`, and the report becomes an ErrCode `EC2-` digit string (decodable by ErrCode's own phone page). Tested with the
uploaded copy on the path: 15 tests pass; they also pass without it. **Licence:** ErrCode is PolyForm Noncommercial and TK 4K is
Apache-2.0, so ErrCode is optional and never bundled. The author can relicense his own code if he wants it bundled later. A decoded
`EC2-` report says "app code 903", and what 901-906 mean lives in TK 4K's docs (ErrCode's design: "the meaning lives in your program's docs").

**Safety rails in the translator itself.** The output is only written if it compiles, and written atomically; a source file that
won't parse gives a "failed" report with the reason (LibCST's error is reported as SyntaxError), not a traceback; class-based UIs are
"skipped" with nothing written rather than half-translated.

### Results, 0.2.0

- unit_converter: review, 0 todo, runs, same answers as the original (checked by script; also checked: a clean port reports nothing at run time).
- classic_widgets: unsafe, 8 items (7 placeholders + `root.config`). **It now runs**: typing 60 and clicking Calculate gives "Each pays 67.20"
  (the Spinbox placeholder answered 1), the toast says 7 placeholders, the log and exit summary list all 12 events.
  ![running](../../img/port_placeholders.png)
- Corpus (265 files, 43 s, one core, translate-only, nothing executed): **0 failed**; 2 safe, 6 review, 19 unsafe, 238 skipped.
  All 27 flat scripts now yield compilable output (before: 8 of 27, the rest were left unmodified with deleted lines).
  Those outputs were checked to compile, not run: they're cloned third-party code and were not executed.
- Launcher: `TK4K-Port-Linux.sh my_app.py` was run for real in a clean folder (private venv, LibCST and segno installed from PyPI).

## 7. Not done / honest limits

- (Section 7 is the 2026-11-21 morning list; 0.2.0 wired the prototype into the package and added tests, see section 8.)
- Placeholders keep an app running, they don't make it correct: a Listbox placeholder shows nothing, and `curselection()` gives an empty null object.
- Only 2 hand-written apps were translated *and run*; the corpus was graded but not run (graded files may still need fixes).
- Grades come from the spike's own rules; nobody checked them by hand beyond the examples.
- No LLM pass was tried.
- Windows and macOS launchers (`.bat`, `.command`) were not run; the Linux one was. The Mac launcher says it needs a build from source (no macOS wheel exists).
- Not tested: the ErrCode QR on a phone (only decoded with OpenCV and with ErrCode's own decode).
