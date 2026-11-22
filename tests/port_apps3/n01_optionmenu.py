import tkinter as tk
root = tk.Tk()
choice = tk.StringVar(value="red")
menu = tk.OptionMenu(root, choice, "red", "green", "blue")
menu.pack()
out = tk.Label(root, text="")
out.pack()
tk.Button(root, text="Show", command=lambda: out.config(text=choice.get())).pack()
root.mainloop()
