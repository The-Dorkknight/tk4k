"""The 12-line hello world. Run: python examples/hello.py"""
import tk4k as ui

name = ui.Var("")
with ui.Window("Hello", size=(400, 200)) as win:
    ui.Label("Your name:")
    ui.Entry(var=name, hint="type here")
    ui.Button("Greet", on_click=lambda: win.toast(f"Hi {name.get() or 'there'}!"), primary=True)
win.run()
