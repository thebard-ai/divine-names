#!/usr/bin/env python3
"""Minimal Text-Fabric reader for the ETCBC BHSA files we need. Caches a compact per-verse structure.
usage: bhsa.py  -> writes bhsa.json : {book: {"c:v": {"w":[[cons,lex,clause],...]}}, "clauses": {id:[txt, [slots...]]}}"""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIPE = os.path.join(ROOT, 'pipeline')
import json, os, sys, re
D = os.path.join(ROOT, 'sources', 'bhsa')
def lines(name):
    with open(f'{D}/{name}.tf', encoding='utf8') as f:
        for ln in f:
            if ln.startswith('@'): continue
            ln = ln.rstrip('\n')
            yield ln
def spec(s):
    out = []
    for part in s.split(','):
        if '-' in part:
            a, b = part.split('-'); out.extend(range(int(a), int(b) + 1))
        else: out.append(int(part))
    return out
def node_feature(name):
    d = {}; cur = 0; started = False
    for ln in lines(name):
        if not started:
            if ln == '': started = True
            continue
        if '\t' in ln:
            ns, val = ln.split('\t', 1)
            for n in spec(ns): d[n] = val
            cur = spec(ns)[-1]
        else:
            cur += 1; d[cur] = ln
    return d
def load():
    otype = []
    for ln in lines('otype'):
        if not ln: continue
        ns, t = ln.split('\t'); a, b = ns.split('-'); otype.append((int(a), int(b), t))
    T = {t: (a, b) for a, b, t in otype}
    maxslot = T['word'][1]
    slots = {}; cur = maxslot; started = False
    for ln in lines('oslots'):
        if not started:
            if ln == '': started = True
            continue
        if '\t' in ln:
            ns, val = ln.split('\t', 1); cur = int(ns)
        else:
            cur += 1; val = ln
        slots[cur] = val
    return T, slots
if __name__ == '__main__':
    T, slots = load()
    print({t: T[t] for t in T})
    txt = node_feature('txt'); book = node_feature('book'); chap = node_feature('chapter'); verse = node_feature('verse')
    lex = node_feature('lex'); cons = node_feature('g_cons'); func = node_feature('function'); sp = node_feature('sp')
    typ = node_feature('typ')
    WANT = ['Genesis','Exodus','Leviticus','Numeri','Deuteronomium','Josua','Judices','Samuel_I','Samuel_II','Reges_I','Reges_II','Chronica_I','Chronica_II',
            'Psalmi','Proverbia','Canticum','Threni','Ecclesiastes',
            'Ruth','Daniel','Esra','Nehemia','Iob','Esther',
            'Jesaia','Jeremia','Ezechiel','Hosea','Joel','Amos','Obadia','Jona','Micha','Nahum','Habakuk','Zephania','Haggai','Sacharia','Maleachi']
    a, b = T['word']
    w2clause = {}; w2phrase = {}
    ca, cb = T['clause']
    clauses = {}
    for c in range(ca, cb + 1):
        sl = spec(slots[c]); clauses[c] = sl
        for s in sl: w2clause[s] = c
    pa, pb = T['phrase']
    for p in range(pa, pb + 1):
        for s in spec(slots[p]): w2phrase[s] = p
    va, vb = T['verse']
    out = {bk: {} for bk in WANT}
    used = set()
    for v in range(va, vb + 1):
        bk = book[v]
        if bk not in out: continue
        sl = spec(slots[v])
        out[bk][f'{chap[v]}:{verse[v]}'] = [[cons.get(s, ''), lex.get(s, ''), w2clause[s], sp.get(s, ''), func.get(w2phrase.get(s), ''), w2phrase.get(s, 0)] for s in sl]
        used.update(w2clause[s] for s in sl)
    cl = {c: [txt.get(c, ''), typ.get(c, ''), clauses[c][0]] for c in sorted(used)}
    json.dump({'v': out, 'cl': cl}, open(os.path.join(PIPE, 'bhsa.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    import collections
    for bk in WANT:
        cs = set(w[2] for vv in out[bk].values() for w in vv)
        print(bk, len(out[bk]), collections.Counter(cl[c][0] for c in cs).most_common(12))
