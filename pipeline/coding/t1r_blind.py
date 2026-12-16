#!/usr/bin/env python3
"""Blind check of claim 27: a random 150 of the 857 acts, the whole pasuk shown, the target name as ▢ and every other divine name as ◇, no book or reference."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PIPE = os.path.join(ROOT, 'pipeline')
import sys, json, random, re, collections
sys.path.insert(0, PIPE); import synoptic
d = synoptic.load(); V = d['v']; G = d['g']; BK = d['bk']
st = lambda t: re.sub('[^א-ת ]', '', t.replace('־', ' ')).strip()
order = json.load(open(os.path.join(PIPE, 'coding', 't1r_order.json')))
byv = collections.defaultdict(list); bykey = {}
for g in G:
    byv[g[0]].append(g); bykey[f"{BK[V[g[0]][0]]}{V[g[0]][1]}:{V[g[0]][2]}#{g[1]}"] = g
def sample():
    random.seed(150857); return sorted(random.sample(range(len(order)), 150), key=lambda x: random.random())
def line(g):
    W = [st(w[0]) for w in V[g[0]][4]]; out = []; skip = set()
    for h in byv[g[0]]:
        for j in range(h[1], h[1] + h[2]): skip.add(j)
        if h is g: W[h[1]] = '▢'
        else: W[h[1]] = '◇'
        skip.discard(h[1])
    return ' '.join(w for j, w in enumerate(W) if j not in skip and w)
if __name__ == '__main__':
    S = sample(); json.dump([order[i] for i in S], open(os.path.join(PIPE, 'coding', 't1r_blind_sample.json'), 'w'))
    for n, i in enumerate(S, 1): print(f"{n}. {line(bykey[order[i]])}")
