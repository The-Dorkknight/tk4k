"""Grade every tkinter-using .py in the app-like corpus repos with tk4k.port (parse + translate, nothing executed, nothing written).

    PYTHONPATH=src python docs/research/porting-tool/corpus/run_corpus.py /path/to/corpus
"""
import collections, csv, os, sys, time
from tk4k.port import port_file
root = sys.argv[1]
dirs = ["Dvlv_Tkinter-By-Example", "ParthJadhav_Tkinter-Designer", "TomSchimansky_CustomTkinter/examples",
        "TomSchimansky_TkinterMapView/examples", "pmgagne_tkinterdnd2", "israel-dryer_ttkbootstrap", "stdlib", "thonny_thonny"]
files = sorted(os.path.join(r, n) for d in dirs for r, _, ns in os.walk(os.path.join(root, d)) for n in ns
               if n.endswith(".py") and ("tkinter" in open(os.path.join(r, n), errors="replace").read()))
t0 = time.time(); rows = []
for i, f in enumerate(files, 1):
    r = port_file(f, write=False)
    rows.append((os.path.relpath(f, root), r.grade, r.translated, r.approximations, r.todo, (r.error or (r.notes[0]["msg"] if r.todo else ""))[:120]))
    if i % 50 == 0:
        print(f"{i}/{len(files)} {time.time()-t0:.0f}s", file=sys.stderr, flush=True)
with open(os.path.join(os.path.dirname(__file__), "grades.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["file", "grade", "translated", "approximations", "todo", "first_issue"]); w.writerows(rows)
print(len(rows), "files in %.0fs" % (time.time() - t0), dict(collections.Counter(r[1] for r in rows)))
for r in rows:
    if r[1] == "failed":
        print("FAILED", r[0], r[5])
