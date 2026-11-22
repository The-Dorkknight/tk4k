import tkinter as tk


class App(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        tk.Label(self, text="hi").pack()


root = tk.Tk()
App(root).pack()
root.mainloop()
