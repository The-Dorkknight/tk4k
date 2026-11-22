import tkinter as tk

root = tk.Tk()
depth = [0]
log = tk.Label(root, text="no windows")
log.pack(padx=20, pady=10)

def spawn(parent):
    depth[0] += 1
    n = depth[0]
    top = tk.Toplevel(parent)
    top.title("Level %d" % n)
    top.transient(parent)
    tk.Label(top, text="level %d" % n).pack(padx=20, pady=10)
    tk.Button(top, text="Deeper", command=lambda: spawn(top)).pack()
    tk.Button(top, text="Close", command=top.destroy).pack()
    top.grab_set()
    log.config(text="opened level %d" % n)
    top.focus_set()
    top.lift()

tk.Button(root, text="Open", command=lambda: spawn(root)).pack()
tk.Button(root, text="Count children", command=lambda: log.config(text="%d windows" % len([w for w in root.winfo_children() if isinstance(w, tk.Toplevel)]))).pack()
root.mainloop()
