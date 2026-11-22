import tkinter as tk
from tkinter import ttk

root = tk.Tk()
det = ttk.Progressbar(root, orient="horizontal", length=240, mode="determinate", maximum=50)
det.pack(padx=10, pady=5)
ind = ttk.Progressbar(root, mode="indeterminate", length=240)
ind.pack(padx=10, pady=5)
ttk.Separator(root, orient="horizontal").pack(fill="x", pady=4)
lbl = ttk.Label(root, text="0")
lbl.pack()

def step():
    det.step(5)
    lbl.config(text=str(det["value"]))

def toggle():
    if getattr(toggle, "on", False):
        ind.stop()
    else:
        ind.start(20)
    toggle.on = not getattr(toggle, "on", False)

ttk.Button(root, text="Step", command=step).pack()
ttk.Button(root, text="Start/Stop busy", command=toggle).pack()
ttk.Button(root, text="Reset", command=lambda: det.configure(value=0)).pack()
ttk.Sizegrip(root).pack(side="right", anchor="se")
root.mainloop()
