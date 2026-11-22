import tkinter as tk

root = tk.Tk()
root.title("Grid spans")
tk.Label(root, text="Title spans three", bg="lightblue").grid(row=0, column=0, columnspan=3, sticky="ew")
tk.Label(root, text="Tall", bg="lightgreen").grid(row=1, column=0, rowspan=2, sticky="ns")
tk.Button(root, text="A").grid(row=1, column=1, sticky="nsew")
tk.Button(root, text="B").grid(row=1, column=2, sticky="nsew")
wide = tk.Button(root, text="Wide button")
wide.grid(row=2, column=1, columnspan=2, sticky="ew", padx=4, pady=4)
root.grid_columnconfigure(1, weight=1)
root.grid_columnconfigure(2, weight=2)
root.grid_rowconfigure(1, weight=1)
state = {"shown": True}

def toggle():
    if state["shown"]:
        wide.grid_remove()
    else:
        wide.grid()
    state["shown"] = not state["shown"]

tk.Button(root, text="Toggle wide", command=toggle).grid(row=3, column=0, columnspan=3)
root.mainloop()
