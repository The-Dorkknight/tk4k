import tkinter as tk
from tkinter import ttk, messagebox
root = tk.Tk()
pb = ttk.Progressbar(root, length=240, mode="determinate", maximum=50)
pb.pack(padx=20, pady=20)
state = {"running": True}
def tick():
    if not state["running"]:
        return
    pb["value"] += 1
    if pb["value"] >= 50:
        messagebox.showinfo("Done", "Finished")
        return
    root.after(20, tick)
def stop():
    state["running"] = False
ttk.Button(root, text="Stop", command=stop).pack()
root.protocol("WM_DELETE_WINDOW", lambda: (stop(), root.destroy()))
root.event_generate("<<Started>>")
tick()
root.mainloop()
