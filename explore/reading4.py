#!/usr/bin/env python3
"""Reading 4, tested: at the end of בראשית the name recedes; at the end of מלכים the name stays and the voice goes."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIPE = os.path.join(ROOT, 'pipeline')
import sys, json, collections, re
sys.path.insert(0, PIPE); import synoptic
def run():
    d = synoptic.load(); V = d['v']; G = d['g']; L = d['L']; NT = d['nt']; REV = d['rev']
    YF = ('YHVH', 'YHVH_ELOHIM', 'YHVH_ELOHEI', 'YHVH_TZEVAOT')
    isY = lambda g: g[4] != 'C' and g[3] in YF
    isE = lambda g: g[4] != 'C' and g[3] == 'ELOHIM' and g[12] not in ('c', 'x')
    inrev = set()
    for r in REV:
        for vi in range(r[3], r[4] + 1): inrev.add(vi)
    BL = [('בראשית א׳–י״א', 0, 1, 11), ('בראשית י״ב–כ״ה', 0, 12, 25), ('בראשית כ״ו–ל״ו', 0, 26, 36), ('בראשית ל״ז–נ׳', 0, 37, 50),
          ('שמות', 1, 1, 99), ('ויקרא', 2, 1, 99), ('במדבר', 3, 1, 99), ('דברים', 4, 1, 99), ('יהושע', 5, 1, 99), ('שופטים', 6, 1, 99),
          ('שמואל א׳', 7, 1, 99), ('שמואל ב׳', 8, 1, 99), ('מלכים א׳ א׳–י״א', 9, 1, 11), ('מלכים א׳ י״ב–כ״ב', 9, 12, 22),
          ('מלכים ב׳ א׳–י״ג', 10, 1, 13), ('מלכים ב׳ י״ד–כ׳', 10, 14, 20), ('מלכים ב׳ כ״א–כ״ה', 10, 21, 25)]
    rows = []
    for name, b, c1, c2 in BL:
        vis = [vi for vi, v in enumerate(V) if v[0] == b and c1 <= v[1] <= c2]; vs_ = set(vis); n = len(vis)
        gs = [g for g in G if g[0] in vs_]
        nY = sum(1 for g in gs if isY(g) and g[7] == 'N'); nYs = sum(1 for g in gs if isY(g) and g[7] == 'N' and g[9] == 's')
        nE = sum(1 for g in gs if isE(g) and g[7] == 'N'); pY = sum(1 for g in gs if isY(g) and g[7] in ('A', 'U', 'K')); pE = sum(1 for g in gs if isE(g) and g[7] in ('A', 'U', 'K'))
        addr = sum(1 for vi in vis if vi in inrev); nrev = sum(1 for r in REV if r[3] in vs_)
        rows.append({'name': name, 'n': n, 'narrY': nY, 'narrYsubj': nYs, 'narrE': nE, 'pplY': pY, 'pplE': pE, 'addr': addr, 'nrev': nrev,
                     'b': b, 'c1': c1, 'c2': c2})
    return d, rows
if __name__ == '__main__':
    d, rows = run()
    r100 = lambda a, n: f"{100 * a / n:5.1f}"
    print('block | pesukim | narrator ה׳ /100 | as subject /100 | narrator אלהים /100 | people ה׳ : אלהים | address pesukim /100 | addresses')
    for r in rows:
        print(f"{r['name']:18} {r['n']:5} | {r100(r['narrY'], r['n'])} | {r100(r['narrYsubj'], r['n'])} | {r100(r['narrE'], r['n'])} | {r['pplY']:3}:{r['pplE']:<3} | {r100(r['addr'], r['n'])} | {r['nrev']}")
    # modes of address by book
    REV = d['rev']; V = d['v']
    def kind(m):
        if 'שאל' in m or 'אפוד' in m or 'ויבקש' in m: return 'answer to an inquiry'
        if 'דבר ה' in m or 'דבר האלהים' in m: return 'the word came to'
        if 'מלאך' in m or 'שר צבא' in m: return 'angel'
        return 'direct'
    c = collections.defaultdict(collections.Counter)
    for r in REV:
        if r[0].startswith('n'): c[V[r[3]][0]][kind(r[5])] += 1
    for b in sorted(c): print(b, dict(c[b]))
    # last narrator ה׳ as subject, last address in Kings
    G = d['g']
    last = [(V[g[0]][1], V[g[0]][2]) for g in G if V[g[0]][0] == 10 and g[7] == 'N' and g[9] == 's' and g[3].startswith('YHVH')][-3:]
    print('last narrator-subject ה׳ in מלכים ב׳:', last)
