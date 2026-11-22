import tkinter as tk
from tkinter import ttk

root = tk.Tk()
nb = ttk.Notebook(root)
nb.pack(fill="both", expand=True)
pages = []
for name in ("One", "Two", "Three"):
    f = ttk.Frame(nb)
    ttk.Label(f, text="page " + name).pack(padx=30, pady=30)
    nb.add(f, text=name)
    pages.append(f)
out = tk.Label(root, text="")
out.pack()
nb.bind("<<NotebookTabChanged>>", lambda e: out.config(text="now " + nb.tab(nb.select(), "text")))
tk.Button(root, text="Disable Two", command=lambda: nb.tab(pages[1], state="disabled")).pack(side="left")
tk.Button(root, text="Hide Three", command=lambda: nb.hide(pages[2])).pack(side="left")
tk.Button(root, text="Show Three", command=lambda: nb.add(pages[2])).pack(side="left")
tk.Button(root, text="Select Three", command=lambda: nb.select(2)).pack(side="left")
tk.Button(root, text="Count", command=lambda: out.config(text="tabs=%d idx=%d" % (len(nb.tabs()), nb.index("current")))).pack(side="left")
root.mainloop()
