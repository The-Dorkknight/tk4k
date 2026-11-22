import tkinter as tk

root = tk.Tk()
a = tk.StringVar(value="off")
tk.Checkbutton(root, text="Switch", variable=a, onvalue="on", offvalue="off").pack(anchor="w")
size = tk.IntVar(value=2)
for i, name in enumerate(("S", "M", "L")):
    tk.Radiobutton(root, text=name, variable=size, value=i + 1, indicatoron=0, width=4).pack(side="left")
out = tk.Label(root, text="")
out.pack(side="bottom")
tk.Button(root, text="Show", command=lambda: out.config(text="%s %d" % (a.get(), size.get()))).pack(side="bottom")
tk.Button(root, text="Select L", command=lambda: size.set(3)).pack(side="bottom")
cb = tk.Checkbutton(root, text="select/deselect")
cb.pack(side="bottom")
tk.Button(root, text="cb.select()", command=cb.select).pack(side="bottom")
tk.Button(root, text="cb.toggle()", command=cb.toggle).pack(side="bottom")
root.mainloop()
