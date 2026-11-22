import tkinter as tk

def update(_=None):
    try:
        bill = float(entry.get())
    except ValueError:
        bill = 0.0
    tip = bill * scale.get() / 100
    out.config(text="Tip: %.2f   Total: %.2f" % (tip, bill + tip))

root = tk.Tk()
root.title("Tip calculator")
tk.Label(root, text="Bill").pack()
entry = tk.Entry(root)
entry.pack()
scale = tk.Scale(root, from_=0, to=30, orient=tk.HORIZONTAL, label="Tip %", command=update)
scale.set(15)
scale.pack(fill=tk.X, padx=10)
out = tk.Label(root, text="")
out.pack(pady=10)
entry.bind("<KeyRelease>", update)
root.mainloop()
