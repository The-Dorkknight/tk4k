import tkinter as tk

root = tk.Tk()
iv = tk.IntVar(value=1)
dv = tk.DoubleVar(value=1.5)
bv = tk.BooleanVar(value=False)
log = tk.Text(root, height=8, width=44)
log.pack()
ids = {}

def make(name, var):
    def cb(*args):
        log.insert("end", "%s changed -> %s\n" % (name, var.get()))
        log.see("end")
    ids[name] = var.trace_add("write", cb)

make("int", iv)
make("double", dv)
make("bool", bv)
tk.Button(root, text="int+1", command=lambda: iv.set(iv.get() + 1)).pack(side="left")
tk.Button(root, text="double*2", command=lambda: dv.set(dv.get() * 2)).pack(side="left")
tk.Button(root, text="flip bool", command=lambda: bv.set(not bv.get())).pack(side="left")
tk.Button(root, text="mute int", command=lambda: iv.trace_remove("write", ids["int"])).pack(side="left")
tk.Button(root, text="info", command=lambda: log.insert("end", "traces on bool: %d\n" % len(bv.trace_info()))).pack(side="left")
root.mainloop()
