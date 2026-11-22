import tkinter as tk

root = tk.Tk()
outer = tk.PanedWindow(root, orient="horizontal", sashrelief="raised", width=400, height=200)
outer.pack(fill="both", expand=True)
left = tk.Listbox(outer)
for i in range(8):
    left.insert("end", "row %d" % i)
inner = tk.PanedWindow(outer, orient="vertical")
top = tk.Text(inner, height=5)
bottom = tk.Label(inner, text="bottom", bg="lightgrey")
inner.add(top, minsize=40)
inner.add(bottom, minsize=20)
outer.add(left, minsize=60)
outer.add(inner)
out = tk.Label(root, text="")
out.pack()

def report():
    out.config(text="panes=%d sash0=%s" % (len(outer.panes()), outer.sash_coord(0)))

tk.Button(root, text="Report", command=report).pack(side="left")
tk.Button(root, text="Drop bottom", command=lambda: inner.forget(bottom)).pack(side="left")
tk.Button(root, text="Move sash", command=lambda: outer.sash_place(0, 150, 0)).pack(side="left")
root.mainloop()
