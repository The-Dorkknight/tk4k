import tkinter as tk

count = 0

def bump():
    global count
    count += 1
    label.config(text="Clicked %d times" % count)

root = tk.Tk()
root.title("Counter")
label = tk.Label(root, text="Clicked 0 times", font=("Arial", 14))
label.pack(pady=10)
tk.Button(root, text="Click me", command=bump).pack()
tk.Button(root, text="Quit", command=root.destroy).pack(pady=5)
root.mainloop()
