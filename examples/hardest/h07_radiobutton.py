"""Hand port 7/10: tkinter Radiobutton -> ui.Radio (one shared Var)."""
import tk4k as ui

v = ui.Var("a")
with ui.Window("Radiobutton", size=(280, 190)) as win:
    ui.Radio("A", "a", var=v)
    ui.Radio("B", "b", var=v)
    ui.Radio("C", "c", var=v)
    out = ui.Label("a")
v.trace(lambda val: out.__setattr__("text", val))
if __name__ == "__main__":
    win.run()
