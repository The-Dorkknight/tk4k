import tkinter as tk

root = tk.Tk()
out = tk.Text(root, width=48, height=10)
out.pack()
ent = tk.Entry(root)
ent.pack()

def show(tag):
    def h(e):
        out.insert("end", "%s keysym=%r char=%r x=%s y=%s state=%s delta=%s\n" % (tag, e.keysym, e.char, e.x, e.y, e.state, getattr(e, "delta", None)))
        out.see("end")
    return h

ent.bind("<Key>", show("key"))
ent.bind("<Return>", show("return"))
ent.bind("<Shift-KeyPress-A>", show("shiftA"))
out.bind("<Button-1>", show("click"))
out.bind("<Double-Button-1>", show("double"))
out.bind("<MouseWheel>", show("wheel"))
out.bind("<Button-4>", show("up"))
out.bind("<Control-Button-1>", show("ctrl-click"))
tk.Button(root, text="Clear", command=lambda: out.delete("1.0", "end")).pack()
tk.Button(root, text="Fake key", command=lambda: (ent.focus_set(), ent.event_generate("<Key>", keysym="x"))).pack()
root.mainloop()
