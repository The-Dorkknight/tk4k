import tkinter as tk

root = tk.Tk(className="Awkward")
root.option_add("*Label.foreground", "darkgreen")
root.option_add("*Button.background", "lightyellow")
root.option_add("*Font", "Courier 12")
tk.Label(root, text="Styled via option database").pack(padx=10, pady=5)
b = tk.Button(root, text="Button")
b.pack(pady=5)
out = tk.Label(root, text="")
out.pack()

def show():
    out.config(text="get=%s class=%s" % (root.option_get("foreground", "Label"), root.winfo_class()))

tk.Button(root, text="Option get", command=show).pack()
root.mainloop()
