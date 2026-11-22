import tkinter as tk
from tkinter import messagebox

def login():
    if user.get() == "admin" and pw.get() == "secret":
        messagebox.showinfo("Welcome", "Logged in as " + user.get())
    else:
        messagebox.showerror("Error", "Wrong user or password")

win = tk.Tk()
win.title("Login")
win.geometry("300x160")
tk.Label(win, text="User").pack()
user = tk.Entry(win)
user.pack()
tk.Label(win, text="Password").pack()
pw = tk.Entry(win, show="*")
pw.pack()
remember = tk.IntVar()
tk.Checkbutton(win, text="Remember me", variable=remember).pack()
tk.Button(win, text="Log in", command=login).pack(pady=8)
win.mainloop()
