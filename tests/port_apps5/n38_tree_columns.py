import tkinter as tk
from tkinter import ttk

root = tk.Tk()
cols = ("name", "size", "kind")
tv = ttk.Treeview(root, columns=cols, show="headings", height=6, selectmode="extended")
data = [("zeta", 30, "txt"), ("alpha", 4, "py"), ("mid", 120, "bin"), ("beta", 12, "py")]
order = {}

def sort(col):
    rev = order.get(col, False)
    items = [(tv.set(k, col), k) for k in tv.get_children("")]
    try:
        items.sort(key=lambda t: float(t[0]), reverse=rev)
    except ValueError:
        items.sort(reverse=rev)
    for i, (_, k) in enumerate(items):
        tv.move(k, "", i)
    order[col] = not rev

for c in cols:
    tv.heading(c, text=c.title(), command=lambda c=c: sort(c))
    tv.column(c, width=80, anchor="center" if c != "name" else "w", stretch=(c == "name"))
for row in data:
    tv.insert("", "end", values=row)
sb = ttk.Scrollbar(root, orient="vertical", command=tv.yview)
tv.configure(yscrollcommand=sb.set)
tv.pack(side="left", fill="both", expand=True)
sb.pack(side="left", fill="y")
out = tk.Label(root, text="", width=24)
out.pack()
tv.bind("<<TreeviewSelect>>", lambda e: out.config(text=str([tv.item(i, "values")[0] for i in tv.selection()])))
tk.Button(root, text="Select all", command=lambda: tv.selection_set(tv.get_children())).pack()
tk.Button(root, text="Delete sel", command=lambda: tv.delete(*tv.selection())).pack()
root.mainloop()
