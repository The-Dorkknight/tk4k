"""TK 4K gallery: every M0 widget on one page. Run: python examples/demo.py"""
import threading
import time

import tk4k as ui

TITLE = f"TK 4K {ui.__version__} (Built {ui.__build_date__})"
name = ui.Var("")
level = ui.Var(0.35)
use_level = ui.Var(True)
light = ui.Var(False)
job = ui.Var(0.0)
job_note = ui.Var("")
status = ui.Var(f"v{ui.__version__} - {ui.__build_date__}")


def run_job(win, seconds=6.0):
    """A worker thread. It talks to the UI only through win.post(), and shows signs of life."""
    start = time.monotonic()
    while True:
        done = (time.monotonic() - start) / seconds
        if done >= 1.0:
            break
        left = max(0, seconds - (time.monotonic() - start))
        win.post(job.set, done)
        win.post(job_note.set, f"still working: {time.monotonic() - start:.0f}s so far, about {left:.0f}s left")
        time.sleep(0.1)
    win.post(job.set, 1.0)
    win.post(job_note.set, "finished")
    win.post(go.__setattr__, "enabled", True)
    win.post(busy.__setattr__, "visible", False)
    win.post(win.toast, "Job finished")


def start_job():
    go.enabled = False
    busy.visible = True
    job.set(0.0)
    threading.Thread(target=run_job, args=(win,), daemon=True).start()


with ui.Window(TITLE, size=(520, 640), min_size=(360, 300)) as win:
    ui.Label("TK 4K", dim=False)
    ui.Label("Small, modern, Tk-shaped. Idle CPU: about zero.", dim=True)
    ui.Separator()

    with ui.Grid(columns=2, weights=[0, 1]):
        ui.Label("Name")
        ui.Entry(var=name, hint="your name")
        ui.Label("Level")
        ui.Slider(0, 1, var=level)
    with ui.Row():
        ui.Checkbox("Show level", var=use_level)
        ui.Checkbox("Light theme", var=light, on_change=lambda on: win.set_theme("light" if on else "dark"))
    bar = ui.Progress(level, text="")
    use_level.trace(lambda on: setattr(bar, "visible", on))

    with ui.Row():
        ui.Button("Greet", on_click=lambda: win.toast(f"Hi {name.get() or 'there'}!"), primary=True)
        ui.Button("Reset", on_click=lambda: (name.set(""), level.set(0.35)))
        ui.Button("Quit", on_click=win.quit)
    ui.Separator()

    ui.Label("A background job (the window stays responsive):", dim=True)
    go = ui.Button("Run a 6-second job", on_click=start_job)
    ui.Progress(job)
    ui.Label(job_note, dim=True)
    busy = ui.Progress(None, text="busy, length unknown", height=18, visible=False)
    ui.Separator()

    about = ui.Label(ui.CREDITS, dim=True, wrap=True, visible=False)
    ui.Button("About and credits", on_click=lambda: setattr(about, "visible", not about.visible))
    ui.Label(status, dim=True)

if __name__ == "__main__":
    import sys
    if "--selftest" in sys.argv:  # used by the launcher tests: open, draw, close by itself
        win.after(1500, win.quit)
    win.run()
