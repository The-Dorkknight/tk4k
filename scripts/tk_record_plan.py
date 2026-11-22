"""From tk_record logs: an app-by-app build order (add the app needing the fewest new commands next)."""
import collections, glob, json, os, re, sys

def norm(c):
    c = re.sub(r"^after \d+$", "after <ms>", c)
    c = re.sub(r"^pyimage\d+", "<photo image>", c)
    c = re.sub(r"^mpl_blit_[0-9a-f]+", "mpl_blit (matplotlib C hook)", c)
    return c

logs = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(os.path.join(sys.argv[1], "*.json"))}
logs = {k: v for k, v in logs.items() if v["calls"] >= 50}
need = {a: {norm(c) for c in d["commands"]} for a, d in logs.items()}
allc = set().union(*need.values())
print(f"After normalising: {len(allc)} distinct commands for {len(need)} apps.\n")
print("| step | next app | new commands it needs | running total | examples of what it adds |\n|---|---|---|---|---|")
have, left, step = set(), dict(need), 0
while left:
    a = min(left, key=lambda k: (len(left[k] - have), k))
    new = sorted(left[a] - have, key=lambda c: c)
    have |= left[a]; step += 1
    ex = ", ".join(f"`{c}`" for c in new[:6]) + (" ..." if len(new) > 6 else "")
    print(f"| {step} | {a} | {len(new)} | {len(have)} | {ex} |")
    del left[a]
