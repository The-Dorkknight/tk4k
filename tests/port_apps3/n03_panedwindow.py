import tkinter as tk
from tkinter import ttk
root = tk.Tk()
pw = ttk.PanedWindow(root, orient=tk.HORIZONTAL)
pw.pack(fill=tk.BOTH, expand=True)
left = ttk.Frame(pw)
right = ttk.Frame(pw)
pw.add(left, weight=1)
pw.add(right, weight=3)
ttk.Label(left, text="Files").pack()
ttk.Label(right, text="Editor").pack()
root.mainloop()
