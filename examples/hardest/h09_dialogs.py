"""Hand port 9/10: Toplevel + filedialog + messagebox + simpledialog -> TK 4K pop-ups.

TK 4K never blocks the window, so each dialog takes a callback instead of returning a value.
"""
import tk4k as ui

with ui.Window("Dialogs", size=(580, 480)) as win:
    out = ui.Label("press the button")
    ui.Button("Pick a file...", lambda: pick())

def pick():
    win.ask_open_file(got_file)

def got_file(path):
    if not path:
        return
    win.ask_yes_no("Sure?", path, lambda yes: got_yes(path) if yes else None)

def got_yes(path):
    win.ask_string("Name", "Name this file:", got_name, initial="notes")

def got_name(name):
    if name is None:
        return
    top = ui.Toplevel(win)           # a second pop-up window
    top.title(name)
    with top:
        ui.Label("Named: " + name)
        ui.Button("Close", top.close)
    win.message("Done", "ok")
if __name__ == "__main__":
    win.run()
