#!/usr/bin/env python3
"""Claim 13 in נביאים אחרונים and כתובים: every אני / אנכי with the pronoun blanked, for hand coding of who is speaking to whom."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PIPE = os.path.join(ROOT, 'pipeline')
import json, re, sys
sys.path.insert(0, PIPE); import synoptic
d = synoptic.load(); V = d['v']; L = d['L']; BK = d['bk']; NL = d['nl']
st = lambda t: re.sub('[^א-ת]', '', t)
def rows():
    out = []
    for vi in range(NL, len(V)):
        v = V[vi]
        for i, w in enumerate(v[4]):
            if L[w[1]][0].split()[0] in ('589', '595') if isinstance(L[w[1]][0], str) else False:
                out.append((f"{BK[v[0]]}{v[1]}:{v[2]}#{i}", vi, i, 'אנכי' if L[w[1]][0].split()[0] == '595' else 'אני'))
    return out
if __name__ == '__main__':
    R = rows(); lo, hi = int(sys.argv[1]), int(sys.argv[2])
    if lo == 0: json.dump([[k, f] for k, vi, i, f in R], open(os.path.join(PIPE, 'coding', 't13r_rows.json'), 'w'), ensure_ascii=False)
    print(len(R), file=sys.stderr)
    for n, (k, vi, i, f) in enumerate(R):
        if not (lo <= n < hi): continue
        W = [st(w[0]) for w in V[vi][4]]
        print(f"{n} {k.split('#')[0]} {' '.join(W[max(0, i - 4):i])} ▢ {' '.join(W[i + 1:i + 5])}")
