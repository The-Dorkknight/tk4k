# Size of each Tk subsystem in Tk's own source

tcltk/tk default branch, commit 679f101 (2026-11-20), fetched 2026-11-21. Counted: non-blank lines that are not comment-only lines. `ALL generic/*.c` includes large generated tables.

| Tk part | files | lines of code (no blanks/comments) |
|---|---|---|
| Text widget (tkText*.c + text.tcl) | 10 | 15,380 |
| Canvas (tkCanv*.c, tkRectOval, tkTrig, tkCanvLine...) | 12 | 13,153 |
| pack | 1 | 811 |
| grid | 1 | 1,884 |
| place | 1 | 606 |
| Event bindings (tkBind.c) | 1 | 2,866 |
| Option database (tkOption.c) | 1 | 682 |
| Photo images (tkImgPhoto.c, tkImgPNG.c, tkImgGIF.c...) | 9 | 8,244 |
| Fonts (tkFont.c + unix/tkUnixRFont.c) | 2 | 2,953 |
| Menus (tkMenu*.c + menu.tcl) | 4 | 4,116 |
| Classic button/label/entry/scale/listbox/spinbox | 7 | 8,433 |
| ttk (all of generic/ttk) | 33 | 19,670 |
| Tcl behaviour scripts (library/*.tcl) | 36 | 22,042 |
| X11 platform layer (unix/*.c) | 28 | 17,190 |
| ALL generic/*.c | 90 | 263,560 |
