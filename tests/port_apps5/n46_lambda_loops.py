import functools
import tkinter as tk

root = tk.Tk()
out = tk.Label(root, text="press a button")
out.pack()
row = tk.Frame(root)
row.pack()

def say(n):
    out.config(text="plain %d" % n)

for i in range(4):
    tk.Button(row, text="d%d" % i, command=lambda i=i: out.config(text="default arg %d" % i)).pack(side="left")
for i in range(4):
    tk.Button(row, text="p%d" % i, command=functools.partial(say, i)).pack(side="left")
late = []
for i in range(3):
    late.append(tk.Button(row, text="late%d" % i, command=lambda: out.config(text="late binding %d" % i)))
    late[-1].pack(side="left")

def make(prefix):
    def inner():
        out.config(text=prefix + " closure")
    return inner

tk.Button(root, text="closure", command=make("made")).pack()
root.mainloop()
