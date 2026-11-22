# Contributing to TK 4K

Small, kind, welcome. The project is maintained by one volunteer, so the rules are short.

1. **Open an issue first** for anything bigger than a bug fix, so effort is not wasted.
2. **Keep the core tiny.** New widget primitives go in `core/core.cpp` only if Python cannot do the job.
3. **Keep it light.** Anything that adds a runtime dependency, wakes the loop while idle, or grows the wheel noticeably needs a reason.
4. **Tests.** `sh scripts/build_dev.sh`, then `PYTHONPATH=src python3 -m pytest tests -q`. Add a test with every feature; the
   `Harness` makes that easy (see `tests/test_tk4k.py`).
5. **Say what you tested.** Especially for Windows, macOS, Wayland, GPUs and input methods: "untested" is a perfectly good answer.
6. **Licence.** Contributions are under Apache-2.0, the same as the project. Your name stays on your work (and in `NOTICE` if you like).

Be kind. Every maintainer of Tk gave up sleep for us; the least we can do is be nice to each other.
