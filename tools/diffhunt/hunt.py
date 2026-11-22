"""Quick start: python tools/diffhunt/hunt.py [--mine DIR ...]   (see mine.py, shrink.py)"""
from __future__ import annotations
import sys, json, collections, time
sys.path.insert(0, __import__("os").path.dirname(__file__))
from core import Pair, compare
from variants import all_sequences, mined_sequences
import itertools

def main():
    __import__("os").makedirs("/tmp/dh", exist_ok=True)
    pair = Pair(); t0 = time.time(); n = 0; found = collections.OrderedDict()
    for cls, seq in itertools.chain(all_sequences(), mined_sequences()):
        n += 1
        d = compare(cls, seq, pair)
        if d:
            key = (cls, d[0]["op"][0], d[0]["kind"])
            found.setdefault(key, []).append((seq, d[0]))
        if n % 200 == 0:
            print(f"[hunt] {n} sequences, {len(found)} distinct differences, {time.time()-t0:.0f}s", flush=True)
    print(f"[hunt] {n} sequences in {time.time()-t0:.0f}s: {len(found)} distinct differences")
    json.dump([{"cls": k[0], "method": k[1], "kind": k[2], "count": len(v), "example": v[0][0], "diff": v[0][1]}
               for k, v in found.items()], open("/tmp/dh/found.json", "w"), indent=1, default=str)
main()
