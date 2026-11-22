"""Hand port 8/10: tkinter Spinbox -> ui.Spinbox (1..10)."""
import tk4k as ui

with ui.Window("Spinbox", size=(260, 140)) as win:
    s = ui.Spinbox(1, 10, 1, width=120)
    out = ui.Label("")
    ui.Button("Add one", lambda: out.__setattr__("text", "value + 1 = %d" % (int(s.get()) + 1)))
if __name__ == "__main__":
    win.run()
