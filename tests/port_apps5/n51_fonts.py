import tkinter as tk
import tkinter.font as tkfont

root = tk.Tk()
f = tkfont.Font(family="Helvetica", size=14, weight="bold")
lab = tk.Label(root, text="Resizable font", font=f)
lab.pack(padx=10, pady=10)
out = tk.Label(root, text="")
out.pack()

def bigger():
    f.configure(size=f.cget("size") + 4)

def measure():
    out.config(text="width=%d linespace=%d" % (f.measure("Resizable font"), f.metrics("linespace")))

def families():
    out.config(text="%d families" % len(tkfont.families()))

tk.Button(root, text="Bigger", command=bigger).pack(side="left")
tk.Button(root, text="Measure", command=measure).pack(side="left")
tk.Button(root, text="Italic", command=lambda: f.configure(slant="italic")).pack(side="left")
tk.Button(root, text="Families", command=families).pack(side="left")
tk.Button(root, text="Default font", command=lambda: out.config(text=str(tkfont.nametofont("TkDefaultFont").actual()["family"]))).pack(side="left")
root.mainloop()
