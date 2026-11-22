import tkinter as tk
root = tk.Tk()
c = tk.Canvas(root, width=300, height=120, bg="black")
c.pack()
ball = c.create_oval(10, 40, 40, 70, fill="yellow", tags="ball")
dx = 4
def step():
    global dx
    x1, y1, x2, y2 = c.coords(ball)
    if x2 >= 300 or x1 <= 0:
        dx = -dx
    c.move("ball", dx, 0)
    root.after(30, step)
c.tag_bind("ball", "<Button-1>", lambda e: c.itemconfig(ball, fill="red"))
step()
root.mainloop()
