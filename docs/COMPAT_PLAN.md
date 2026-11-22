# TK 4K and legacy tkinter apps: plan v3, a modular backbone

*2026-11-21. Replaces v2 (`docs/research/compat/COMPAT_PLAN_v2_skin.md`) and v1 (`…_v1_engine.md`). Evidence:
`docs/research/hard-parts/` (new), `docs/research/compat/`, `docs/research/classic-skin/`. Log: `docs/research/LOG.md`.*

## 1. What Matthew asked for

A **modern backbone, clean and mostly bug-free**, that can be the UI for legacy tkinter apps, and is **modular**: the weird
parts get attached only for the programs that need them, and are built only when needed, so the project never becomes huge.
Plus: say plainly what to do with the parts that are too difficult to port.

## 2. The idea in one picture

```
 legacy app ── import tkinter ──▶ CPython's own tkinter / ttk (unchanged, bundled where missing)
                                        │  every call becomes a Tk command: ("button", ".!b", "-text", "Hi")
                                        ▼
 ┌──────────────────────────── KERNEL (small, always loaded, heavily tested) ────────────────────────────┐
 │ tkapp object (~30 methods) · Tcl values · variables + traces · after / idle · thread hand-off          │
 │ COMMAND REGISTRY  ◀── modules plug in here (drop-in plug-ins)                                         │
 │ ported from Tk's C: pack · grid · place · bind/bindtags · option database   (~6,850 C lines → Python) │
 │ renderer bridge → TK 4K core (absolute layout, clipping, several windows)                              │
 └────────────────────────────────────────────────────────────────────────────────────────────────────────┘
   core-widgets   text-lite   canvas   images+PIL/matplotlib   ttk-style   tcl-island   classic-fallback
   (always)       (on demand) (on demand) (on demand)          (on demand) (on demand)  (any app, any time)
```

Unknown command at run time → never silent: the kernel names the module that would handle it, and in `auto` mode hands the
whole app to the classic fallback (real Tk + TK 4K skin, already built in 0.1.2).

## 3. Port, rebuild or fall back: the rule, from measurements

Tk's own source, counted (`docs/research/hard-parts/tk-source-sizes.md`, lines of code without blanks and comments):

| Tk part | Lines | Decision | Why |
|---|---|---|---|
| pack / grid / place | 811 / 1,884 / 606 | **Port line by line** into the kernel | Small, pure algorithms; porting gives Tk's exact layout for free, and Tk's comments become the spec |
| event bindings (tkBind.c) | 2,866 | **Port** the sequence matching and bindtags order | Same reason; behaviour apps depend on silently |
| option database (tkOption.c) | 682 | **Port** | Small; also what the skin already relies on |
| classic button/label/entry/scale/listbox/frame/scrollbar | 8,433 | **Rebuild** on TK 4K widgets | Mostly drawing and X11 code; behaviour comes from ImGui widgets |
| menus | 4,116 | **Rebuild** (ImGui menus) | Same |
| Text (C + text.tcl) | 15,380 | **Rebuild a subset** as a module (`text-lite`), port only the index arithmetic | Big, tied to Tk internals; apps use a small part (below) |
| Canvas | 13,153 | **Rebuild a subset** as a module, port tag/find logic | Item model is small; drawing is ImGui's draw list |
| photo images | 8,244 | **Rebuild** (PNG/GIF via the core) + adapters for PIL and matplotlib | Formats are libraries; the C hooks need adapters anyway |
| ttk (19,670) + Tk's behaviour scripts (22,042) | 41,712 | **Don't port**: map styles onto TK 4K themes; behaviours come from ImGui | Huge, Tcl-scripted; most of it is drawing and key bindings |
| X11 platform layer | 17,190 | **Not needed** | The whole point: TK 4K's core replaces it |

