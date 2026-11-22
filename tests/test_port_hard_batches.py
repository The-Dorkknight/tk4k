"""The second and third batches of ten hard tkinter programs: port (imperative mode) and run headless."""
import glob
import os
import pytest
import tk4k
from tk4k.port import port_source
from tk4k.testing import Harness

APPS = sorted(glob.glob(os.path.join(os.path.dirname(__file__), "port_apps[34]", "n*.py")))


@pytest.mark.parametrize("path", APPS, ids=lambda p: os.path.basename(p)[:-3])
def test_port_and_run(path, monkeypatch):
    name = os.path.basename(path)[:-3]
    code, res = port_source(open(path).read(), name)
    assert code and res.grade in ("safe", "review"), res.grade
    body = "\n".join(l for l in code.splitlines() if not l.lstrip().startswith("#"))
    assert "Placeholder(" not in body and "ui.unsupported(" not in body
    seen = {}

    def fake(self):
        h = Harness(self)
        h.step(4)
        seen["ok"] = True
        h.close()
        raise SystemExit(0)

    monkeypatch.setattr(tk4k.Window, "run", fake)
    with pytest.raises(SystemExit):
        exec(compile(code, name, "exec"), {"__name__": "__main__", "__file__": name})
    assert seen.get("ok")
