import tkinter as tk
from tkinter import ttk
root = tk.Tk()
tree = ttk.Treeview(root, columns=("n",), selectmode="extended")
tree.heading("#0", text="Name")
tree.heading("n", text="N")
tree.tag_configure("odd", background="#eeeeee")
for i in range(5):
    tree.insert("", "end", text="row %d" % i, values=(i,), tags=("odd",) if i % 2 else ())
sb = ttk.Scrollbar(root, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=sb.set)
tree.pack(side="left", fill="both", expand=True)
sb.pack(side="right", fill="y")
tree.bind("<Double-1>", lambda e: print(tree.selection()))
root.mainloop()
