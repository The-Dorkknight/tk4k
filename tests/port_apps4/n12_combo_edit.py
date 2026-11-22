import tkinter as tk
from tkinter import ttk
root = tk.Tk()
city = tk.StringVar()
cb = ttk.Combobox(root, textvariable=city, values=["London", "Leeds", "Bristol"])
cb.pack(padx=20, pady=20)
cb.bind("<<ComboboxSelected>>", lambda e: out.config(text="picked " + city.get()))
ro = ttk.Combobox(root, values=["a", "b"], state="readonly")
ro.current(0)
ro.pack()
out = ttk.Label(root, text="")
out.pack()
root.mainloop()
