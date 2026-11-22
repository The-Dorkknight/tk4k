Apps recorded (>=50 calls): canvas_game, classic_form, ctk_app, idle, matplotlib_embed, ttkb_app, turtle_spiral, turtledemo
Total Tcl calls: 12999; distinct normalised commands across all apps: 189

| app | calls in 4 s | distinct commands | widgets created | Python callbacks registered |
|---|---|---|---|---|
| canvas_game | 3920 | 12 | 1 | 202 |
| classic_form | 179 | 39 | 20 | 52 |
| ctk_app | 3604 | 58 | 48 | 246 |
| idle | 1557 | 73 | 18 | 1136 |
| matplotlib_embed | 189 | 36 | 15 | 50 |
| ttkb_app | 578 | 62 | 16 | 29 |
| turtle_spiral | 2704 | 31 | 4 | 9 |
| turtledemo | 268 | 45 | 17 | 62 |

| category | distinct commands | most shared (apps using it) |
|---|---|---|
| widget subcommand | 80 | `<canvas> create` (7), `<canvas> delete` (6), `<canvas> configure` (6), `<widget> configure` (5), `<menu> add` (4), `<canvas> coords` (3), `<canvas> itemconfigure` (3), `<text> tag` (3) |
| window/system | 26 | `wm title` (8), `wm protocol` (8), `winfo width` (6), `winfo height` (5), `wm geometry` (4), `update` (3), `tk windowingsystem` (3), `winfo rgb` (3) |
| create widget | 26 | `create canvas` (7), `create frame` (5), `create menu` (4), `create text` (4), `create ttk::label` (3), `create label` (3), `create ttk::frame` (3), `create button` (2) |
| timers | 10 | `after 100` (2), `after 50` (2), `after 200` (2), `after idle` (2), `after 1` (2), `after 10` (1), `after 16` (1), `after 30` (1) |
| events | 10 | `bind` (8), `bind all` (3), `bind Text` (2), `event generate` (1), `bind TEntry` (1), `bind TSpinbox` (1), `bind TCombobox` (1), `bind TButton` (1) |
| images/fonts/options | 10 | `image create` (5), `font create` (3), `font config` (1), `font actual` (1), `font measure` (1), `font delete` (1), `font names` (1), `font metrics` (1) |
| geometry | 9 | `pack configure` (8), `grid configure` (5), `grid columnconfigure` (5), `grid rowconfigure` (4), `place configure` (2), `grid forget` (2), `pack forget` (1), `grid size` (1) |
| ttk style/theme | 7 | `ttk::style element` (1), `ttk::style configure` (1), `ttk::style map` (1), `ttk::style layout` (1), `ttk::style lookup` (1), `ttk::style theme` (1), `ttk::setTheme` (1) |
| Tcl language | 6 | `info exists` (3), `trace add` (2), `rename` (2), `info commands` (1), `set tcl_wordchars` (1), `set tcl_nonwordchars` (1) |
| other (incl. C-extension hooks) | 5 | `pyimage1` (3), `PyImagingPhoto` (2), `::msgcat::mcmset` (1), `mpl_blit_1ecb0953e0e940cd9675c78521de449c` (1), `tcl_wordBreakAfter` (1) |

Commands used by >= half the apps: `bind`, `wm protocol`, `wm title`, `pack configure`, `<canvas> create`, `create canvas`, `<canvas> delete`, `winfo width`, `<canvas> configure`, `grid configure`, `<widget> configure`, `grid columnconfigure`, `winfo height`, `create frame`, `image create`, `<menu> add`, `create menu`, `wm geometry`, `create text`, `grid rowconfigure`

Widget classes created: {'canvas': 26, 'frame': 26, 'menu': 16, 'ttk::label': 11, 'label': 10, 'button': 9, 'ttk::frame': 8, 'scrollbar': 6, 'text': 4, 'ttk::radiobutton': 2, 'ttk::checkbutton': 2, 'ttk::treeview': 2, 'ttk::scrollbar': 2, 'checkbutton': 2, 'ttk::button': 2, 'ttk::notebook': 1, 'ttk::entry': 1, 'ttk::spinbox': 1, 'ttk::combobox': 1, 'listbox': 1, 'ttk::progressbar': 1, 'entry': 1, 'toplevel': 1, 'scale': 1, 'ttk::scale': 1, 'panedwindow': 1}

tkapp methods other than call(): {'getdouble': 12132, 'splitlist': 4517, 'getint': 3630, 'createcommand': 1786, 'deletecommand': 424, 'getboolean': 341, 'globalsetvar': 55, 'getvar': 16, 'globalgetvar': 13, 'mainloop': 8, 'interpaddr': 6}

Other / C-extension hooks: {'tcl_wordBreakAfter': ['idle'], 'PyImagingPhoto': ['matplotlib_embed', 'ttkb_app'], 'mpl_blit_1ecb0953e0e940cd9675c78521de449c': ['matplotlib_embed'], 'pyimage1': ['matplotlib_embed', 'turtle_spiral', 'turtledemo'], '::msgcat::mcmset': ['ttkb_app']}

Distinct commands per app: [('canvas_game', 12), ('turtle_spiral', 31), ('matplotlib_embed', 36), ('classic_form', 39), ('turtledemo', 45), ('ctk_app', 58), ('ttkb_app', 62), ('idle', 73)]
