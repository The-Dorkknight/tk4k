# Unit converter: a typical small tkinter tool (grid form, pack bars, vars, a timer, a message box)
import tkinter as tk
from tkinter import ttk, messagebox

FACTORS = {"km": 1000.0, "m": 1.0, "cm": 0.01}

root = tk.Tk()
root.title("Unit Converter")
root.geometry("380x300")

header = tk.Label(root, text="Convert lengths", font=("Helvetica", 14, "bold"))
header.pack(side="top", pady=8)

form = tk.Frame(root)
form.pack(side="top", fill="x", padx=12)
tk.Label(form, text="Metres").grid(row=0, column=0, sticky="w")
metres = tk.StringVar(value="1500")
entry = tk.Entry(form, textvariable=metres)
entry.grid(row=0, column=1, sticky="ew")
tk.Label(form, text="Decimals").grid(row=1, column=0, sticky="w")
decimals = tk.Scale(form, from_=0, to=6, orient="horizontal")
decimals.grid(row=1, column=1, sticky="ew")
form.columnconfigure(1, weight=1)

show_cm = tk.BooleanVar(value=True)
tk.Checkbutton(root, text="Also show centimetres", variable=show_cm).pack(side="top", anchor="w", padx=12)

result = tk.Label(root, text="")
result.pack(side="top", pady=6)

busy = ttk.Progressbar(root, maximum=100)
busy.pack(side="bottom", fill="x")


def convert():
    try:
        m = float(entry.get())
    except ValueError:
        messagebox.showerror("Oops", "Please type a number")
        return
    d = int(decimals.get())
    text = f"{m / FACTORS['km']:.{d}f} km"
    if show_cm.get():
        text += f"  /  {m / FACTORS['cm']:.{d}f} cm"
    result.config(text=text)
    busy["value"] = 100


def clear():
    entry.delete(0, "end")
    result.config(text="")
    busy["value"] = 0


buttons = tk.Frame(root)
buttons.pack(side="bottom", pady=8)
tk.Button(buttons, text="Convert", command=convert).pack(side="left", padx=4)
tk.Button(buttons, text="Clear", command=clear).pack(side="left", padx=4)
tk.Button(buttons, text="Quit", command=root.destroy).pack(side="left", padx=4)

decimals.set(2)
root.after(300, convert)
root.mainloop()
