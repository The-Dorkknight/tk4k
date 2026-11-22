# The differential hunt (tools/diffhunt)

Real tkinter is the answer key. The hunt runs the **same call sequence** on a real Tk widget and on the TK 4K widget
built through `tk4k.tkbase` (tkinter's own constructor signature), then compares

- what each call returned (tuples/lists alike, numbers as text, "", None and () all meaning "nothing"),
- whether it raised, and with which kind of error (TK 4K's `TclError` counts as tkinter's),
- the widget's read-back state afterwards (`get`, `index`, `curselection`, `find_all`, `get_children`, ...).

Positions and sizes are not compared: TK 4K lays out differently on purpose.

```
xvfb-run -a python tools/diffhunt/mine.py DIR [DIR ...]   # parse programs, never run them -> /tmp/dh/mined.json
xvfb-run -a python tools/diffhunt/hunt.py                 # about 4 seconds for 2,649 sequences, even on one core
python tools/diffhunt/rank.py                             # differences, most-used first
```

| file | job |
|---|---|
| `core.py` | the paired widgets, the comparator, the read-back lists |
| `variants.py` | generated sequences: a prelude that fills the widget, then one call with typical and accidental arguments (`"end"`, `0`, `-1`, `""`, `"1.0+2c"`, a tuple, a missing item) |
| `mine.py` | sequences and call shapes read from real programs (`x = tk.Text(...)` then the literal-argument calls on `x`, in order) |
| `rank.py` | weights each difference by how many corpus files call that method on that widget class |
| `accepted.py` | differences that are by design (layout, timer ids, option vocabulary...), each with its reason |

A regression test is written for every fixed difference (`tests/test_diffhunt.py`), with the answer written out so the
test runs without tkinter.

## What the first hunt found (0.5.5 -> 0.5.6)

71 differences outside the accepted list, 27 after the fixes. The ones that mattered:

- `Text.get("1.0", "end")` lacked tkinter's trailing newline, and `index("end")`, `count`, `compare` disagreed with it.
- A bad Text, Entry or Listbox index did nothing or raised `ValueError`; tkinter raises `TclError`, which programs catch.
- `get(SEL_FIRST, SEL_LAST)` with no selection returned "" instead of raising (so the program's "no selection" branch never ran).
- Treeview: an unknown item id raised `KeyError` or silently did nothing (tkinter: `TclError: Item x not found`); duplicate ids
  were accepted; auto ids were decimal and counted explicit ids (tkinter: `I001`..`I00A`, hex, auto only); `detach` and
  `set_children` did not hide rows; `column()` did not read back.
- `Scale` kept 5.5 where tkinter snaps to whole numbers (resolution 1) and clamps to from..to; the porter now passes `resolution=1`.
- Entry's insert cursor, Listbox's `end` (last row for most calls, one past it for `index` and `insert`) and the active row.
- `Combobox.current()` is -1 without a match; `cget()` read back nothing (`state`, `bg`...).
- `Text.search` did not wrap round; `edit_undo` on an empty history raised.

## Limits

Looks, timing between events and the hard walls (turtle, `.tk.call`) cannot be compared this way. The mined corpus gave only 279
whole sequences, because many programs build widgets in loops or helper functions that a parse cannot follow. The
before/after count is not held-out: the fixes were made against the same sequences. Tested on Linux, Tk 8.6, Python 3.12.
