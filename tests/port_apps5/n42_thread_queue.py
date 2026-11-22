import queue
import threading
import time
import tkinter as tk
from tkinter import ttk

root = tk.Tk()
q = queue.Queue()
bar = ttk.Progressbar(root, maximum=10, length=200)
bar.pack(padx=10, pady=10)
out = tk.Label(root, text="idle")
out.pack()

def worker():
    for i in range(1, 11):
        time.sleep(0.05)
        q.put(("step", i))
    q.put(("done", None))

def poll():
    try:
        while True:
            kind, val = q.get_nowait()
            if kind == "step":
                bar["value"] = val
                out.config(text="step %d" % val)
            else:
                out.config(text="finished")
                go.config(state="normal")
    except queue.Empty:
        pass
    root.after(50, poll)

def launch():
    go.config(state="disabled")
    threading.Thread(target=worker, daemon=True).start()

go = tk.Button(root, text="Go", command=launch)
go.pack()
poll()
root.mainloop()
