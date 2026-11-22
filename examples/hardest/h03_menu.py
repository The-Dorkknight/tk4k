"""Hand port 3/10: tkinter Menu -> ui.Menu (same add_command/add_cascade calls)."""
import tk4k as ui

with ui.Window("Menu", size=(320, 160)) as win:
    note = ui.Label("Use the File menu")
bar, file = ui.Menu(), ui.Menu()
file.add_command(label="New", command=lambda: note.__setattr__("text", "New chosen"), accelerator="Ctrl+N")
file.add_separator()
file.add_command(label="Quit", command=win.quit)
bar.add_cascade(label="File", menu=file)
win.config(menu=bar)
if __name__ == "__main__":
    win.run()
