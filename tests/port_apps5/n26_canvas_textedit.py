import tkinter as tk

root = tk.Tk()
c = tk.Canvas(root, width=300, height=120, bg="white")
c.pack()
item = c.create_text(150, 60, text="edit me", font=("Helvetica", 18))

def key(e):
    if e.keysym == "BackSpace":
        i = c.index(item, "insert")
        if i > 0:
            c.dchars(item, i - 1)
    elif e.char and e.char.isprintable():
        c.insert(item, "insert", e.char)

c.tag_bind(item, "<Button-1>", lambda e: (c.focus_set(), c.focus(item), c.icursor(item, "end")))
c.bind("<Key>", key)
out = tk.Label(root, text="")
out.pack()
tk.Button(root, text="Read", command=lambda: out.config(text=c.itemcget(item, "text"))).pack()
tk.Button(root, text="Clear", command=lambda: c.itemconfigure(item, text="")).pack()
root.mainloop()
