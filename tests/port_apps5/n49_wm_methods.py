import tkinter as tk

root = tk.Tk()
root.wm_title("WM methods")
root.geometry("300x160+50+40")
root.minsize(200, 100)
root.resizable(True, False)
out = tk.Label(root, text="")
out.pack(pady=5)

def info():
    out.config(text="%s size=%dx%d state=%s" % (root.title(), root.winfo_width(), root.winfo_height(), root.state()))

tk.Button(root, text="Info", command=info).pack()
tk.Button(root, text="Retitle", command=lambda: root.title("Retitled")).pack()
tk.Button(root, text="Resize 360x200", command=lambda: root.geometry("360x200")).pack()
tk.Button(root, text="Topmost", command=lambda: root.attributes("-topmost", True)).pack()
tk.Button(root, text="Iconify", command=lambda: (root.iconify(), root.after(100, root.deiconify))).pack()
root.protocol("WM_DELETE_WINDOW", lambda: (out.config(text="close blocked"), None))
root.mainloop()
