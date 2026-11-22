"""Hand port 6/10: ttk.Notebook -> ui.Tabs / ui.Tab."""
import tk4k as ui

with ui.Window("Notebook", size=(340, 200)) as win:
    with ui.Tabs() as nb:
        with ui.Tab("One"):
            ui.Label("first page")
            ui.Button("Hello", lambda: win.toast("hello from One"))
        with ui.Tab("Two"):
            ui.Label("second page")
            ui.Checkbox("A tick box")
if __name__ == "__main__":
    win.run()
