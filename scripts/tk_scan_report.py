"""Summarise tk_scan JSON: what to build first. Every project counts equally (macro average)."""
import collections, json, sys

d = json.load(open(sys.argv[1]))["files"]
APPS = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None   # optional "app-like" subset
proj = collections.defaultdict(list)
for f, r in d.items():
    if APPS is None or r["project"] in APPS:
        proj[r["project"]].append(r)
P = len(proj)

def share(cat, key_filter=None, top=25):
    """% of files using each key, averaged over projects; plus how many projects use it at all."""
    per = collections.defaultdict(float); nproj = collections.Counter()
    for p, files in proj.items():
        seen = collections.Counter()
        for r in files:
            for k in r.get(cat, {}):
                if key_filter is None or key_filter(k):
                    seen[k] += 1
        for k, n in seen.items():
            per[k] += n / len(files) / P; nproj[k] += 1
    return sorted(per.items(), key=lambda kv: -kv[1])[:top], nproj

def show(title, cat, top=25, kf=None):
    rows, nproj = share(cat, kf, top)
    print(f"\n### {title}\n\n| | avg % of files | projects (of {P}) |\n|---|---|---|")
    for k, v in rows:
        print(f"| `{k}` | {v*100:.0f}% | {nproj[k]} |")

print(f"Corpus: {sum(len(v) for v in proj.values())} tkinter files in {P} projects: " +
      ", ".join(f"{p} ({len(v)})" for p, v in sorted(proj.items())))
show("Widget classes", "classes", 30)
show("Methods (distinctive names)", "methods", 40)
show("Methods (names also common outside tkinter)", "methods_ambiguous", 20)
show("Geometry", "geometry", 20, lambda k: "(" not in k)
show("Geometry options", "geometry", 20, lambda k: "(" in k)
show("Widget options", "options", 40)
show("Event sequences", "events", 30)
show("tkinter modules", "modules", 15)
show("Add-ons", "addons", 15)
show("Raw Tcl and loops", "raw_tcl", 10)
show("Window / loop / misc", "misc", 25)

# Coverage curve: implement features in order of popularity; which files become fully supported?
feat = lambda r: {("c", k) for k in r.get("classes", {})} | {("m", k) for k in r.get("methods", {})} | \
                 {("m", k) for k in r.get("methods_ambiguous", {})} | {("mod", k) for k in r.get("modules", {})}
pop = collections.Counter()
for p, files in proj.items():
    for r in files:
        for x in feat(r):
            pop[x] += 1 / len(files) / P
order = [x for x, _ in pop.most_common()]
print(f"\n### Coverage curve (features = classes + methods + modules; {len(order)} distinct features seen)\n")
print("| features implemented (most used first) | files fully covered (avg over projects) | of which have NO raw Tcl / add-ons |\n|---|---|---|")
for n in (10, 25, 50, 75, 100, 150, 200, 300, len(order)):
    have = set(order[:n]); tot = clean = 0.0
    for p, files in proj.items():
        ok = [r for r in files if feat(r) <= have]
        tot += len(ok) / len(files) / P
        clean += sum(1 for r in ok if not r.get("raw_tcl") and not r.get("addons")) / len(files) / P
    print(f"| {n} | {tot*100:.0f}% | {clean*100:.0f}% |")
print("\nTop 60 features in build order:", ", ".join(f"{k}" for _, k in order[:60]))
