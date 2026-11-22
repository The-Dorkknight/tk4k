import tkinter as tk
from tkinter import ttk
root = tk.Tk()
nb = ttk.Notebook(root)
nb.pack(fill="both", expand=True)
def new_tab():
    f = ttk.Frame(nb)
    ttk.Label(f, text=f"tab {nb.index('end') + 1}").pack()
    nb.add(f, text=f"Tab {nb.index('end') + 1}")
    nb.select(f)
for _ in range(2):
    new_tab()
nb.bind("<<NotebookTabChanged>>", lambda e: root.title(nb.tab(nb.select(), "text")))
ttk.Button(root, text="+", command=new_tab).pack()
root.mainloop()
