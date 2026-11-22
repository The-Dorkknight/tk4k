import tkinter as tk

root = tk.Tk()
c = tk.Canvas(root, width=300, height=200, scrollregion=(0, 0, 900, 600), bg="white")
xs = tk.Scrollbar(root, orient="horizontal", command=c.xview)
ys = tk.Scrollbar(root, orient="vertical", command=c.yview)
c.configure(xscrollcommand=xs.set, yscrollcommand=ys.set)
c.grid(row=0, column=0, sticky="nsew")
ys.grid(row=0, column=1, sticky="ns")
xs.grid(row=1, column=0, sticky="ew")
root.grid_rowconfigure(0, weight=1)
root.grid_columnconfigure(0, weight=1)
for i in range(0, 900, 100):
    for j in range(0, 600, 100):
        c.create_rectangle(i, j, i + 90, j + 90, fill="#cde")
        c.create_text(i + 45, j + 45, text="%d,%d" % (i, j))
lab = tk.Label(root, text="")
lab.grid(row=2, column=0)

def where(e):
    lab.config(text="canvas %d,%d" % (c.canvasx(e.x), c.canvasy(e.y)))

c.bind("<Motion>", where)
c.bind("<Button-1>", lambda e: c.scan_mark(e.x, e.y))
c.bind("<B1-Motion>", lambda e: c.scan_dragto(e.x, e.y, gain=1))
tk.Button(root, text="Home", command=lambda: (c.xview_moveto(0), c.yview_moveto(0))).grid(row=3, column=0)
root.mainloop()
