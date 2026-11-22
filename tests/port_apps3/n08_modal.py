import tkinter as tk
from tkinter import ttk
root = tk.Tk()
def settings():
    win = tk.Toplevel(root)
    win.title("Settings")
    win.transient(root)
    win.grab_set()
    ttk.Label(win, text="Volume").pack(padx=20, pady=10)
    v = tk.IntVar(value=5)
    ttk.Scale(win, from_=0, to=10, variable=v).pack()
    ttk.Button(win, text="Close", command=win.destroy).pack(pady=10)
    root.wait_window(win)
    print("closed")
tk.Button(root, text="Settings...", command=settings).pack(padx=30, pady=30)
root.mainloop()
