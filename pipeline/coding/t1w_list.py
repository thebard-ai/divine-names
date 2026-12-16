#!/usr/bin/env python3
"""Wider run of test 1: list every new act (sacred name as subject of a non-speech verb) with the name blanked, in shuffled order."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PIPE = os.path.join(ROOT, 'pipeline')
import json, random, re, sys
sys.path.insert(0, PIPE); import synoptic
d = synoptic.load(); V = d['v']; G = d['g']; L = d['L']
B = ['G', 'E', 'L', 'N', 'D', 'Jos', 'Jdg', '1S', '2S', '1K', '2K']
st = lambda t: re.sub('[^א-ת]', '', t)
old = lambda vi: V[vi][0] == 0 or (V[vi][0] == 1 and V[vi][1] <= 20)
EXV = {'6680', '7121', '1696', '559'}
def acts():
    out = []
    for g in G:
        if g[4] == 'C' or g[9] != 's' or g[10] < 0 or old(g[0]) or g[0] >= d['nl'] or L[g[10]][0] in EXV: continue
        out.append(g)
    return out
def key(g): return f"{B[V[g[0]][0]]}{V[g[0]][1]}:{V[g[0]][2]}#{g[1]}"
if __name__ == '__main__':
    A = acts(); random.seed(1907); idx = list(range(len(A))); random.shuffle(idx)
    json.dump([key(A[i]) for i in idx], open(os.path.join(PIPE, 'coding', 't1w_order.json'), 'w'))
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    for n, i in enumerate(idx):
        if not (lo <= n < hi): continue
        g = A[i]; W = [st(w[0]) for w in V[g[0]][4]]; a = g[1]; z = a + g[2]
        print(f"{n} {' '.join(W[max(0, a - 4):a])} ▢ {' '.join(W[z:z + 6])}")
