

def test_set_theme_before_the_window_opens_does_not_crash():
    import tk4k as ui
    from tk4k.testing import Harness
    with ui.Window("t", size=(200, 100)) as win:
        win.set_theme("light")
        ui.Label("x")
    h = Harness(win)
    h.step(2)
    assert win.theme.dark is False
    h.close()
