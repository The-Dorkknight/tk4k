import tkinter as tk
WORDS = ["apple", "apricot", "banana", "blueberry", "cherry", "grape"]
root = tk.Tk()
q = tk.StringVar()
tk.Entry(root, textvariable=q).pack(fill="x")
lb = tk.Listbox(root)
lb.pack(fill="both", expand=True)
def refresh(*_):
    lb.delete(0, tk.END)
    for w in WORDS:
        if q.get().lower() in w:
            lb.insert(tk.END, w)
q.trace_add("write", refresh)
refresh()
root.mainloop()
