"""Hand port 2/10: tkinter Canvas -> ui.Canvas (retained items, click to clear)."""
import tk4k as ui

with ui.Window("Canvas", size=(260, 200)) as win:
    c = ui.Canvas(200, 100, bg="white")
    ui.Label("Click the canvas to clear it", dim=True)
rect = c.create_rectangle(10, 10, 50, 50, fill="red")
c.create_oval(60, 10, 90, 40, outline="blue")
c.create_line(0, 0, 200, 100, fill="green", width=2)
c.create_text(100, 80, text="TK 4K", fill="black")
c.move(rect, 5, 5)
c.bind("<Button-1>", lambda e: c.delete("all"))
if __name__ == "__main__":
    win.run()
