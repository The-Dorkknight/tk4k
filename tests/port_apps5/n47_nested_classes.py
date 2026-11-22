import tkinter as tk

class App:
    class Panel(tk.Frame):
        count = 0
        def __init__(self, master, title):
            super().__init__(master, relief="ridge", bd=2)
            App.Panel.count += 1
            tk.Label(self, text=title).pack()
            self.value = tk.IntVar(value=0)
            tk.Button(self, text="+", command=self.bump).pack()
            tk.Label(self, textvariable=self.value).pack()

        def bump(self):
            self.value.set(self.value.get() + 1)

    @staticmethod
    def hello():
        return "static ok"

    @property
    def total(self):
        return sum(p.value.get() for p in self.panels)

    def __init__(self, root):
        self.panels = [App.Panel(root, "P%d" % i) for i in range(3)]
        for p in self.panels:
            p.pack(side="left", padx=4, pady=4)
        self.lab = tk.Label(root, text=self.hello())
        self.lab.pack(side="bottom")
        tk.Button(root, text="Total", command=lambda: self.lab.config(text="total %d of %d" % (self.total, App.Panel.count))).pack(side="bottom")

root = tk.Tk()
App(root)
root.mainloop()
