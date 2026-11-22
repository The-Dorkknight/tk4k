import tkinter as tk
from tkinter import ttk, messagebox


class FormApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Contact form")
        self.geometry("420x300")
        self.name = tk.StringVar()
        self.email = tk.StringVar()
        self.news = tk.BooleanVar()
        self.status = tk.StringVar(value="Ready")
        self.build()

    def build(self):
        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)
        ttk.Label(frm, text="Name").grid(row=0, column=0, sticky="w")
        ttk.Entry(frm, textvariable=self.name).grid(row=0, column=1, sticky="ew", padx=6, pady=3)
        ttk.Label(frm, text="Email").grid(row=1, column=0, sticky="w")
        ttk.Entry(frm, textvariable=self.email).grid(row=1, column=1, sticky="ew", padx=6, pady=3)
        ttk.Checkbutton(frm, text="Send me news", variable=self.news).grid(row=2, column=1, sticky="w")
        frm.columnconfigure(1, weight=1)
        box = ttk.LabelFrame(frm, text="Actions", padding=8)
        box.grid(row=3, column=0, columnspan=2, sticky="ew", pady=10)
        ttk.Button(box, text="Save", command=self.save).pack(side="left")
        ttk.Button(box, text="Clear", command=self.clear).pack(side="left", padx=6)
        ttk.Label(self, textvariable=self.status, relief="sunken", anchor="w").pack(fill="x", side="bottom")

    def save(self):
        if "@" not in self.email.get():
            messagebox.showwarning("Check", "That does not look like an email")
            return
        self.status.set("Saved " + self.name.get())

    def clear(self):
        self.name.set("")
        self.email.set("")
        self.status.set("Cleared")


if __name__ == "__main__":
    FormApp().mainloop()
