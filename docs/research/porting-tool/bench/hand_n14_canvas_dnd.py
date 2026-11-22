import tk4k as ui
with ui.Window("dnd", size=(420, 280)) as root:
    c = ui.Canvas(360, 200, bg="white")
for i, col in enumerate(("red", "green", "blue")):
    c.create_rectangle(20 + i * 100, 50, 80 + i * 100, 110, fill=col, tags=("token",))
drag = {"item": None, "x": 0, "y": 0}
def start(e):
    drag.update(item=c.find_closest(e.x, e.y)[0], x=e.x, y=e.y)
def motion(e):
    c.move(drag["item"], e.x - drag["x"], e.y - drag["y"])
    drag.update(x=e.x, y=e.y)
c.tag_bind("token", "<ButtonPress-1>", start)
c.tag_bind("token", "<B1-Motion>", motion)
root.run()
