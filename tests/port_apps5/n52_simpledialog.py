import tkinter as tk
from tkinter import simpledialog

class PairDialog(simpledialog.Dialog):
    def body(self, master):
        tk.Label(master, text="First").grid(row=0, column=0)
        tk.Label(master, text="Second").grid(row=1, column=0)
        self.e1 = tk.Entry(master)
        self.e2 = tk.Entry(master)
        self.e1.grid(row=0, column=1)
        self.e2.grid(row=1, column=1)
        return self.e1

    def validate(self):
        try:
            self.vals = (int(self.e1.get()), int(self.e2.get()))
            return True
        except ValueError:
            return False

    def apply(self):
        self.result = self.vals

root = tk.Tk()
out = tk.Label(root, text="nothing yet")
out.pack(padx=20, pady=10)

def ask():
    d = PairDialog(root, title="Two numbers")
    out.config(text="result=%s" % (d.result,))

tk.Button(root, text="Ask pair", command=ask).pack()
tk.Button(root, text="Ask int", command=lambda: out.config(text=str(simpledialog.askinteger("N", "Number?", parent=root, minvalue=1, maxvalue=9)))).pack()
root.mainloop()
