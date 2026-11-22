import tkinter as tk

root = tk.Tk()
e = tk.Entry(root, width=30)
e.pack()
e.insert(0, "copy this text")
out = tk.Label(root, text="")
out.pack()

def copy():
    root.clipboard_clear()
    root.clipboard_append(e.get())
    out.config(text="copied")

def paste():
    try:
        e.insert("insert", root.clipboard_get())
    except tk.TclError:
        out.config(text="clipboard empty")

def sel():
    e.select_range(0, 4)
    e.icursor(4)
    try:
        out.config(text="selection=" + e.selection_get())
    except tk.TclError:
        out.config(text="no selection")

tk.Button(root, text="Copy", command=copy).pack(side="left")
tk.Button(root, text="Paste", command=paste).pack(side="left")
tk.Button(root, text="Select 4", command=sel).pack(side="left")
tk.Button(root, text="Clear sel", command=lambda: e.selection_clear()).pack(side="left")
root.mainloop()
