import tkinter as tk

root = tk.Tk()
f = tk.Frame(root, bd=2, relief="groove")
f.pack(padx=10, pady=10)
for i in range(3):
    tk.Label(f, text="cell %d" % i).grid(row=i // 2, column=i % 2, padx=3, pady=3)
p = tk.Label(root, text="packed", bg="lightyellow")
p.pack(fill="x", padx=4)
out = tk.Label(root, text="", justify="left")
out.pack()

def info():
    pi = p.pack_info()
    gi = f.grid_slaves()[0].grid_info()
    out.config(text="pack fill=%s side=%s\ngrid row=%s col=%s\nsize=%s slaves=%d" % (pi["fill"], pi["side"], gi["row"], gi["column"], f.grid_size(), len(f.grid_slaves())))

tk.Button(root, text="Info", command=info).pack(side="left")
tk.Button(root, text="Forget packed", command=p.pack_forget).pack(side="left")
tk.Button(root, text="Repack", command=lambda: p.pack(fill="x", padx=4)).pack(side="left")
tk.Button(root, text="No propagate", command=lambda: f.grid_propagate(False)).pack(side="left")
root.mainloop()
