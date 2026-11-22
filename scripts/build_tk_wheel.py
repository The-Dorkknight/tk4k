"""Build a 'tk4k-tk' wheel: real Tcl/Tk + tkinter for a Python that has none (Bazzite / immutable Linux).

    python scripts/build_tk_wheel.py --python-home PATH_TO_STANDALONE_CPYTHON --licenses DIR --out dist/

Takes Tcl/Tk 9, _tkinter, the tkinter package and turtle from a python-build-standalone CPython of the SAME
minor version as the target, and packs them so pip can install them into any venv:

    site-packages/_tkinter.<abi>.so      RUNPATH set to $ORIGIN/tk4k_tk.libs
    site-packages/tk4k_tk.libs/          libtcl9.0.so, libtcl9tk9.0.so
    site-packages/tk4k_tk/               tcl9.0/, tk9.0/, tcl9/ (Tcl/Tk script libraries), licences
    site-packages/tkinter/, turtle.py    CPython's own files; tkinter/__init__.py gets 6 added lines that point
                                         TCL_LIBRARY / TK_LIBRARY at tk4k_tk/ (noted in PATCHED.txt)

Where the system already has tkinter, the standard library comes first on sys.path, so this wheel is ignored.
Spike quality: one Python version per wheel (the C module is not abi3), Linux x86-64 only, no auditwheel check.
"""
import argparse
import base64
import glob
import hashlib
import os
import shutil
import subprocess
import sys
import sysconfig
import tempfile
import zipfile

PATCH = '''# --- tk4k-tk: use the bundled Tcl/Tk script libraries (added by tk4k-tk; see tk4k_tk/PATCHED.txt) ---
import os as _os
_tk4k_data = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "tk4k_tk")
if _os.path.isdir(_tk4k_data):
    _os.environ.setdefault("TCL_LIBRARY", _os.path.join(_tk4k_data, "tcl9.0"))
    _os.environ.setdefault("TK_LIBRARY", _os.path.join(_tk4k_data, "tk9.0"))
# --- end tk4k-tk ---
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--python-home", required=True)
    ap.add_argument("--licenses", required=True, help="folder with tcl-license.terms, tk-license.terms")
    ap.add_argument("--out", default="dist")
    ap.add_argument("--version", default="9.0.0.dev1")
    a = ap.parse_args()
    home = os.path.abspath(a.python_home)
    pylib = glob.glob(os.path.join(home, "lib", "python3.*"))[0]
    pyver = os.path.basename(pylib).replace("python", "")          # "3.12"
    tag = "cp" + pyver.replace(".", "")
    so = glob.glob(os.path.join(pylib, "lib-dynload", "_tkinter*.so"))[0]

    stage = tempfile.mkdtemp(prefix="tk4k_tk_")
    shutil.copy(so, stage)
    sod = os.path.join(stage, os.path.basename(so))
    libs = os.path.join(stage, "tk4k_tk.libs")
    os.makedirs(libs)
    for lib in ("libtcl9.0.so", "libtcl9tk9.0.so"):
        shutil.copy(os.path.join(home, "lib", lib), libs)
    subprocess.run(["patchelf", "--set-rpath", "$ORIGIN/tk4k_tk.libs", sod], check=True)
    data = os.path.join(stage, "tk4k_tk")
    for d in ("tcl9.0", "tk9.0", "tcl9"):
        shutil.copytree(os.path.join(home, "lib", d), os.path.join(data, d))
    shutil.copytree(os.path.join(pylib, "tkinter"), os.path.join(stage, "tkinter"),
                    ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(os.path.join(pylib, "turtle.py"), stage)
    init = os.path.join(stage, "tkinter", "__init__.py")
    src = open(init, encoding="utf-8").read()
    marker = "import enum\n"
    assert marker in src, "tkinter/__init__.py layout changed"
    open(init, "w", encoding="utf-8").write(src.replace(marker, marker + PATCH, 1))
    shutil.copy(os.path.join(a.licenses, "tcl-license.terms"), data)
    shutil.copy(os.path.join(a.licenses, "tk-license.terms"), data)
    shutil.copy(os.path.join(pylib, "LICENSE.txt"), os.path.join(data, "PYTHON-LICENSE.txt"))
    with open(os.path.join(data, "PATCHED.txt"), "w") as f:
        f.write("tkinter/__init__.py and turtle.py are CPython's own files (PSF licence, PYTHON-LICENSE.txt),\n"
                f"taken from python-build-standalone CPython {pyver}. The only change: tkinter/__init__.py has a\n"
                "6-line block (marked 'tk4k-tk') that sets TCL_LIBRARY / TK_LIBRARY to the bundled script libraries\n"
                "when they are not already set. Tcl and Tk are under the Tcl/Tk licence (tcl-license.terms,\n"
                "tk-license.terms). _tkinter's RUNPATH was set to $ORIGIN/tk4k_tk.libs with patchelf.\n")
    with open(os.path.join(data, "__init__.py"), "w") as f:
        f.write('"""Bundled Tcl/Tk for tkinter (tk4k-tk). Data only."""\n')

    name, ver = "tk4k_tk", a.version
    wheel_tag = f"{tag}-{tag}-linux_x86_64"
    di = os.path.join(stage, f"{name}-{ver}.dist-info")
    os.makedirs(di)
    open(os.path.join(di, "METADATA"), "w").write(
        f"Metadata-Version: 2.1\nName: tk4k-tk\nVersion: {ver}\nSummary: Real Tcl/Tk 9 + tkinter for Pythons "
        f"that lack it (part of TK 4K)\nRequires-Python: =={pyver}.*\nLicense: TCL AND PSF-2.0\n")
    open(os.path.join(di, "WHEEL"), "w").write(
        f"Wheel-Version: 1.0\nGenerator: tk4k build_tk_wheel\nRoot-Is-Purelib: false\nTag: {wheel_tag}\n")
    records = []
    for root, _, files in os.walk(stage):
        for fn in files:
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, stage).replace(os.sep, "/")
            b = open(p, "rb").read()
            h = base64.urlsafe_b64encode(hashlib.sha256(b).digest()).rstrip(b"=").decode()
            records.append(f"{rel},sha256={h},{len(b)}")
    records.append(f"{name}-{ver}.dist-info/RECORD,,")
    open(os.path.join(di, "RECORD"), "w").write("\n".join(records) + "\n")
    os.makedirs(a.out, exist_ok=True)
    out = os.path.join(a.out, f"{name}-{ver}-{wheel_tag}.whl")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for root, _, files in os.walk(stage):
            for fn in files:
                p = os.path.join(root, fn)
                info_name = os.path.relpath(p, stage).replace(os.sep, "/")
                z.write(p, info_name)
    shutil.rmtree(stage)
    print(f"{out}  {os.path.getsize(out) / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
