import tkinter as tk

root = tk.Tk()
lb = tk.Listbox(root, selectmode="extended", height=6, exportselection=False)
for i in range(20):
    lb.insert("end", "item %02d" % i)
lb.pack(side="left")
out = tk.Label(root, text="", justify="left", width=30)
out.pack()

def report():
    sel = lb.curselection()
    out.config(text="sel=%s active=%s" % (list(sel), lb.get("active")))

def colour():
    for i in lb.curselection():
        lb.itemconfig(i, bg="lightblue")

lb.bind("<<ListboxSelect>>", lambda e: report())
tk.Button(root, text="Select 3-5", command=lambda: (lb.selection_clear(0, "end"), lb.selection_set(3, 5), report())).pack()
tk.Button(root, text="Colour", command=colour).pack()
tk.Button(root, text="Show 15", command=lambda: (lb.see(15), lb.activate(15))).pack()
tk.Button(root, text="Delete sel", command=lambda: [lb.delete(i) for i in reversed(lb.curselection())]).pack()
root.mainloop()
