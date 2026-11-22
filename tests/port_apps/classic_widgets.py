# Beginner-style classic tkinter app (tk.* widgets only, no ttk): the most common shape in tutorials
import tkinter as tk
from tkinter import messagebox, ttk

root = tk.Tk()
root.title("Tip Calculator")
root.geometry("420x430")

tk.Label(root, text="Tip Calculator", font=("Helvetica", 14, "bold")).pack(pady=(12, 4))
frm = tk.Frame(root)
frm.pack(padx=12, pady=6, fill="x")
tk.Label(frm, text="Bill amount").grid(row=0, column=0, sticky="w", pady=3)
bill = tk.Entry(frm)
bill.insert(0, "42.50")
bill.grid(row=0, column=1, sticky="ew", pady=3)
tk.Label(frm, text="Tip %").grid(row=1, column=0, sticky="w", pady=3)
tip = tk.Scale(frm, from_=0, to=30, orient="horizontal")
tip.set(12)
tip.grid(row=1, column=1, sticky="ew")
tk.Label(frm, text="People").grid(row=2, column=0, sticky="w", pady=3)
people = tk.Spinbox(frm, from_=1, to=20, width=5)
people.grid(row=2, column=1, sticky="w", pady=3)
frm.columnconfigure(1, weight=1)
roundup = tk.BooleanVar(value=True)
tk.Checkbutton(root, text="Round up", variable=roundup).pack(anchor="w", padx=12)
mode = tk.StringVar(value="split")
row = tk.Frame(root)
row.pack(anchor="w", padx=12)
tk.Radiobutton(row, text="Split evenly", variable=mode, value="split").pack(side="left")
tk.Radiobutton(row, text="One payer", variable=mode, value="one").pack(side="left")
result = tk.StringVar(value="")
tk.Label(root, textvariable=result, font=("Helvetica", 12)).pack(pady=6)
guide = ttk.LabeledScale(root, from_=0, to=20)   # a widget TK 4K does not have: stays a placeholder
guide.pack()
panes = tk.PanedWindow(root)
panes.pack()


def calc():
    try:
        total = float(bill.get()) * (1 + tip.get() / 100)
    except ValueError:
        messagebox.showerror("Oops", "Bill must be a number")
        return
    each = total / (int(people.get()) if mode.get() == "split" else 1)
    result.set(f"Each pays {each:.2f}")
    history.insert("end", f"{bill.get()} @ {tip.get()}% -> {each:.2f}")


btns = tk.Frame(root)
btns.pack(pady=4)
tk.Button(btns, text="Calculate", command=calc).pack(side="left", padx=4)
tk.Button(btns, text="Clear", command=lambda: history.delete(0, "end")).pack(side="left", padx=4)
lf = tk.Frame(root)
lf.pack(fill="both", expand=True, padx=12, pady=8)
history = tk.Listbox(lf, height=5)
sb = tk.Scrollbar(lf, command=history.yview)
history.configure(yscrollcommand=sb.set)
history.pack(side="left", fill="both", expand=True)
sb.pack(side="right", fill="y")
menubar = tk.Menu(root)
m = tk.Menu(menubar, tearoff=0)
m.add_command(label="Calculate", command=calc)
m.add_command(label="Quit", command=root.destroy)
menubar.add_cascade(label="File", menu=m)
root.config(menu=menubar)
calc()
root.mainloop()
