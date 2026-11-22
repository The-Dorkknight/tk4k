import tkinter as tk

class LabeledEntry(tk.Frame):
    def __init__(self, master=None, label="", **kw):
        tk.Frame.__init__(self, master, **kw)
        self.entry = tk.Entry(self)
        tk.Label(self, text=label, width=10, anchor="w").pack(side="left")
        self.entry.pack(side="left", fill="x", expand=True)

    def __getattr__(self, name):
        if name in ("get", "insert", "delete", "focus_set"):
            return getattr(self.__dict__["entry"], name)
        raise AttributeError(name)

class Form(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.fields = {}
        for name in ("Name", "Email", "City"):
            w = LabeledEntry(self, label=name)
            w.pack(fill="x", padx=5, pady=2)
            self.fields[name] = w
        self.out = tk.Label(self, text="")
        self.out.pack()
        tk.Button(self, text="Collect", command=self.collect).pack(side="left")
        tk.Button(self, text="Fill", command=self.fill).pack(side="left")

    def collect(self):
        self.out.config(text=", ".join("%s=%s" % (k, v.get()) for k, v in self.fields.items()))

    def fill(self):
        for k, v in self.fields.items():
            v.delete(0, "end")
            v.insert(0, k.lower())

root = tk.Tk()
Form(root).pack()
root.mainloop()
