# Translated from classic_widgets.py by tk4k.port. Grade: unsafe.
# Placeholders and ui.unsupported(...) calls mark what TK 4K cannot do yet; see the .report.json
# and the log. Running the program prints a summary (and a QR code) of anything skipped.
# Beginner-style classic tkinter app (tk.* widgets only, no ttk): the most common shape in tutorials
import tk4k as ui
ui.install_alerts(app='classic_widgets')
roundup = ui.Var(True)
mode = ui.Var("split")
result = ui.Var("")


def calc():
    try:
        total = float(bill.text) * (1 + tip.value / 100)
    except ValueError:
        root.toast("Bill must be a number")
        return
    each = total / (int(people.get()) if mode.get() == "split" else 1)
    result.set(f"Each pays {each:.2f}")
    history.insert("end", f"{bill.text} @ {tip.value}% -> {each:.2f}")
with ui.Window("Tip Calculator", size=(420, 430)) as root:
    with ui.Column():
        ui.Label("Tip Calculator")
        with ui.Grid(columns=2, weights=[0, 1]) as frm:
            ui.Label("Bill amount")
            bill = ui.Entry()
            ui.Label("Tip %")
            tip = ui.Slider(lo=0, hi=30)
            ui.Label("People")
            people = ui.Placeholder('Spinbox', name='people', default=1, line=21)
        ui.Checkbox("Round up", var=roundup)
        with ui.Row() as row:
            ui.Placeholder('Radiobutton', name='', default="", line=29)
            ui.Placeholder('Radiobutton', name='', default="", line=30)
        ui.Label(result)
        with ui.Row() as btns:
            ui.Button("Calculate", on_click=calc)
            ui.Button("Clear", on_click=lambda: history.delete(0, "end"))
        with ui.Row() as lf:
            history = ui.Placeholder('Listbox', name='history', default=(), line=52)
            sb = ui.Placeholder('Scrollbar', name='sb', default="", line=53)
        menubar = ui.Placeholder('Menu', name='menubar', default="", line=57, visible=False)
        m = ui.Placeholder('Menu', name='m', default="", line=58, visible=False)
bill.text = "42.50"
tip.value = 12
history.configure(yscrollcommand=sb.set)
m.add_command(label="Calculate", command=calc)
m.add_command(label="Quit", command=root.quit)
menubar.add_cascade(label="File", menu=m)
ui.unsupported('root.config(...)', 62)
calc()
root.run()
