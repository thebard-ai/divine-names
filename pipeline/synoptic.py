#!/usr/bin/env python3
"""Synoptic pairs: align דברי הימים with שמואל and מלכים pasuk by pasuk by shared vocabulary, then compare the divine names word for word.
Matching ignores the divine names themselves, so a changed name cannot make or break a match."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIPE = os.path.join(ROOT, 'pipeline')
import json, math, collections, difflib, re
NAMEL = {'3068', '3069', '430', '410', '136', '433', '7706', '3050', '6635'}
def load():
    d = json.load(open(os.path.join(ROOT, 'site', 'data.json'))); return d
def run(d):
    V = d['v']; G = d['g']; L = d['L']; NK = d['nk']
    S = lambda w: L[w[1]][0].split()[0]
    src = [vi for vi, v in enumerate(V) if 7 <= v[0] <= 10]          # שמואל א׳ – מלכים ב׳
    chr_ = [vi for vi in range(NK, len(V))]
    GV = collections.defaultdict(list)
    for gi, g in enumerate(G): GV[g[0]].append(gi)
    def toks(vi):
        """content tokens: lemma numbers, with each divine-name group collapsed to one NAME token; returns (tokens, group index or None per token)"""
        W = V[vi][4]; starts = {G[gi][1]: gi for gi in GV[vi]}; out = []; own = []; i = 0
        while i < len(W):
            if i in starts:
                out.append('NAME'); own.append(starts[i]); i += G[starts[i]][2]
            else:
                out.append(S(W[i])); own.append(None); i += 1
        return out, own
    T = {vi: toks(vi) for vi in src + chr_}
    df = collections.Counter()
    for vi in src + chr_:
        for t in set(T[vi][0]): df[t] += 1
    N = len(src) + len(chr_)
    w = lambda t: 0.0 if t == 'NAME' or t in NAMEL else math.log(N / df[t])
    bag = {vi: collections.Counter(t for t in T[vi][0] if t != 'NAME' and t not in NAMEL) for vi in T}
    wsum = {vi: sum(w(t) * c for t, c in bag[vi].items()) for vi in T}
    inv = collections.defaultdict(set)
    for vi in src:
        for t in bag[vi]:
            if df[t] <= 150: inv[t].add(vi)
    def sim(a, b):
        inter = sum(w(t) * min(c, bag[b][t]) for t, c in bag[a].items() if t in bag[b])
        return 2 * inter / (wsum[a] + wsum[b]) if wsum[a] + wsum[b] else 0
    cand = {}
    for c in chr_:
        pool = collections.Counter()
        for t in bag[c]:
            for s_ in inv.get(t, ()): pool[s_] += 1
        best = sorted(((sim(c, s_), s_) for s_, n in pool.items() if n >= 2), reverse=True)[:4]
        cand[c] = best
    match = {}
    for c in chr_:                                   # confident matches first
        if cand[c] and cand[c][0][0] >= 0.62 and (len(cand[c]) == 1 or cand[c][0][0] - cand[c][1][0] >= 0.08 or cand[c][1][0] < 0.5): match[c] = cand[c][0][1]
    changed = True
    while changed:                                   # then grow runs: a weaker match is kept when it continues its neighbour's place in the source
        changed = False
        for c in chr_:
            if c in match: continue
            for nb in (c - 1, c + 1):
                if nb in match:
                    for sc, s_ in cand[c]:
                        if sc >= 0.33 and abs(s_ - (match[nb] + (c - nb))) <= 2: match[c] = s_; changed = True; break
                if c in match: break
    # drop isolated matches that are not very strong (formulae)
    keep = {}
    for c, s_ in match.items():
        nbr = any((c + k) in match and abs(match[c + k] - (s_ + k)) <= 3 for k in (-2, -1, 1, 2))
        sc = sim(c, s_)
        if nbr or sc >= 0.8: keep[c] = (s_, sc)
    # compare names
    cmp_ = []
    for c in sorted(keep):
        s_, sc = keep[c]; (ta, oa), (tb, ob) = T[s_], T[c]
        sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False); amap = {}
        for a0, b0, n in sm.get_matching_blocks():
            for k in range(n): amap[a0 + k] = b0 + k
        # opcodes 'replace' of equal length also align position by position
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'replace' and (i2 - i1) == (j2 - j1):
                for k in range(i2 - i1): amap[i1 + k] = j1 + k
        usedb = set()
        for ia, ga in enumerate(oa):
            if ga is None: continue
            jb = amap.get(ia); gb = ob[jb] if jb is not None else None
            if gb is not None: usedb.add(gb); cmp_.append([c, s_, gb, ga])
            else: cmp_.append([c, s_, -1, ga])
        for jb, gb in enumerate(ob):
            if gb is not None and gb not in usedb: cmp_.append([c, s_, gb, -1])
    pairs = [[c, keep[c][0], round(keep[c][1], 2)] for c in sorted(keep)]
    blocks = []
    for c, s_, sc in pairs:
        if blocks and c - blocks[-1][1] <= 2 and 0 <= s_ - blocks[-1][3] <= 6: blocks[-1][1] = c; blocks[-1][3] = max(blocks[-1][3], s_); blocks[-1][4] += 1
        else: blocks.append([c, c, s_, s_, 1])
    return pairs, blocks, cmp_
if __name__ == '__main__':
    d = load(); V = d['v']; G = d['g']
    pairs, blocks, cmp_ = run(d)
    B = ['', '', '', '', '', '', '', 'שמא', 'שמב', 'מלא', 'מלב', 'דהא', 'דהב']
    r = lambda vi: f"{B[V[vi][0]]}{V[vi][1]}:{V[vi][2]}"
    print('matched pesukim', len(pairs), 'blocks', len(blocks), 'name comparisons', len(cmp_))
    for b in blocks:
        if b[4] >= 3: print(f"{r(b[0])}–{r(b[1]).split('א',1)[-1] if False else r(b[1])} ← {r(b[2])}–{r(b[3])} ({b[4]})", end=' | ')
    print(); print('small blocks:', sum(1 for b in blocks if b[4] < 3), [f"{r(b[0])}←{r(b[2])}" for b in blocks if b[4] < 3][:40])
