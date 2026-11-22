import tkinter as tk
from tkinter import ttk

root = tk.Tk()
root.title("Colour mixer")
vals = {c: tk.IntVar(value=128) for c in "RGB"}
swatch = tk.Label(root, width=30, height=4, bg="#808080")
swatch.pack(padx=10, pady=10)

def refresh(*_):
    hexcol = "#%02x%02x%02x" % tuple(vals[c].get() for c in "RGB")
    swatch.configure(bg=hexcol)
    code.set(hexcol)

code = tk.StringVar(value="#808080")
for c in "RGB":
    row = ttk.Frame(root)
    row.pack(fill="x", padx=10)
    ttk.Label(row, text=c, width=2).pack(side="left")
    ttk.Scale(row, from_=0, to=255, variable=vals[c], command=refresh).pack(side="left", fill="x", expand=True)
    ttk.Label(row, textvariable=vals[c], width=4).pack(side="left")
ttk.Entry(root, textvariable=code, state="readonly", justify="center").pack(pady=8)
root.mainloop()
