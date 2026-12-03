#!/usr/bin/env python3
"""Resolve the speaker of every name in יהושע–מלכים ב׳: returns {(vi, i): (class, who, how)}."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIPE = os.path.join(ROOT, 'pipeline')
import json, sys, bisect
sys.path.insert(0, PIPE)
import align, intros, labels3
from groups import strip, base
DIV = {'JHWH/', '>LHJM/'}
def resolve():
    vs, rows, keys = intros.table()
    IM = labels3.intro_map()
    missing = [k for k in keys.values() if k not in IM]; extra = [k for k in IM if k not in set(keys.values())]
    assert not missing and not extra, (missing, extra)
    _, BV, cl = align.load()
    cids = sorted(cl)
    cw = {}
    for bk, d in BV.items():
        for ref, words in d.items():
            for cons, lex, c, sp, fn, ph in words: cw.setdefault(c, []).append((lex, sp, fn))
    def divine_formula(c):
        w = cw.get(c, [])
        subj = [l for l, sp, fn in w if fn == 'Subj' and sp != 'art']
        return bool(subj) and subj[0] in DIV and any(l in ('>MR[', 'DBR[', 'YWH[') for l, sp, fn in w)
    out = json.load(open(os.path.join(PIPE, 'align.json')))
    res = {}
    CODE = intros.CODE
    for o in out:
        v = vs[o['vi']]; k = (o['vi'], o['i'])
        if v['b'] not in CODE: continue
        if not o['intro']:
            res[k] = ('N', '', 'n'); continue
        lab = IM[keys[o['intro']]]
        sc, sw = lab.split(':', 1)
        if sc == 'N':
            res[k] = ('N', '', 'n'); continue          # labelled by hand as narration after all
        how = 'q'
        T = o['txt']; qs = [j for j, ch in enumerate(T) if ch == 'Q']
        if sc != 'G' and len(qs) >= 2:
            W = v['w']; prevw = W[o['i'] - 1] if o['i'] > 0 else None
            formula = prevw is not None and base(prevw['l']) == '5002' or divine_formula(o['c'])
            inside = False
            for j in qs[1:]:
                P = T[:j]; kk = bisect.bisect_left(cids, o['c']) - 1
                while kk >= 0 and cl[cids[kk]][0] != P and cids[kk] > o['intro']: kk -= 1
                if kk >= 0 and cl[cids[kk]][0] == P and divine_formula(cids[kk]): inside = True
            if inside and not formula: sw = sw + ' בשם ה׳'; how = 'b'
        res[k] = (sc, sw, how)
    import labels4, labels5
    ref = lambda vi: (CODE.get(vs[vi]['b']), vs[vi]['c'], vs[vi]['v'])
    for (vi, i), r in list(res.items()):               # איוב: a dialogue name without a tagged speaker takes the chapter's speaker
        b, c, n = ref(vi)
        if b == 'Job' and r[0] == 'N' and c in labels5.JOB_SPEAKER and (c, n) not in labels5.JOB_HEADERS:
            res[(vi, i)] = tuple(labels5.JOB_SPEAKER[c].split(':', 1)) + ('c',)
    for bk, c1, v1, c2, v2, lab in labels5.RANGES:
        hit = [k for k in res if ref(k[0])[0] == bk and (c1, v1) <= ref(k[0])[1:] <= (c2, v2)]
        assert hit, (bk, c1, v1)
        for k in hit: res[k] = tuple(lab.split(':', 1)) + ('v',)
    V5 = {k: v for k, v in labels5.VERSES.items() if not k.startswith('Ps')}      # psalm superscriptions are applied with the poetry
    for key_, lab in list(labels3.VERSES.items()) + list(labels4.VERSES.items()) + list(V5.items()):
        hit = [(vi, i) for (vi, i) in res if CODE.get(vs[vi]['b']) and f"{CODE[vs[vi]['b']]}{vs[vi]['c']}:{vs[vi]['v']}" == key_]
        assert hit, key_
        hit.sort(); parts = lab.split(',')
        if len(parts) == 1: parts = parts * len(hit)
        assert len(parts) == len(hit), key_
        for h, p in zip(hit, parts):
            res[h] = tuple(p.split(':', 1)) + ('v',) if ':' in p else (p, '', 'v')
    return vs, res
if __name__ == '__main__':
    import collections
    vs, res = resolve()
    print(collections.Counter(r[0] for r in res.values()))
    print('בשם ה׳:', ' '.join(f"{vs[vi]['b']}{vs[vi]['c']}:{vs[vi]['v']}" for (vi, i), r in sorted(res.items()) if r[2] == 'b'))
    c = collections.Counter(r[1] for r in res.values() if r[0] == 'U'); print('U', dict(c))
