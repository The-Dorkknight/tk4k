import tkinter as tk
import time

root = tk.Tk()
lbl = tk.Label(root, text="--:--:--", font=("Courier", 20))
lbl.pack()
state = {"job": None, "n": 0}

def tick():
    state["n"] += 1
    lbl.config(text="%s #%d" % (time.strftime("%H:%M:%S"), state["n"]))
    state["job"] = root.after(1000, tick)

def start():
    if state["job"] is None:
        tick()

def stop():
    if state["job"] is not None:
        root.after_cancel(state["job"])
        state["job"] = None

tk.Button(root, text="Start", command=start).pack(side="left")
tk.Button(root, text="Stop", command=stop).pack(side="left")
tk.Button(root, text="Once in 50ms", command=lambda: root.after(50, lambda: lbl.config(text="once"))).pack(side="left")
tk.Button(root, text="Idle", command=lambda: root.after_idle(lambda: lbl.config(text="idle ran"))).pack(side="left")
root.mainloop()
