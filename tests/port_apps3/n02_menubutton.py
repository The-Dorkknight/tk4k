import tkinter as tk
root = tk.Tk()
mb = tk.Menubutton(root, text="Options", relief=tk.RAISED)
m = tk.Menu(mb, tearoff=0)
m.add_command(label="One", command=lambda: print(1))
m.add_checkbutton(label="Two")
mb.config(menu=m)
mb.pack()
root.mainloop()
