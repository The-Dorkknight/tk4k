"""Generated call sequences: a small prelude that puts content in the widget, then one probing call with tkinter-typical
(and tkinter-accidental) arguments. Mined sequences from real programs come from mine.py."""
from __future__ import annotations
import itertools

PRELUDE = {
    "Text": [[], [("insert", ["end", "hello\nworld\nthird line"])], [("insert", ["1.0", "abc"]), ("insert", ["end", "\nxyz"])]],
    "Entry": [[], [("insert", [0, "hello world"])]],
    "Listbox": [[], [("insert", ["end", "a", "b", "c", "d"])]],
    "Canvas": [[], [("create_line", [0, 0, 10, 10]), ("create_rectangle", [5, 5, 20, 20]), ("create_text", [30, 30], {"text": "hi"})]],
    "Spinbox": [[], [("insert", [0, "5"])]],
    "Scale": [[]], "Combobox": [[], [("set", ["x"])]], "Treeview": [[], [("insert", ["", "end"], {"iid": "r1", "text": "one"}),
                                                                     ("insert", ["", "end"], {"text": "two"})]],
    "Checkbutton": [[]], "Label": [[]], "Button": [[]],
}
IDX = ["end", "insert", 0, 1, -1, 99, "0", "", "1.0", "1.end", "2.0", "end-1c", "1.0+2c", "bogus", "@0,0", "active", "anchor", (0,), None]
S = ["a", "", "x y", 7]
CALLS = {
    "Text": [("get", [i]) for i in IDX[:15]] + [("get", [a, b]) for a, b in itertools.product(["1.0", "1.2", "2.0", "end"], ["end", "1.5", "end-1c", "1.0"])]
            + [("index", [i]) for i in IDX[:15]] + [("insert", [i, "Z"]) for i in IDX[:15]]
            + [("delete", [i]) for i in IDX[:15]] + [("delete", [a, b]) for a, b in itertools.product(["1.0", "1.2", "2.0"], ["end", "1.5", "end-1c", "2.2"])]
            + [("mark_set", ["m", i]) for i in IDX[:12]] + [("see", [i]) for i in IDX[:8]] + [("search", ["o", i]) for i in ("1.0", "end", "2.0")]
            + [("search", ["o", "1.0", "end"], {"nocase": True}), ("search", ["O", "1.0"], {"nocase": 1, "stopindex": "end"}),
               ("search", ["l+", "1.0"], {"regexp": True}), ("search", ["zzz", "1.0"]),
               ("tag_add", ["t", "1.0", "1.3"]), ("tag_add", ["t", "1.0"]), ("tag_ranges", ["t"]), ("tag_names", []),
               ("tag_remove", ["t", "1.0", "end"]), ("compare", ["1.0", "<", "end"]), ("count", ["1.0", "end"]), ("dlineinfo", ["1.0"]),
               ("edit_undo", []), ("edit_modified", []), ("edit_modified", [False]), ("replace", ["1.0", "1.2", "Q"]),
               ("yview", []), ("xview", []), ("yview", ["moveto", 0.5]), ("bbox", ["1.0"]), ("window_names", []), ("image_names", [])],
    "Entry": [("get", [])] + [("index", [i]) for i in IDX[:12]] + [("insert", [i, "Z"]) for i in IDX[:12]] + [("delete", [i]) for i in IDX[:12]]
             + [("delete", [a, b]) for a, b in itertools.product([0, 2, "end"], ["end", 3, 99, 1])]
             + [("selection_range", [0, 3]), ("selection_range", [0, "end"]), ("selection_present", []), ("select_range", [1, 4]),
                ("icursor", [2]), ("icursor", ["end"]), ("xview", []), ("xview_moveto", [0.5]), ("selection_clear", []), ("select_clear", []),
                ("selection_get", []), ("selection_adjust", [3]), ("scan_mark", [0]), ("validate", [])],
    "Listbox": [("get", [i]) for i in IDX[:15]] + [("get", [a, b]) for a, b in itertools.product([0, 1, "end"], ["end", 2, 99, 0])]
               + [("insert", [i, "Z"]) for i in IDX[:15]] + [("insert", ["end", "p", "q"]), ("insert", ["end", ("t1", "t2")]), ("insert", ["end", 5]),
                                                              ("insert", ["end", ["l1", "l2"]])]
               + [("delete", [i]) for i in IDX[:15]] + [("delete", [a, b]) for a, b in itertools.product([0, 1, "end"], ["end", 2, 99, 0])]
               + [("curselection", []), ("selection_set", [0]), ("selection_set", [0, 2]), ("selection_set", ["end"]), ("selection_set", [99]),
                  ("select_set", [1]), ("selection_clear", [0, "end"]), ("selection_includes", [0]), ("selection_includes", ["end"]),
                  ("selection_anchor", [1]), ("select_anchor", [1]), ("activate", [1]), ("activate", ["end"]), ("size", []), ("see", [2]), ("see", [99]),
                  ("nearest", [0]), ("nearest", [100]), ("index", ["end"]), ("index", [2]), ("index", ["active"]), ("index", ["bogus"]),
                  ("itemconfig", [0], {"bg": "red"}), ("itemcget", [0, "bg"]), ("yview", []), ("yview_moveto", [0.5]), ("bbox", [0]),
                  ("itemconfigure", [99], {"bg": "red"})],
    "Canvas": [("find_all", []), ("coords", [1]), ("coords", [2]), ("coords", [99]), ("coords", ["all"]), ("coords", [1, 1, 1, 5, 5]),
               ("coords", [1, [1, 1, 5, 5]]), ("delete", ["all"]), ("delete", [1]), ("delete", [99]), ("delete", [1, 2]), ("move", [1, 5, 5]),
               ("move", ["all", 1, 1]), ("moveto", [1, 0, 0]), ("scale", ["all", 0, 0, 2, 2]), ("bbox", ["all"]), ("bbox", [1]), ("bbox", [99]),
               ("type", [1]), ("type", [99]), ("itemcget", [1, "fill"]), ("itemconfig", [1], {"fill": "red"}), ("itemconfigure", [1], {"width": 3}),
               ("itemconfig", [1]), ("find_withtag", ["all"]), ("find_withtag", [1]), ("find_withtag", ["x"]), ("find_overlapping", [0, 0, 8, 8]),
               ("find_enclosed", [0, 0, 50, 50]), ("find_closest", [6, 6]), ("find_closest", [0, 0, 1]), ("gettags", [1]), ("addtag_withtag", ["t", 1]),
               ("addtag_all", ["u"]), ("dtag", [1, "t"]), ("tag_raise", [1]), ("tag_lower", [1]), ("lift", [1]), ("lower", [1]), ("tag_bind", [1, "<1>", lambda e: None]),
               ("create_oval", [0, 0, 5, 5]), ("create_oval", [0, 0, 5, 5], {"fill": "red", "outline": ""}), ("create_polygon", [0, 0, 5, 5, 0, 5]),
               ("create_polygon", [[0, 0, 5, 5, 0, 5]]), ("create_line", [[0, 0], [5, 5]]), ("create_line", [0, 0, 5, 5], {"smooth": True}),
               ("create_arc", [0, 0, 10, 10], {"start": 0, "extent": 90}), ("create_text", [1, 1], {"text": 5}), ("create_rectangle", [(0, 0, 4, 4)]),
               ("create_rectangle", [0, 0, 4, 4], {"tags": "q"}), ("create_rectangle", [0, 0, 4, 4], {"tags": ("q", "r")}), ("create_window", [1, 1]),
               ("canvasx", [5]), ("canvasy", [5]), ("itemcget", [3, "text"]), ("insert", [3, "end", "yo"]), ("dchars", [3, 0, 1]), ("index", [3, "end"]),
               ("focus", [3]), ("select_clear", []), ("postscript", [])],
    "Spinbox": [("get", [])] + [("insert", [i, "9"]) for i in IDX[:8]] + [("delete", [0, "end"]), ("delete", [0]), ("invoke", ["buttonup"]),
                                                                          ("invoke", ["buttondown"]), ("index", ["end"]), ("selection_range", [0, 1])],
    "Scale": [("get", []), ("set", [5]), ("set", [5.5]), ("set", ["7"]), ("set", [-3]), ("set", [500]), ("get", [10]), ("coords", []), ("identify", [1, 1])],
    "Combobox": [("get", []), ("set", ["q"]), ("set", [3]), ("current", []), ("current", [0]), ("current", [1]), ("current", [-1]), ("current", [99]),
                 ("insert", [0, "t"]), ("delete", [0, "end"]), ("selection_range", [0, 1]), ("icursor", [1])],
    "Treeview": [("get_children", []), ("get_children", [""]), ("get_children", ["r1"]), ("get_children", ["bogus"]), ("exists", ["r1"]), ("exists", ["zz"]),
                 ("item", ["r1"]), ("item", ["r1", "text"]), ("item", ["bogus"]), ("item", ["r1"], {"text": "new"}), ("item", ["r1", "values"]),
                 ("insert", ["", "end"], {"text": "x"}), ("insert", ["", 0], {"text": "y", "values": (1, 2)}), ("insert", ["", "end"], {"iid": "r1"}),
                 ("insert", ["bogus", "end"]), ("insert", ["r1", "end"], {"iid": "c"}), ("delete", ["r1"]), ("delete", ["bogus"]), ("delete", []),
                 ("selection", []), ("selection_set", ["r1"]), ("selection_set", [("r1",)]), ("selection_add", ["r1"]), ("selection_remove", ["r1"]),
                 ("selection_toggle", ["r1"]), ("focus", []), ("focus", ["r1"]), ("parent", ["r1"]), ("index", ["r1"]), ("next", ["r1"]), ("prev", ["r1"]),
                 ("move", ["r1", "", 0]), ("detach", ["r1"]), ("see", ["r1"]), ("set", ["r1"]), ("set", ["r1", "#0"]), ("heading", ["#0"], {"text": "H"}),
                 ("heading", ["#0", "text"]), ("column", ["#0", "width"]), ("column", ["#0"], {"width": 80}), ("identify_row", [5]), ("bbox", ["r1"]),
                 ("tag_configure", ["t"], {"background": "red"}), ("tag_has", ["t"]), ("tag_has", ["t", "r1"]), ("set_children", ["", "r1"])],
    "Checkbutton": [("select", []), ("deselect", []), ("toggle", []), ("invoke", []), ("flash", [])],
    "Label": [("config", [], {"text": "q"}), ("configure", [], {"text": 5}), ("cget", ["text"]), ("config", [], {"bogus": 1}), ("cget", ["bogus"]),
              ("config", [], {"text": "a", "fg": "red"}), ("keys", []), ("config", ["text"])],
    "Button": [("config", [], {"text": "q"}), ("invoke", []), ("flash", []), ("cget", ["state"]), ("config", [], {"state": "disabled"}),
               ("config", [], {"command": lambda: None}), ("cget", ["bogus"]), ("keys", [])],
}
# every widget answers the common Misc calls the same way
COMMON = [("winfo_exists", []), ("winfo_ismapped", []), ("winfo_class", []), ("winfo_children", []), ("winfo_viewable", []), ("focus_set", []),
          ("focus_get", []), ("cget", ["bg"]), ("config", [], {"bogus": 1}), ("configure", [], {"state": "disabled"}), ("cget", ["state"]),
          ("bind", ["<Key>", lambda e: None]), ("bind", ["<Key>"]), ("unbind", ["<Key>"]), ("after", [1, lambda: None]), ("keys", []),
          ("event_generate", ["<<Foo>>"]), ("update_idletasks", []), ("nametowidget", ["."]), ("option_get", ["a", "b"]), ("lift", []),
          ("bindtags", []), ("grid_size", []), ("pack_info", []), ("winfo_toplevel", []), ("winfo_parent", []), ("winfo_manager", [])]


def all_sequences():
    for cls, calls in CALLS.items():
        for pre in PRELUDE[cls]:
            for c in calls + COMMON:
                yield cls, list(pre) + [c]


def mined_sequences(path="/tmp/dh/mined.json"):
    """Whole sequences and single call shapes (each after every prelude) mined from real programs by mine.py."""
    import json, os
    if not os.path.exists(path):
        return
    d = json.load(open(path))
    for cls, seq in d["sequences"]:
        yield cls, [tuple(op) for op in seq]
    for cls, name, args, _n in d["shapes"]:
        for pre in PRELUDE.get(cls, [[]]):
            yield cls, list(pre) + [(name, json.loads(args))]
