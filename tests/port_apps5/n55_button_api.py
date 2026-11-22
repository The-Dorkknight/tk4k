import tkinter as tk

root = tk.Tk()
out = tk.Label(root, text="")
out.pack()
b = tk.Button(root, text="Target", command=lambda: out.config(text="target fired"))
b.pack()

def invoke():
    r = b.invoke()
    out.config(text="invoke returned %r" % (r,))

def keys():
    out.config(text="%d options; text=%s relief=%s" % (len(b.keys()), b.cget("text"), b["relief"]))

def retarget():
    b.configure(command=lambda: out.config(text="new command"), text="Retargeted")

def conf():
    c = b.configure("text")
    out.config(text="configure('text') -> %s" % (c[-1],))

tk.Button(root, text="invoke()", command=invoke).pack()
tk.Button(root, text="keys()", command=keys).pack()
tk.Button(root, text="retarget", command=retarget).pack()
tk.Button(root, text="configure('text')", command=conf).pack()
tk.Button(root, text="flash", command=b.flash).pack()
tk.Button(root, text="relief sunken", command=lambda: b.config(relief="sunken")).pack()
root.mainloop()
