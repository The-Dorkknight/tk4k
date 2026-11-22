# Canvas animation + keyboard: the "small game / visualiser" shape
import tkinter as tk, random
root = tk.Tk(); root.title("Bounce"); c = tk.Canvas(root, width=400, height=300, bg="black", highlightthickness=0); c.pack()
balls = [(c.create_oval(10, 10, 30, 30, fill=random.choice(["red", "gold", "cyan"])), random.choice([-4, 4]), random.choice([-3, 3])) for _ in range(8)]
pad = c.create_rectangle(170, 280, 230, 290, fill="white"); score = c.create_text(10, 10, anchor="nw", fill="white", text="0", font=("Helvetica", 14))
c.create_line(0, 150, 400, 150, fill="gray30", dash=(4, 2)); c.create_polygon(5, 295, 15, 285, 25, 295, fill="green")
def step():
    for i, (b, dx, dy) in enumerate(balls):
        x1, y1, x2, y2 = c.coords(b)
        if x1 + dx < 0 or x2 + dx > 400: dx = -dx
        if y1 + dy < 0 or y2 + dy > 300: dy = -dy
        c.move(b, dx, dy); balls[i] = (b, dx, dy)
    c.itemconfig(score, text=str(len(c.find_overlapping(*c.coords(pad)))))
    root.after(16, step)
root.bind("<Left>", lambda e: c.move(pad, -15, 0)); root.bind("<Right>", lambda e: c.move(pad, 15, 0))
c.bind("<B1-Motion>", lambda e: c.coords(pad, e.x - 30, 280, e.x + 30, 290)); c.tag_bind(pad, "<Enter>", lambda e: c.itemconfig(pad, fill="yellow"))
step(); root.mainloop()
