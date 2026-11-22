"""Hand port 5/10: ttk.Combobox -> ui.Dropdown (read-only; get / set / current)."""
import tk4k as ui

with ui.Window("Combobox", size=(300, 140)) as win:
    out = ui.Label("pick one")
    cb = ui.Dropdown(["x", "y", "z"], width=160)
cb.set("x")
cb.bind("<<ComboboxSelected>>", lambda e: out.__setattr__("text", "chosen %s (index %d)" % (cb.get(), cb.current())))
if __name__ == "__main__":
    win.run()
