import tkinter as tk
from tkinter import scrolledtext

class ScrollFrame(tk.Frame):
    def __init__(self, master, **kw):
        super().__init__(master, **kw)
        self.canvas = tk.Canvas(self, width=260, height=140, highlightthickness=0)
        self.vsb = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.vsb.set)
        self.vsb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner = tk.Frame(self.canvas)
        self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-e.delta / 120), "units"))

root = tk.Tk()
sf = ScrollFrame(root)
sf.pack()
for i in range(30):
    tk.Button(sf.inner, text="row button %d" % i, command=lambda i=i: log.insert("end", "row %d\n" % i)).pack(fill="x")
log = scrolledtext.ScrolledText(root, width=36, height=4)
log.pack()
root.mainloop()
