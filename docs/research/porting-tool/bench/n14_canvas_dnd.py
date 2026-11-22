import tkinter as tk
root = tk.Tk()
c = tk.Canvas(root, width=360, height=200, bg="white")
c.pack()
for i, col in enumerate(("red", "green", "blue")):
    c.create_rectangle(20 + i * 100, 50, 80 + i * 100, 110, fill=col, tags=("token",))
drag = {"item": None, "x": 0, "y": 0}
def start(e):
    drag["item"] = c.find_closest(e.x, e.y)[0]
    drag["x"], drag["y"] = e.x, e.y
def motion(e):
    c.move(drag["item"], e.x - drag["x"], e.y - drag["y"])
    drag["x"], drag["y"] = e.x, e.y
def stop(e):
    drag["item"] = None
c.tag_bind("token", "<ButtonPress-1>", start)
c.tag_bind("token", "<B1-Motion>", motion)
c.tag_bind("token", "<ButtonRelease-1>", stop)
c.tag_bind("token", "<Enter>", lambda e: c.config(cursor="hand2"))
root.mainloop()
