"""Hand port 1/10: tkinter Text -> ui.TextArea (plain text; tags/colours not supported yet)."""
import tk4k as ui

with ui.Window("Text", size=(420, 260)) as win:
    t = ui.TextArea("hello", height=120)
    ui.Button("Append ' world'", lambda: t.insert("end", " world"))
    ui.Button("Read it", lambda: win.toast("%d characters" % len(t.get("1.0", "end-1c"))))
    ui.Button("Clear", lambda: t.delete("1.0", "end"))
if __name__ == "__main__":
    win.run()
