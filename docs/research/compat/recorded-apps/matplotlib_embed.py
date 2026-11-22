# Typical "matplotlib inside a tkinter window" app (the pattern from matplotlib's embedding-in-Tk example)
import tkinter as tk
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

root = tk.Tk()
root.title("Embedding in Tk")
fig = Figure(figsize=(5, 4), dpi=100)
t = np.arange(0, 3, .01)
ax = fig.add_subplot()
line, = ax.plot(t, 2 * np.sin(2 * np.pi * t))
canvas = FigureCanvasTkAgg(fig, master=root)
canvas.draw()
toolbar = NavigationToolbar2Tk(canvas, root, pack_toolbar=False)
toolbar.update()


def update(v):
    line.set_data(t, 2 * np.sin(2 * np.pi * float(v) * t))
    canvas.draw()


slider = tk.Scale(root, from_=1, to=5, orient=tk.HORIZONTAL, command=update)
tk.Button(root, text="Quit", command=root.destroy).pack(side=tk.BOTTOM)
slider.pack(side=tk.BOTTOM)
toolbar.pack(side=tk.BOTTOM, fill=tk.X)
canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
root.after(500, lambda: slider.set(3))
tk.mainloop()
