import tkinter as tk

root = tk.Tk()
sv = tk.StringVar(value="mon")
days = tk.Spinbox(root, values=("mon", "tue", "wed", "thu", "fri"), textvariable=sv, wrap=True, width=6)
days.pack()
num = tk.Spinbox(root, from_=0, to=1, increment=0.25, format="%.2f", width=6)
num.pack()
out = tk.Label(root, text="")
out.pack()
cnt = [0]

def stepped():
    cnt[0] += 1
    out.config(text="stepped %d, day=%s" % (cnt[0], sv.get()))

days.config(command=stepped)
tk.Button(root, text="Read", command=lambda: out.config(text="%s / %s" % (days.get(), num.get()))).pack()
tk.Button(root, text="Up", command=lambda: days.invoke("buttonup")).pack()
root.mainloop()
