"""Mine call sequences from real programs: for every `x = tk.Text(...)` (or self.x = ...), the literal-argument method calls
made on x, in source order. Parsed only, never run. Usage: python mine.py DIR [DIR ...]  -> /tmp/dh/mined.json"""
import ast, os, sys, json, collections
CLASSES = {"Text": "Text", "ScrolledText": "Text", "Entry": "Entry", "Listbox": "Listbox", "Canvas": "Canvas", "Spinbox": "Spinbox",
           "Scale": "Scale", "Combobox": "Combobox", "Treeview": "Treeview", "Checkbutton": "Checkbutton", "Label": "Label", "Button": "Button"}
SKIP = {"destroy", "mainloop", "pack", "grid", "place", "pack_forget", "grid_forget", "bind", "after", "wait_window", "wait_variable",
        "focus_force", "grab_set", "grab_release", "update", "update_idletasks", "event_generate", "tag_bind", "bind_all", "quit", "winfo_exists",
        "config", "configure", "tk_focusNext", "postscript", "image_create", "window_create", "dump", "edit_undo"}
NAMES = {"END": "end", "INSERT": "insert", "ACTIVE": "active", "ANCHOR": "anchor", "SEL_FIRST": "sel.first", "SEL_LAST": "sel.last",
         "CURRENT": "current", "ALL": "all", "SINGLE": "single", "BROWSE": "browse", "MULTIPLE": "multiple", "EXTENDED": "extended",
         "TRUE": True, "FALSE": False, "NORMAL": "normal", "DISABLED": "disabled", "WORD": "word", "NONE": "none", "N": "n", "S": "s"}

def lit(n):
    if isinstance(n, ast.Constant): return n.value
    if isinstance(n, ast.Attribute) and n.attr in NAMES: return NAMES[n.attr]
    if isinstance(n, ast.Name) and n.id in NAMES: return NAMES[n.id]
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub): return -lit(n.operand)
    if isinstance(n, (ast.Tuple, ast.List)): return [lit(e) for e in n.elts]
    raise ValueError

def key(t):
    if isinstance(t, ast.Name): return t.id
    if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self": return "self." + t.attr
    return None

def mine_file(path):
    try: tree = ast.parse(open(path, errors="ignore").read())
    except (SyntaxError, ValueError, RecursionError): return []
    kinds, seqs = {}, collections.defaultdict(list)
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call):
            f = n.value.func; cn = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)
            if cn in CLASSES:
                k = key(n.targets[0])
                if k: kinds[k] = CLASSES[cn]
    calls = sorted((c for c in ast.walk(tree) if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute)), key=lambda c: (c.lineno, c.col_offset))
    for c in calls:
        k = key(c.func.value)
        if k in kinds and c.func.attr not in SKIP and not c.func.attr.startswith("_"):
            try:
                args = [lit(a) for a in c.args]; kw = {x.arg: lit(x.value) for x in c.keywords if x.arg}
            except (ValueError, TypeError): continue
            seqs[k].append((c.func.attr, args, kw) if kw else (c.func.attr, args))
    return [(kinds[k], s[:10]) for k, s in seqs.items() if s]

if __name__ == "__main__":
    os.makedirs("/tmp/dh", exist_ok=True)
    out, shapes = {}, collections.Counter(); files = 0
    for base in sys.argv[1:]:
        for dp, dn, fn in os.walk(base):
            for f in fn:
                if f.endswith(".py"):
                    files += 1
                    for cls, seq in mine_file(os.path.join(dp, f)):
                        out[json.dumps([cls, seq])] = 1
                        for op in seq: shapes[(cls, op[0], json.dumps(op[1]))] += 1
    json.dump({"sequences": [json.loads(k) for k in out], "shapes": [[*k, v] for k, v in shapes.most_common()]}, open("/tmp/dh/mined.json", "w"))
    print(f"{files} files -> {len(out)} distinct mined sequences, {len(shapes)} distinct call shapes")
