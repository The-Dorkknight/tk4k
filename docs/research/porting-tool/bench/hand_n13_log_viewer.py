import tk4k as ui
with ui.Window("log", size=(420, 280)) as root:
    log = ui.TextArea(height=200)
log.tag_configure("ERROR", foreground="red")
log.tag_configure("WARN", foreground="orange", background="#222222")
log.tag_configure("hl", underline=True)
for i in range(3):
    log.insert("end", f"[INFO] step {i}\n", "INFO")
log.insert("end", "[WARN] disk nearly full\n", "WARN")
log.insert("end", "[ERROR] could not write file\n", "ERROR")
log.tag_add("hl", "2.0", "2.5")
log.readonly = True
root.run()
