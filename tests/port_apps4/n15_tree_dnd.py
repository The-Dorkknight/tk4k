import tkinter as tk
from tkinter import ttk
root = tk.Tk()
tree = ttk.Treeview(root, columns=("size",), height=8)
tree.heading("#0", text="Item")
tree.heading("size", text="Size")
docs = tree.insert("", "end", text="Documents", open=True)
for n in ("a.txt", "b.txt", "c.txt"):
    tree.insert(docs, "end", text=n, values=("1 KB",))
tree.pack(fill="both", expand=True)
def on_press(e):
    tree._drag = tree.identify_row(e.y)
def on_release(e):
    target = tree.identify_row(e.y)
    if getattr(tree, "_drag", "") and target and target != tree._drag:
        tree.move(tree._drag, tree.parent(target), tree.index(target))
tree.bind("<ButtonPress-1>", on_press)
tree.bind("<ButtonRelease-1>", on_release)
root.mainloop()
