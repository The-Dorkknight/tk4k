import tkinter as tk

root = tk.Tk()
sv = tk.StringVar()
pw = tk.Entry(root, show="*", textvariable=sv)
pw.pack()
ro = tk.Entry(root, state="readonly", readonlybackground="lightgrey")
ro.pack()
mirror = tk.Label(root, text="")
mirror.pack()
sv.trace_add("write", lambda *a: mirror.config(text="%d chars" % len(sv.get())))

def set_ro():
    ro.config(state="normal")
    ro.delete(0, "end")
    ro.insert(0, "locked " + sv.get())
    ro.config(state="readonly")

def reveal():
    pw.config(show="" if pw.cget("show") else "*")

tk.Button(root, text="Copy to readonly", command=set_ro).pack(side="left")
tk.Button(root, text="Reveal", command=reveal).pack(side="left")
tk.Button(root, text="Cursor end", command=lambda: (pw.focus_set(), pw.icursor("end"))).pack(side="left")
tk.Button(root, text="Index", command=lambda: mirror.config(text="idx %s" % pw.index("insert"))).pack(side="left")
root.mainloop()
