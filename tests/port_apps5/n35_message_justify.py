import tkinter as tk

root = tk.Tk()
m = tk.Message(root, text="A Message widget wraps long text to an aspect ratio rather than a width.", aspect=200, justify="center", relief="groove", padx=8, pady=8)
m.pack(padx=10, pady=10)
lab = tk.Label(root, text="Label with wraplength wraps at a pixel width and can be right justified.", wraplength=180, justify="right", anchor="e")
lab.pack(fill="x")
def grow():
    lab.config(wraplength=lab.cget("wraplength") + 40)
tk.Button(root, text="Wider wrap", command=grow).pack()
tk.Button(root, text="Change text", command=lambda: m.config(text="Short.")).pack()
root.mainloop()
