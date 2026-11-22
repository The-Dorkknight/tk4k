import tkinter as tk
from tkinter import ttk, messagebox


class Counter(ttk.Frame):
    def __init__(self, master, title):
        super().__init__(master, padding=6, relief="groove")
        self.n = tk.IntVar(value=0)
        ttk.Label(self, text=title).pack()
        ttk.Label(self, textvariable=self.n, font=("Arial", 20)).pack()
        ttk.Button(self, text="+", command=lambda: self.n.set(self.n.get() + 1)).pack(side="left", expand=True)
        ttk.Button(self, text="-", command=lambda: self.n.set(self.n.get() - 1)).pack(side="left", expand=True)


class App:
    def __init__(self, root):
        self.root = root
        root.title("Score keeper")
        root.protocol("WM_DELETE_WINDOW", self.on_close)
        top = ttk.Frame(root)
        top.pack(fill="both", expand=True, padx=8, pady=8)
        self.counters = []
        for i, name in enumerate(["Home", "Away", "Fouls"]):
            c = Counter(top, name)
            c.grid(row=0, column=i, padx=4, sticky="nsew")
            top.columnconfigure(i, weight=1)
            self.counters.append(c)
        ttk.Button(root, text="Reset all", command=self.reset).pack(pady=6)
        self.total = tk.StringVar()
        ttk.Label(root, textvariable=self.total).pack()
        for c in self.counters:
            c.n.trace_add("write", self.update_total)
        self.update_total()

    def update_total(self, *_):
        self.total.set("Total points: %d" % (self.counters[0].n.get() + self.counters[1].n.get()))

    def reset(self):
        for c in self.counters:
            c.n.set(0)

    def on_close(self):
        if messagebox.askokcancel("Quit", "Quit the score keeper?"):
            self.root.destroy()


root = tk.Tk()
App(root)
root.mainloop()
