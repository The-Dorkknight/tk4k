# Classic tkinter + ttk "settings / data entry" app: the most common hobby-tool shape
import tkinter as tk
from tkinter import filedialog, ttk

root = tk.Tk()
root.title("Inventory")
root.geometry("640x480")
root.minsize(400, 300)

menubar = tk.Menu(root)
fm = tk.Menu(menubar, tearoff=0)
fm.add_command(label="Open...", command=lambda: filedialog.askopenfilename())
fm.add_separator()
fm.add_command(label="Quit", command=root.destroy)
menubar.add_cascade(label="File", menu=fm)
root.config(menu=menubar)

nb = ttk.Notebook(root)
nb.pack(fill="both", expand=True, padx=8, pady=8)

f1 = ttk.Frame(nb, padding=10)
nb.add(f1, text="Item")
name = tk.StringVar(value="Widget")
qty = tk.IntVar(value=3)
kind = tk.StringVar(value="a")
urgent = tk.BooleanVar()
status = tk.StringVar(value="ready")
ttk.Label(f1, text="Name").grid(row=0, column=0, sticky="w")
e = ttk.Entry(f1, textvariable=name)
e.grid(row=0, column=1, sticky="ew")
ttk.Label(f1, text="Qty").grid(row=1, column=0, sticky="w")
ttk.Spinbox(f1, from_=0, to=99, textvariable=qty, width=6).grid(row=1, column=1, sticky="w")
ttk.Radiobutton(f1, text="Type A", variable=kind, value="a").grid(row=2, column=0)
ttk.Radiobutton(f1, text="Type B", variable=kind, value="b").grid(row=2, column=1, sticky="w")
ttk.Checkbutton(f1, text="Urgent", variable=urgent).grid(row=3, column=0, columnspan=2, sticky="w")
cb = ttk.Combobox(f1, values=["red", "green", "blue"], state="readonly")
cb.current(0)
cb.grid(row=4, column=1, sticky="ew")
cb.bind("<<ComboboxSelected>>", lambda ev: status.set(cb.get()))
f1.columnconfigure(1, weight=1)

f2 = ttk.Frame(nb)
nb.add(f2, text="List")
tree = ttk.Treeview(f2, columns=("qty",), show="headings")
tree.heading("qty", text="Qty")
tree.column("qty", width=80, anchor="e")
sb = ttk.Scrollbar(f2, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=sb.set)
tree.pack(side="left", fill="both", expand=True)
sb.pack(side="right", fill="y")
for i in range(30):
    tree.insert("", "end", values=(i,))
tree.bind("<<TreeviewSelect>>", lambda ev: status.set(str(tree.selection())))

f3 = ttk.Frame(nb)
nb.add(f3, text="Notes")
txt = tk.Text(f3, wrap="word", height=8)
txt.pack(fill="both", expand=True)
txt.insert("1.0", "Hello\nworld")
txt.tag_add("hi", "1.0", "1.5")
txt.tag_configure("hi", foreground="red")
lb = tk.Listbox(f3, height=4, selectmode="extended")
lb.pack(fill="x")
for i in range(10):
    lb.insert("end", f"row {i}")
lb.bind("<<ListboxSelect>>", lambda ev: status.set(str(lb.curselection())))

ttk.Label(root, textvariable=status, relief="sunken", anchor="w").pack(fill="x", side="bottom")
pb = ttk.Progressbar(root, maximum=100)
pb.pack(fill="x", side="bottom")


def tick(n=0):
    pb["value"] = n % 100
    status.set(f"working {n}")
    root.after(100, tick, n + 5)


name.trace_add("write", lambda *a: root.title(f"Inventory - {name.get()}"))
e.bind("<Return>", lambda ev: status.set("submitted"))
root.protocol("WM_DELETE_WINDOW", root.destroy)
root.after(200, tick)
root.after(600, lambda: name.set("Gadget"))
root.mainloop()
