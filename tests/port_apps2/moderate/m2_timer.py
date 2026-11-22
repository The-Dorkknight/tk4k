import tkinter as tk
import time


class Stopwatch:
    def __init__(self, root):
        self.root = root
        self.running = False
        self.start = 0.0
        self.elapsed = 0.0
        root.title("Stopwatch")
        self.display = tk.Label(root, text="00:00.0", font=("Courier", 32))
        self.display.pack(padx=20, pady=10)
        row = tk.Frame(root)
        row.pack()
        self.go = tk.Button(row, text="Start", width=8, command=self.toggle)
        self.go.pack(side=tk.LEFT, padx=4)
        tk.Button(row, text="Reset", width=8, command=self.reset).pack(side=tk.LEFT, padx=4)
        root.bind("<space>", lambda e: self.toggle())
        self.tick()

    def toggle(self):
        if self.running:
            self.elapsed += time.time() - self.start
            self.go.config(text="Start")
        else:
            self.start = time.time()
            self.go.config(text="Stop")
        self.running = not self.running

    def reset(self):
        self.running = False
        self.elapsed = 0.0
        self.go.config(text="Start")

    def tick(self):
        t = self.elapsed + (time.time() - self.start if self.running else 0)
        self.display.config(text="%02d:%04.1f" % (t // 60, t % 60))
        self.root.after(100, self.tick)


root = tk.Tk()
Stopwatch(root)
root.mainloop()
