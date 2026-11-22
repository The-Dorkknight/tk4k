import tkinter as tk

root = tk.Tk()
c = tk.Canvas(root, width=320, height=220, bg="white")
c.pack()
arc = c.create_arc(10, 10, 110, 110, start=30, extent=200, style="pieslice", fill="orange", tags=("shape", "arc"))
poly = c.create_polygon(150, 20, 220, 20, 190, 100, fill="lightgreen", outline="black", tags="shape")
oval = c.create_oval(230, 20, 300, 90, fill="pink", tags="shape")
line = c.create_line(10, 150, 100, 200, 200, 150, smooth=True, width=3, arrow="last")
msg = tk.Label(root, text="")
msg.pack()

def info():
    near = c.find_closest(120, 40)
    over = c.find_overlapping(0, 0, 160, 120)
    msg.config(text="closest %s overlap %s bbox %s" % (near, over, c.bbox(arc)))

def nudge():
    c.move("shape", 5, 5)
    c.itemconfigure(oval, fill="red")
    c.tag_raise(arc)

def reshape():
    c.coords(poly, 150, 30, 230, 30, 190, 120)
    c.delete(line)

tk.Button(root, text="Info", command=info).pack(side="left")
tk.Button(root, text="Nudge", command=nudge).pack(side="left")
tk.Button(root, text="Reshape", command=reshape).pack(side="left")
root.mainloop()
