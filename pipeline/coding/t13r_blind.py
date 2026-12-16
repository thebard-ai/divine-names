#!/usr/bin/env python3
"""Blind check of Control 10 (אני / אנכי in נביאים אחרונים and כתובים): a random 150 of the 714 pronouns in t13r_rows.json, with same-chapter neighbour pesukim, target pronoun as ▢ and other אני/אנכי as ▫, no book or reference."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PIPE = os.path.join(ROOT, 'pipeline')
import sys, json, random, re
sys.path.insert(0, PIPE)
import synoptic
d = synoptic.load(); V = d['v']; L = d['L']; BK = d['bk']
clean = lambda t: re.sub('[^א-ת ]', '', t.replace('־', ' ')).strip()
rows = json.load(open(os.path.join(PIPE, 'coding', 't13r_rows.json'), encoding='utf8'))
vidx = {f"{BK[v[0]]}{v[1]}:{v[2]}": vi for vi, v in enumerate(V)}
def sample():
    random.seed(150714); return sorted(random.sample(range(len(rows)), 150), key=lambda x: random.random())
def pasuk(vi, target_i=None):
    out = []
    for j, w in enumerate(V[vi][4]):
        lem0 = L[w[1]][0].split()[0]; cw = clean(w[0])
        if j == target_i: out.append(('ו' if cw.startswith('ואנ') else '') + '▢')
        elif lem0 in ('589', '595'): out.append(('ו' if cw.startswith('ואנ') else '') + '▫')
        elif cw: out.append(cw)
    return ' '.join(out)
def line(key_str):
    ref, idx_s = key_str.split('#'); vi = vidx[ref]; ti = int(idx_s); v = V[vi]; parts = []
    if vi > 0 and V[vi - 1][0] == v[0] and V[vi - 1][1] == v[1]: parts.append(pasuk(vi - 1))
    parts.append(pasuk(vi, ti))
    if vi + 1 < len(V) and V[vi + 1][0] == v[0] and V[vi + 1][1] == v[1]: parts.append(pasuk(vi + 1))
    return ' / '.join(parts)
if __name__ == '__main__':
    S = sample()
    json.dump([rows[i][0] for i in S], open(os.path.join(PIPE, 'coding', 't13r_blind_sample.json'), 'w'))
    for n, i in enumerate(S, 1): print(f"{n}. {line(rows[i][0])}")
