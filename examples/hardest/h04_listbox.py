"""Hand port 4/10: tkinter Listbox -> ui.Listbox (insert / curselection / get)."""
import tk4k as ui

with ui.Window("Listbox", size=(300, 260)) as win:
    shown = ui.Label("nothing selected")
    lb = ui.Listbox(height=4)
    ui.Button("Add item", lambda: lb.insert("end", "item %d" % (lb.size() + 1)))
for w in ("alpha", "beta", "gamma"):
    lb.insert("end", w)

def show(_e=None):
    sel = lb.curselection()
    shown.text = lb.get(sel[0]) if sel else "nothing selected"
lb.bind("<<ListboxSelect>>", show)
if __name__ == "__main__":
    win.run()
