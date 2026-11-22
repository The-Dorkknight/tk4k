import tkinter as tk

root = tk.Tk()
out = tk.Label(root, text="idle", width=36)
out.pack(padx=10, pady=10)

def pick():
    done = tk.StringVar()
    win = tk.Toplevel(root)
    win.title("Choose")
    for name in ("red", "green", "blue"):
        tk.Button(win, text=name, command=lambda n=name: done.set(n)).pack(fill="x")
    win.protocol("WM_DELETE_WINDOW", lambda: done.set("(closed)"))
    out.config(text="waiting...")
    win.wait_variable(done)
    win.destroy()
    out.config(text="you chose " + done.get())

def timed():
    flag = tk.IntVar()
    root.after(200, lambda: flag.set(1))
    out.config(text="waiting 200ms")
    root.wait_variable(flag)
    out.config(text="timer done")

tk.Button(root, text="Pick colour (wait_variable)", command=pick).pack()
tk.Button(root, text="Timed wait", command=timed).pack()
root.mainloop()
