import tkinter as tk
root = tk.Tk()
def only_digits(s):
    return s.isdigit() or s == ""
vcmd = (root.register(only_digits), "%P")
e = tk.Entry(root, validate="key", validatecommand=vcmd)
e.pack()
tk.Label(root, text="digits only").pack()
root.mainloop()
