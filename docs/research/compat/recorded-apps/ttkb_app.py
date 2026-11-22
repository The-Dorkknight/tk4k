# ttkbootstrap app (the most downloaded tkinter theme add-on)
import ttkbootstrap as tb
from ttkbootstrap.constants import *
app = tb.Window(title="ttkbootstrap", themename="superhero", size=(560, 420))
tb.Label(app, text="Dashboard", font=("Helvetica", 16, "bold"), bootstyle=INFO).pack(pady=10)
row = tb.Frame(app); row.pack(fill=X, padx=10)
tb.Button(row, text="Primary", bootstyle=PRIMARY).pack(side=LEFT, padx=4); tb.Button(row, text="Danger", bootstyle=(DANGER, OUTLINE)).pack(side=LEFT, padx=4)
tb.Checkbutton(row, text="Round toggle", bootstyle="round-toggle").pack(side=LEFT, padx=8)
tb.Meter(app, amountused=65, metertype="semi", subtext="CPU", interactive=True, bootstyle=SUCCESS).pack(pady=6)
tb.Floodgauge(app, value=40, text="Upload", bootstyle=INFO).pack(fill=X, padx=10, pady=4)
tv = tb.Treeview(app, columns=("a", "b"), show="headings", height=4, bootstyle=PRIMARY); tv.heading("a", text="Name"); tv.heading("b", text="Size")
for i in range(6): tv.insert("", END, values=(f"file{i}", i * 10))
tv.pack(fill=X, padx=10, pady=6); tb.Scale(app, from_=0, to=100, bootstyle=WARNING).pack(fill=X, padx=10)
app.mainloop()
