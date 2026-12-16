#!/usr/bin/env python3
"""Blind check of Claim 2 (וה׳): all 100 occurrences across Tanakh in shuffled order, the whole pasuk shown, the target וה׳ as ו▢ and every other divine name as ◇, no book or reference."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PIPE = os.path.join(ROOT, 'pipeline')
import sys, json, random, re, collections
sys.path.insert(0, PIPE)
import synoptic
d = synoptic.load(); V = d['v']; G = d['g']; BK = d['bk']; NL = d['nl']
YF = ('YHVH', 'YHVH_ELOHIM', 'YHVH_ELOHEI', 'YHVH_TZEVAOT', 'ADONAI_YHVH')
st_niq = lambda s: re.sub('[֑-ׇ]', '', s)
letters_only = lambda t: ''.join(ch for ch in t if '\u05d0' <= ch <= '\u05ea')
clean = lambda t: re.sub('[^א-ת ]', '', t.replace('־', ' ')).strip()
byv = collections.defaultdict(list)
for g in G: byv[g[0]].append(g)
items = []
for g in G:
    if g[4] == 'C' or g[3] not in YF: continue
    v = V[g[0]]; w0 = v[4][g[1]][0]
    if (st_niq(w0).startswith('ויהוה') if g[0] < NL else letters_only(w0).startswith('ויהוה')):
        items.append((f"{BK[v[0]]}{v[1]}:{v[2]}#{g[1]}", g))
assert len(items) == 100, len(items)
def sample():
    random.seed(202100); idx = list(range(len(items))); random.shuffle(idx); return idx
def line(g):
    W = [clean(w[0]) for w in V[g[0]][4]]; skip = set()
    for h in byv[g[0]]:
        for j in range(h[1], h[1] + h[2]): skip.add(j)
        W[h[1]] = 'ו▢' if h is g else '◇'
        skip.discard(h[1])
    return ' '.join(w for j, w in enumerate(W) if j not in skip and w)
if __name__ == '__main__':
    S = sample()
    json.dump([items[i][0] for i in S], open(os.path.join(PIPE, 'coding', 'c2_blind_sample.json'), 'w'))
    for n, i in enumerate(S, 1): print(f"{n}. {line(items[i][1])}")
