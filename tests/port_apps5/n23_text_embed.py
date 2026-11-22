import tkinter as tk

root = tk.Tk()
t = tk.Text(root, width=44, height=8)
t.pack()
t.insert("end", "Click the embedded button: ")
count = [0]

def clicked():
    count[0] += 1
    t.insert("end", "\nclicked %d" % count[0])

b = tk.Button(t, text="Embedded", command=clicked)
t.window_create("end", window=b)
t.insert("end", "\n")
t.tag_configure("link", foreground="blue", underline=True)
t.insert("end", "a link", "link")
t.tag_bind("link", "<Button-1>", lambda e: t.insert("end", "\nlink followed"))
t.tag_bind("link", "<Enter>", lambda e: t.config(cursor="hand2"))
t.tag_bind("link", "<Leave>", lambda e: t.config(cursor=""))
t.config(state="disabled")
root.mainloop()
