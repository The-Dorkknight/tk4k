import tkinter as tk
root = tk.Tk()
label = tk.Label(root, text="press a key", font=("Arial", 20))
label.pack(padx=40, pady=40)
def on_key(event):
    label.config(text="key: " + event.keysym)
root.bind("<Key>", on_key)
root.bind("<Escape>", lambda e: root.destroy())
root.focus_set()
root.mainloop()
