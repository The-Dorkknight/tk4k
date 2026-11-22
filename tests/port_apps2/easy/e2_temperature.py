from tkinter import *

def convert():
    try:
        c = (float(f.get()) - 32) * 5 / 9
        result.set("%.1f C" % c)
    except ValueError:
        result.set("not a number")

root = Tk()
root.title("F to C")
f = StringVar()
result = StringVar()
Label(root, text="Fahrenheit:").grid(row=0, column=0, padx=5, pady=5)
Entry(root, textvariable=f, width=10).grid(row=0, column=1)
Button(root, text="Convert", command=convert).grid(row=1, column=0, columnspan=2)
Label(root, textvariable=result).grid(row=2, column=0, columnspan=2)
root.mainloop()
