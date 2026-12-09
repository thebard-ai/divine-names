#!/usr/bin/env python3
"""Synoptic pairs: align דברי הימים with שמואל and מלכים pasuk by pasuk by shared vocabulary, then compare the divine names word for word.
Matching ignores the divine names themselves, so a changed name cannot make or break a match."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIPE = os.path.join(ROOT, 'pipeline')
import json, gzip, math, collections, difflib, re
NAMEL = {'3068', '3069', '430', '410', '136', '433', '7706', '3050', '6635', '426'}
def tokens(V, G, L, GV, vi):
    """content tokens of a pasuk: lemma numbers, each divine-name group collapsed to one NAME token; (tokens, group index or None per token)"""
    W = V[vi][4]; starts = {G[gi][1]: gi for gi in GV[vi]}; out = []; own = []; i = 0
    while i < len(W):
        if i in starts:
            out.append('NAME'); own.append(starts[i]); i += G[starts[i]][2]
        else:
            out.append(L[W[i][1]][0].split()[0]); own.append(None); i += 1
    return out, own
def compare_names(A, B, c, s_):
    """Line up two tokenised pesukim word for word and return [c, s_, name in B or -1, name in A or -1] for every name."""
    (ta, oa), (tb, ob) = A, B; rows = []
    sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False); amap = {}
    for a0, b0, n in sm.get_matching_blocks():
        for k in range(n): amap[a0 + k] = b0 + k
    for tag, i1, i2, j1, j2 in sm.get_opcodes():          # a 'replace' of equal length also lines up position by position
        if tag == 'replace' and (i2 - i1) == (j2 - j1):
            for k in range(i2 - i1): amap[i1 + k] = j1 + k
    usedb = set()
    for ia, ga in enumerate(oa):
        if ga is None: continue
        jb = amap.get(ia); gb = ob[jb] if jb is not None else None
        if gb is not None: usedb.add(gb); rows.append([c, s_, gb, ga])
        else: rows.append([c, s_, -1, ga])
    for jb, gb in enumerate(ob):
        if gb is not None and gb not in usedb: rows.append([c, s_, gb, -1])
    return rows

# Twin passages: the same text standing twice. Listed by hand; the pesukim inside each pair are matched by shared words.
# (first text: book, chapter, verse, chapter, verse) (second text: the same)
TWINS = [
    ('שמואל ב׳ כ״ב · תהלים י״ח', ('2Sam', 22, 1, 22, 51), ('Ps', 18, 1, 18, 51)),
    ('תהלים י״ד · תהלים נ״ג', ('Ps', 14, 1, 14, 7), ('Ps', 53, 1, 53, 7)),
    ('תהלים מ׳ · תהלים ע׳', ('Ps', 40, 14, 40, 18), ('Ps', 70, 1, 70, 6)),
    ('תהלים נ״ז · תהלים ק״ח', ('Ps', 57, 8, 57, 12), ('Ps', 108, 2, 108, 6)),
    ('תהלים ס׳ · תהלים ק״ח', ('Ps', 60, 7, 60, 14), ('Ps', 108, 7, 108, 14)),
    ('תהלים ל״א · תהלים ע״א', ('Ps', 31, 2, 31, 4), ('Ps', 71, 1, 71, 3)),
    ('תהלים קט״ו · תהלים קל״ה', ('Ps', 115, 4, 115, 11), ('Ps', 135, 15, 135, 20)),
    ('תהלים ק״ה · דברי הימים א׳ ט״ז', ('Ps', 105, 1, 105, 15), ('1Chr', 16, 8, 16, 22)),
    ('תהלים צ״ו · דברי הימים א׳ ט״ז', ('Ps', 96, 1, 96, 13), ('1Chr', 16, 23, 16, 33)),
    ('תהלים ק״ו · דברי הימים א׳ ט״ז', ('Ps', 106, 1, 106, 48), ('1Chr', 16, 34, 16, 36)),
    ('תהלים קל״ב · דברי הימים ב׳ ו׳', ('Ps', 132, 8, 132, 10), ('2Chr', 6, 41, 6, 42)),
    ('דברי הימים ב׳ ל״ו · עזרא א׳', ('2Chr', 36, 22, 36, 23), ('Ezra', 1, 1, 1, 3)),
    ('מלכים ב׳ י״ח–כ׳ · ישעיהו ל״ו–ל״ט', ('2Kgs', 18, 13, 20, 19), ('Isa', 36, 1, 39, 8)),
    ('מלכים ב׳ כ״ד–כ״ה · ירמיהו נ״ב', ('2Kgs', 24, 18, 25, 30), ('Jer', 52, 1, 52, 34)),
    ('ישעיהו ב׳ · מיכה ד׳', ('Isa', 2, 2, 2, 4), ('Mic', 4, 1, 4, 3)),
]
def twins(d):
    V = d['v']; G = d['g']; L = d['L']; BKN = d['bk']
    GV = collections.defaultdict(list)
    for gi, g in enumerate(G): GV[g[0]].append(gi)
    def rng(b, c1, v1, c2, v2):
        bi = BKN.index(b); return [vi for vi, v in enumerate(V) if v[0] == bi and (c1, v1) <= (v[1], v[2]) <= (c2, v2)]
    sets = []; cmp_ = []; npairs = 0
    for si, (title, a, b) in enumerate(TWINS):
        A = rng(*a); B = rng(*b); TA = {vi: tokens(V, G, L, GV, vi) for vi in A}; TB = {vi: tokens(V, G, L, GV, vi) for vi in B}
        bag = lambda t: collections.Counter(x for x in t[0] if x != 'NAME' and x not in NAMEL)
        used = set(); n = 0
        for vb in B:
            cb = bag(TB[vb]); best = (0, None)
            for va in A:
                ca = bag(TA[va]); inter = sum((ca & cb).values()); tot = sum(ca.values()) + sum(cb.values())
                sc = 2 * inter / tot if tot else 0
                if sc > best[0] and va not in used: best = (sc, va)
            if best[0] >= 0.4:
                used.add(best[1]); n += 1
                cmp_ += [r + [si] for r in compare_names(TA[best[1]], TB[vb], vb, best[1])]
        sets.append([title, A[0], A[-1], B[0], B[-1], n]); npairs += n
    return {'sets': sets, 'cmp': cmp_, 'pairs': npairs}
def load():
    site_dir = os.path.join(ROOT, 'site')
    d = json.load(open(os.path.join(site_dir, 'data.json'), encoding='utf8'))
    if d['v'] and isinstance(d['v'][0][4], int):
        words = []
        for si in range(4):
            with gzip.open(os.path.join(site_dir, f'words-{si}.json.gz'), 'rt', encoding='utf8') as fh:
                words.extend(json.load(fh))
        for r, w in zip(d['v'], words):
            r[4] = w
    return d
def run(d):
    V = d['v']; G = d['g']; L = d['L']; NK = d['nk']
    S = lambda w: L[w[1]][0].split()[0]
    BKN = d['bk']; SRC = {BKN.index(b) for b in ('1Sam', '2Sam', '1Kgs', '2Kgs')}; CHR = {BKN.index(b) for b in ('1Chr', '2Chr')}
    src = [vi for vi, v in enumerate(V) if v[0] in SRC]              # שמואל א׳ – מלכים ב׳
    chr_ = [vi for vi, v in enumerate(V) if v[0] in CHR]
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
        cmp_ += compare_names(T[keep[c][0]], T[c], c, keep[c][0])
    pairs = [[c, keep[c][0], round(keep[c][1], 2)] for c in sorted(keep)]
    blocks = []
    for c, s_, sc in pairs:
        if blocks and c - blocks[-1][1] <= 2 and 0 <= s_ - blocks[-1][3] <= 6: blocks[-1][1] = c; blocks[-1][3] = max(blocks[-1][3], s_); blocks[-1][4] += 1
        else: blocks.append([c, c, s_, s_, 1])
    return pairs, blocks, cmp_
if __name__ == '__main__':
    d = load(); V = d['v']; G = d['g']
    pairs, blocks, cmp_ = run(d)
    B = d['bk']
    r = lambda vi: f"{B[V[vi][0]]}{V[vi][1]}:{V[vi][2]}"
    print('matched pesukim', len(pairs), 'blocks', len(blocks), 'name comparisons', len(cmp_))
    for b in blocks:
        if b[4] >= 3: print(f"{r(b[0])}–{r(b[1]).split('א',1)[-1] if False else r(b[1])} ← {r(b[2])}–{r(b[3])} ({b[4]})", end=' | ')
    print(); print('small blocks:', sum(1 for b in blocks if b[4] < 3), [f"{r(b[0])}←{r(b[2])}" for b in blocks if b[4] < 3][:40])
