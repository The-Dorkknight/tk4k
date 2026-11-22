import tkinter as tk

root = tk.Tk()
t = tk.Text(root, undo=True, width=40, height=6)
t.pack()
info = tk.StringVar(value="clean")
tk.Label(root, textvariable=info).pack()

def mark():
    info.set("modified" if t.edit_modified() else "clean")

def do_undo():
    try:
        t.edit_undo()
    except tk.TclError:
        info.set("nothing to undo")

def do_redo():
    try:
        t.edit_redo()
    except tk.TclError:
        info.set("nothing to redo")

t.bind("<<Modified>>", lambda e: mark())
f = tk.Frame(root)
f.pack()
tk.Button(f, text="Insert", command=lambda: t.insert("end", "hello ")).pack(side="left")
tk.Button(f, text="Undo", command=do_undo).pack(side="left")
tk.Button(f, text="Redo", command=do_redo).pack(side="left")
tk.Button(f, text="Reset", command=lambda: (t.edit_reset(), t.edit_modified(False), mark())).pack(side="left")
root.mainloop()
