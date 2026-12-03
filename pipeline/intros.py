#!/usr/bin/env python3
"""List the unique speech-introducing clauses for the names in a book, for hand labelling."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIPE = os.path.join(ROOT, 'pipeline')
import json, sys, collections
sys.path.insert(0, PIPE)
import align
from groups import strip
CODE = {'Josh': 'Jos', 'Judg': 'Jdg', '1Sam': '1S', '2Sam': '2S', '1Kgs': '1K', '2Kgs': '2K', '1Chr': '1C', '2Chr': '2C',
        'Ruth': 'Ru', 'Dan': 'Da', 'Ezra': 'Ezr', 'Neh': 'Ne', 'Job': 'Job'}
def table():
    vs, BV, cl = align.load()
    out = json.load(open(os.path.join(PIPE, 'align.json')))
    c2ref = {}
    for bk, d in BV.items():
        for ref, words in d.items():
            for w in words: c2ref.setdefault(w[2], ref)
    rows = collections.OrderedDict()
    for o in out:
        if not o['intro'] or vs[o['vi']]['b'] not in CODE: continue      # נביאים אחרונים go by rule (speak6)
        v = vs[o['vi']]
        r = rows.setdefault(o['intro'], {'b': v['b'], 'iref': c2ref[o['intro']], 'itext': o['itext'], 'isubj': o['isubj'], 'names': []})
        r['names'].append(o)
    # stable key: book code + intro verse + letter if several intros in one verse
    cnt = collections.Counter(); keys = {}
    for cid, r in rows.items():
        base_ = CODE[r['b']] + r['iref']; cnt[base_] += 1
        keys[cid] = base_ + ('' if cnt[base_] == 1 else 'abcdefgh'[cnt[base_] - 1])
    return vs, rows, keys
if __name__ == '__main__':
    vs, rows, keys = table()
    for cid, r in rows.items():
        if r['b'] not in sys.argv[1:]: continue
        n = r['names']; v0 = vs[n[0]['vi']]; v1 = vs[n[-1]['vi']]
        W = [strip(w['t']) for w in v0['w']]; i = n[0]['i']
        ctx = ' '.join(W[max(0, i - 3):i + 3])
        span = f"{v0['c']}:{v0['v']}" + ('' if (v0['c'], v0['v']) == (v1['c'], v1['v']) else f"–{v1['c']}:{v1['v']}")
        it = ' '.join(r['itext'].split()[:7])
        print(f"{keys[cid]} {it} ▸{span} ×{len(n)} {ctx if not r['isubj'] else ''}")
