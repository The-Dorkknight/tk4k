import tk4k as ui
with ui.Window("list", size=(420, 280)) as root:
    lb = ui.Listbox([f"Item {i}" for i in range(30)], selectmode="extended",
                    on_select=lambda s: status.config(text=str(tuple(s))))
    status = ui.Label("none")
    ui.Button("Delete", lambda: [lb.delete(i) for i in reversed(lb.curselection())])
lb.itemconfig(3, bg="yellow")
root.run()
