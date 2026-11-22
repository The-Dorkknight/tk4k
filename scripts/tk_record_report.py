"""Summarise tk_record logs: the Tcl command surface a compatibility layer must answer."""
import collections, glob, json, os, sys

logs = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.json")))}
logs = {k: v for k, v in logs.items() if v["calls"] >= 50}  # skip runs that never got going
apps = sorted(logs)
usage = collections.defaultdict(set); calls = collections.Counter()
for a, d in logs.items():
    for cmd, n in d["commands"].items():
        usage[cmd].add(a); calls[cmd] += n

def cat(c):
    h = c.split()[0]
    if c.startswith("create "): return "create widget"
    if c.startswith("<"): return "widget subcommand"
    if h in ("pack", "grid", "place"): return "geometry"
    if h in ("wm", "winfo", "update", "focus", "grab", "raise", "lower", "destroy", "tkwait", "bindtags", "tk"): return "window/system"
    if h in ("bind", "event"): return "events"
    if h in ("image", "font", "option"): return "images/fonts/options"
    if h.startswith("ttk::"): return "ttk style/theme"
    if h in ("after",): return "timers"
    if h in ("trace", "set", "unset", "info", "array", "namespace", "package", "source", "proc", "rename", "expr", "string", "list", "lappend", "dict", "eval", "catch", "if", "foreach", "interp", "variable", "global", "file", "format", "split", "join"): return "Tcl language"
    if h.startswith("tk_"): return "dialogs"
    return "other (incl. C-extension hooks)"

print(f"Apps recorded (>=50 calls): {', '.join(apps)}")
print(f"Total Tcl calls: {sum(d['calls'] for d in logs.values())}; distinct normalised commands across all apps: {len(usage)}\n")
print("| app | calls in 4 s | distinct commands | widgets created | Python callbacks registered |\n|---|---|---|---|---|")
for a in apps:
    d = logs[a]; print(f"| {a} | {d['calls']} | {d['distinct_commands']} | {sum(d['widget_classes'].values())} | {d['api'].get('createcommand', 0)} |")
bycat = collections.defaultdict(list)
for c in usage: bycat[cat(c)].append(c)
print("\n| category | distinct commands | most shared (apps using it) |\n|---|---|---|")
for k, v in sorted(bycat.items(), key=lambda kv: -len(kv[1])):
    top = sorted(v, key=lambda c: (-len(usage[c]), -calls[c]))[:8]
    print(f"| {k} | {len(v)} | " + ", ".join(f"`{c}` ({len(usage[c])})" for c in top) + " |")
print("\nCommands used by >= half the apps:", ", ".join(f"`{c}`" for c in sorted(usage, key=lambda c: -len(usage[c])) if len(usage[c]) >= len(apps) / 2))
print("\nWidget classes created:", dict(sum((collections.Counter(d["widget_classes"]) for d in logs.values()), collections.Counter()).most_common(30)))
api = sum((collections.Counter(d["api"]) for d in logs.values()), collections.Counter())
print("\ntkapp methods other than call():", dict(api.most_common()))
odd = [c for c in usage if cat(c).startswith("other")]
print("\nOther / C-extension hooks:", {c: sorted(usage[c]) for c in odd})
# How many distinct commands does each app need beyond what the simplest apps need?
need = sorted(((a, len(logs[a]['commands'])) for a in apps), key=lambda x: x[1])
print("\nDistinct commands per app:", need)
