import tkinter as tk

root = tk.Tk()
root.geometry("320x220")
box = tk.Frame(root, bg="lightyellow", relief="sunken", bd=2)
box.place(relx=0.1, rely=0.1, relwidth=0.8, relheight=0.5)
tk.Label(box, text="inside").place(relx=0.5, rely=0.5, anchor="center")
btn = tk.Button(root, text="Corner")
btn.place(relx=1.0, rely=1.0, anchor="se", x=-5, y=-5)
state = tk.Label(root, text="")
state.place(x=10, y=190)

def move():
    info = btn.place_info()
    state.config(text="relx=%s" % info.get("relx"))
    btn.place_configure(relx=0.5, rely=0.8, anchor="center")

btn.config(command=move)
root.mainloop()
