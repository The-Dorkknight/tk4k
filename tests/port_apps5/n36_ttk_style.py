import tkinter as tk
from tkinter import ttk

root = tk.Tk()
style = ttk.Style(root)
print(style.theme_names())
style.theme_use("clam")
style.configure("Big.TButton", font=("Helvetica", 16), padding=10)
style.map("Big.TButton", foreground=[("pressed", "red"), ("active", "blue")])
style.configure("Warn.TLabel", foreground="red")
ttk.Label(root, text="Styled label", style="Warn.TLabel").pack()
b = ttk.Button(root, text="Big", style="Big.TButton")
b.pack(padx=20, pady=10)
out = ttk.Label(root, text="")
out.pack()
b.config(command=lambda: out.config(text="clicked; state=%s" % (b.state(),)))
ttk.Button(root, text="Disable big", command=lambda: b.state(["disabled"])).pack()
ttk.Button(root, text="Enable big", command=lambda: b.state(["!disabled"])).pack()
root.mainloop()
