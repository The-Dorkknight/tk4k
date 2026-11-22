import tkinter as tk

root = tk.Tk()
v = tk.DoubleVar(value=2.5)
log = tk.Label(root, text="")
log.pack()
s = tk.Scale(root, from_=0, to=10, resolution=0.5, orient="horizontal", length=240,
             tickinterval=2, variable=v, label="Level",
             command=lambda val: log.config(text="cmd got %s" % val))
s.pack()
vs = tk.Scale(root, from_=100, to=0, orient="vertical", length=120, showvalue=False)
vs.pack(side="left")
tk.Button(root, text="Set 7", command=lambda: s.set(7)).pack()
tk.Button(root, text="Read", command=lambda: log.config(text="get=%s var=%s" % (s.get(), v.get()))).pack()
tk.Button(root, text="Disable", command=lambda: s.config(state="disabled")).pack()
root.mainloop()
