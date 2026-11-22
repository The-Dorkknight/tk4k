import tkinter as tk

root = tk.Tk()
frm = tk.Frame(root, name="holder")
frm.pack()
tk.Label(frm, text="L", name="lab").pack()
tk.Button(frm, text="B", name="btn").pack()
out = tk.Text(root, width=50, height=8)
out.pack()

def dump():
    out.delete("1.0", "end")
    for w in frm.winfo_children():
        out.insert("end", "%s %s %s mapped=%s\n" % (w.winfo_class(), str(w), w.winfo_name(), bool(w.winfo_ismapped())))
    out.insert("end", "children=%s\n" % sorted(frm.children))
    out.insert("end", "parent is root: %s\n" % (frm.master is root))
    out.insert("end", "top=%s\n" % frm.winfo_toplevel().winfo_class())

def nth():
    w = root.nametowidget(".holder.lab")
    w.config(text="found by name")

tk.Button(root, text="Dump", command=dump).pack(side="left")
tk.Button(root, text="nametowidget", command=nth).pack(side="left")
tk.Button(root, text="Destroy children", command=lambda: [w.destroy() for w in frm.winfo_children()]).pack(side="left")
root.mainloop()
