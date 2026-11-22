import tkinter as tk

root = tk.Tk()
log = tk.Listbox(root, width=40, height=8)
log.pack()
e1 = tk.Entry(root)
e1.pack()
e2 = tk.Entry(root)
e2.pack()

def note(s):
    def h(ev):
        log.insert("end", s)
        log.yview("end")
    return h

e1.bind("<Key>", note("instance"))
root.bind_class("Entry", "<FocusIn>", note("class FocusIn"))
root.bind_all("<Escape>", note("all Escape"))
root.bind("<Key>", note("toplevel key"))
tk.Button(root, text="Tags of e1", command=lambda: log.insert("end", str(e1.bindtags()))).pack()
tk.Button(root, text="Unbind e1", command=lambda: e1.unbind("<Key>")).pack()
tk.Button(root, text="Focus e2", command=lambda: e2.focus_set()).pack()
tk.Button(root, text="Who has focus", command=lambda: log.insert("end", str(root.focus_get()))).pack()
root.mainloop()
