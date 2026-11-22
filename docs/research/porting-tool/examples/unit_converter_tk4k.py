# Translated from unit_converter.py by tk4k.port. Grade: review.
# Placeholders and ui.unsupported(...) calls mark what TK 4K cannot do yet; see the .report.json
# and the log. Running the program prints a summary (and a QR code) of anything skipped.
# Unit converter: a typical small tkinter tool (grid form, pack bars, vars, a timer, a message box)
import tk4k as ui
ui.install_alerts(app='unit_converter')

FACTORS = {"km": 1000.0, "m": 1.0, "cm": 0.01}
metres = ui.Var("1500")

show_cm = ui.Var(True)


def convert():
    try:
        m = float(entry.text)
    except ValueError:
        root.toast("Please type a number")
        return
    d = int(decimals.value)
    text = f"{m / FACTORS['km']:.{d}f} km"
    if show_cm.get():
        text += f"  /  {m / FACTORS['cm']:.{d}f} cm"
    result.text = text
    busy.value = (100) / 100


def clear():
    entry.text = ""
    result.text = ""
    busy.value = (0) / 100
with ui.Window("Unit Converter", size=(380, 300)) as root:
    with ui.Column():
        header = ui.Label("Convert lengths")
        with ui.Grid(columns=2, weights=[0, 1]) as form:
            ui.Label("Metres")
            entry = ui.Entry(var=metres)
            ui.Label("Decimals")
            decimals = ui.Slider(lo=0, hi=6)
        ui.Checkbox("Also show centimetres", var=show_cm)
        result = ui.Label("")
        with ui.Row() as buttons:
            ui.Button("Convert", on_click=convert)
            ui.Button("Clear", on_click=clear)
            ui.Button("Quit", on_click=root.quit)
        busy = ui.Progress(0.0)

decimals.value = 2
root.after(300, convert)
root.run()
