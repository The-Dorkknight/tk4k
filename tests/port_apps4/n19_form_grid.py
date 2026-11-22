import tkinter as tk
import tkinter.font as tkfont
root = tk.Tk()
big = tkfont.Font(family="Helvetica", size=14, weight="bold")
tk.Label(root, text="Sign up", font=big).grid(row=0, column=0, columnspan=2, pady=6)
tk.Label(root, text="Name").grid(row=1, column=0, sticky="e")
tk.Entry(root).grid(row=1, column=1, sticky="ew")
tk.Label(root, text="Plan").grid(row=2, column=0, sticky="ne")
plan = tk.StringVar(value="free")
box = tk.Frame(root)
box.grid(row=2, column=1, sticky="w")
for p in ("free", "pro"):
    tk.Radiobutton(box, text=p, value=p, variable=plan).pack(anchor="w")
news = tk.BooleanVar()
tk.Checkbutton(root, text="Newsletter", variable=news).grid(row=3, column=1, sticky="w")
tk.Text(root, height=4, width=20).grid(row=1, column=2, rowspan=3, sticky="nsew")
root.columnconfigure(1, weight=1)
root.wm_attributes("-topmost", True)
root.mainloop()
