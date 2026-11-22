import tkinter as tk

root = tk.Tk()
root.title("Layout")
root.geometry("480x260")
root.minsize(300, 200)

toolbar = tk.Frame(root, bd=1, relief=tk.RAISED)
toolbar.pack(side=tk.TOP, fill=tk.X)
for name in ("New", "Open", "Save"):
    tk.Button(toolbar, text=name, relief=tk.FLAT).pack(side=tk.LEFT, padx=2, pady=2)

status = tk.Label(root, text="Ready", bd=1, relief=tk.SUNKEN, anchor=tk.W)
status.pack(side=tk.BOTTOM, fill=tk.X)

side = tk.Frame(root, width=120, bg="#dddddd")
side.pack(side=tk.LEFT, fill=tk.Y)
tk.Label(side, text="Sidebar", bg="#dddddd").pack(pady=6)
tk.Button(side, text="One", command=lambda: status.config(text="One")).pack(fill=tk.X, padx=6)
tk.Button(side, text="Two", command=lambda: status.config(text="Two")).pack(fill=tk.X, padx=6, pady=4)

main = tk.Frame(root)
main.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
tk.Label(main, text="Main area", font=("Helvetica", 16)).pack(expand=True)
root.mainloop()
