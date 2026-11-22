import tkinter as tk
from tkinter import ttk

root = tk.Tk()
root.title("Switches")
on = tk.BooleanVar(value=True)
status = ttk.Label(root, text="Lights are on")
def flip():
    status.config(text="Lights are on" if on.get() else "Lights are off")
ttk.Checkbutton(root, text="Lights", variable=on, command=flip).pack(padx=20, pady=10)
status.pack()
bar = ttk.Progressbar(root, length=200, maximum=100, value=40)
bar.pack(pady=10)
ttk.Button(root, text="More", command=lambda: bar.config(value=min(100, bar["value"] + 10))).pack()
ttk.Separator(root).pack(fill="x", pady=8)
ttk.Button(root, text="Close", command=root.quit).pack()
root.mainloop()