So: about **6,850 lines of C are worth porting exactly** (layout, bindings, options). The ~87,000 lines that are hard (Text, Canvas,
ttk, Tk's scripts, X11) are **not ported**. Their *used* subsets are rebuilt as modules, and everything else falls back.

## 4. What apps actually use of the hard parts

From the static scan (`docs/research/hard-parts/text-canvas-usage.md`, small sample: 31 Text files, 20 Canvas files):

- **Text:** delete 61 %, mark_set 39 %, tag_add / tag_remove 35 %, see / bbox 29 %, tag_configure 13-26 % (two spellings, files may use both), search 13 %, undo/redo 3-6 %.
  Never seen: embedded windows and images, `dump`, peer widgets. (`insert` / `get` are certainly used but the scanner cannot count them.)
- **Canvas:** delete 70 %, create_text 45 %, create_window 45 %, bbox 40 %, create_image 35 %, itemconfigure 35 %, tag_bind 30 %;
  lines, rectangles, ovals, polygons 10-20 %. Never seen: PostScript export.

That makes `text-lite` and `canvas` modules with a clear first scope, and a clear list of what to leave for later.

## 5. Modules (built only when a target app needs them)

| Module | Covers | Built from (cheap starting points) | Rough size |
|---|---|---|---|
| core-widgets | frame, label, button, entry, check, radio, scale, scrollbar, listbox, spinbox, menu, toplevel, message boxes; ttk twins | TK 4K widgets; SDL3 native message boxes / file dialogs | part of kernel work |
| text-lite | indices, marks, tags (colour, font, bind), insert/get/delete, see, search, undo | **IDLE's own pure-Python Text model** (`idlelib/idle_test/mock_tk.py`, 307 lines, PSF: index parsing, insert/get/delete/compare, marks) + a TK 4K multi-line renderer; for code editors later: **ImGuiColorTextEdit** (goossens fork, MIT, maintained, used by Dear ImGui Bundle) | 1-2 months |
| canvas | items (line, rect, oval, polygon, text, image, window), tags, coords/move/itemconfigure, bbox/find, tag_bind, scrolling | Python item store + ImGui draw list; tag/find rules ported from tkCanvas.c | 1-1.5 months |
| images | PhotoImage, PNG/GIF, PIL.ImageTk + matplotlib TkAgg adapters | core textures; two small Python patches | 2-3 weekends |
| ttk-style | `ttk.Style().configure/map` approximated onto TK 4K themes; ttkbootstrap's calls | TK 4K Theme | 3-5 weekends |
| tcl-island | `tk.eval` / `source theme.tcl` | **Jim Tcl** (100-200 KB, BSD-2, "many Tcl programs run unmodified") or real libtcl (2.3 MB) | 2-3 weekends |
| classic-fallback | anything else | **already built** (`tk4k.classic` + `tk4k_tk`) | done |

Modules use Matthew's drop-in plug-in system (`dropin-plugins`, pluggy-based): each registers the Tk commands it answers; the
kernel's registry is the hook. Shared dependency folder and "ask before deleting dependencies" (the plug-in TODOs) apply as-is.

## 6. The too-difficult parts: options, honestly

| Option | Verdict |
|---|---|
| Port Text / Canvas / ttk wholesale from C | **No.** ~50,000 lines tied to Tk internals and X11 drawing; months each, and most of it unused |
| Port the small algorithmic cores (index arithmetic, tag/find rules, layout, bindings) | **Yes.** Exact behaviour, cheap |
| Re-use existing pieces (IDLE mock Text, ImGuiColorTextEdit, ImGui tables, SDL3 dialogs, Jim Tcl) | **Yes.** Saves months |
| Fall back to real Tk for the whole app (`tk4k.classic`) | **Yes, default safety net.** Works on every platform today |
| Embed real Tk for *one* widget inside a TK 4K window (Tk's `-use` / container windows; SDL can share native window handles) | **Research only.** Old, documented mechanism on X11 and Windows; not on Wayland or macOS; two event loops in one process |
| Port the app instead of the toolkit (per-app translation, by hand or AI-assisted) | **Yes for one-off apps.** No automatic tkinter-to-other-toolkit converter exists (only Qt binding converters like QtPyConvert), so `tk4k.port` would be new; per app it is often cheaper than a new module |
| Tk to WebAssembly | **No.** Tcl runs in the browser (wacl), Tk does not build for WASM without a port to SDL2/WebGL |
| Tk on an SDL X11 emulation (undroidwish, sdl2x11emulation) | **Not now.** Months of C; keeps Tk's look underneath |
| Write our own Tcl interpreter | **No.** Jim Tcl already exists |

## 7. Keeping it "mostly bug-free"

1. **CPython's 874 tkinter / ttk tests** run against the kernel on every change; the pass count is the progress bar.
2. **Differential replay:** record a real app on real Tk (`scripts/tk_record.py`, extended to store answers), replay against the
   kernel, compare answers (layout within a tolerance).
3. **Ported code keeps Tk's structure and comments**, so behaviour can be checked function by function.
4. **No silent gaps:** unknown commands raise a named error or trigger fallback; the scanner report says in advance which modules
   an app needs.
5. **Kernel stays small** (target: under ~6,000 lines of Python); anything optional lives in a module with its own tests.

## 8. Milestones

| Step | Contents | Exit test | Rough effort (part-time) |
|---|---|---|---|
| K0 | Kernel skeleton from the 0.1.1 spike: tkapp, registry, variables, after, loader, bundled tkinter; `auto` fallback to tk4k.classic | spike script runs drawn on screen; unknown command → fallback | 2-3 weekends |
| K1 | Port pack / grid / place + option database | layout tests from CPython pass; differential layout replay of 3 recorded apps | 3-4 weekends |
| K2 | Port bindings (bindtags, sequences, virtual events) + core-widgets | the beginner app and the data-entry form run unchanged | 1-1.5 months |
| M-canvas | canvas module | canvas game, turtle, matplotlib-in-Tk | 1-1.5 months |
| M-text | text-lite module | a notes app; IDLE's editor basics | 1-2 months |
| M-images, M-ttk, M-tcl | as apps need them | named target app runs | weekends each |

Kernel to useful (K0-K2): about **3 months part-time**. Each module after that is optional and driven by a real app.
Compare v1 (re-create all of Tk): 6-18 months before most apps ran.

## 9. Targets

Linux Mint first (Tk 8.6 there; test `tk4k.classic` on it first). Bazzite as the edge case (`tk4k_tk` wheel, untested on the
real device). Windows and macOS once CI builds wheels.
