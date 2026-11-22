"""Rank hunt findings by how often programs in the corpora call that method."""
import re, os, sys, json, collections
CORPORA = ["/home/claude/corpus", "/tmp/tkb", "/home/claude/recapps", "/tmp/codemy", "/tmp/geek"]
def count_calls():
    c = collections.Counter(); files = 0
    pat = re.compile(r"\.([a-z_][a-z_0-9]*)\(")
    for base in CORPORA:
        for dp, dn, fn in os.walk(base):
            for f in fn:
                if f.endswith(".py"):
                    try: src = open(os.path.join(dp, f), errors="ignore").read()
                    except OSError: continue
                    files += 1
                    for m in set(pat.findall(src)): c[m] += 1     # files that call it, not raw count
    return c, files
if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(__file__))
    from accepted import ACCEPTED
    freq, files = count_calls()
    mined = json.load(open("/tmp/dh/mined.json"))["shapes"] if os.path.exists("/tmp/dh/mined.json") else []
    shape = collections.Counter()
    for cls, name, args, n in mined: shape[(cls, name)] += n     # files that really call it on that widget class
    f = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/dh/found.json"))
    rows = [x for x in f if x["method"] not in ACCEPTED]
    rows.sort(key=lambda x: -(shape[(x['cls'], x['method'])] * 1000 + freq[x['method']]))
    print(f"{files} corpus files; {len(f)} findings, {len(f)-len(rows)} accepted, {len(rows)} to look at\n")
    for x in rows:
        d = x["diff"]
        print(f"{shape[(x['cls'], x['method'])]:3d}/{freq[x['method']]:4d} files  {x['cls']}.{x['method']}{str(d['op'][1])[:30]}  [{x['kind']}]  tk={str(d['tk'])[:55]}  tk4k={str(d['tk4k'])[:55]}")
