#!/usr/bin/env python3
"""Append hand readings to labels6.HAND after checking that each one points at a real name.
usage: add_hand.py Is "1:4 את a; 1:9 לולי a; ..."     (book code, then pasuk · word before the name · voice)"""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PIPE = os.path.join(ROOT, 'pipeline')
import json, sys, re
sys.path.insert(0, PIPE)
from groups import find_groups, strip
import slots
code, text = sys.argv[1], sys.argv[2]
BKC = {'Is': 'Isa', 'Je': 'Jer', 'Ezk': 'Ezek'}
vs = json.load(open(os.path.join(PIPE, 'verses.json'))); gs = [g for g in find_groups(vs) if vs[g['vi']]['b'] == BKC[code]]
byv = {}
for g in gs: byv.setdefault((vs[g['vi']]['c'], vs[g['vi']]['v']), []).append(g)
new = []; bad = []
for ent in [e.strip() for e in text.split(';') if e.strip()]:
    ref, prev, lab = ent.split(' ', 2)
    if prev == '-': prev = ''
    c, v = map(int, ref.split(':'))
    hit = [g for g in byv.get((c, v), []) if (strip(vs[g['vi']]['w'][g['i'] - 1]['t']).replace('־', '') if g['i'] else '') == prev and slots.slot(vs, g) not in ('k', 'n', 'a', 'd')]
    if not hit: bad.append(ent)
    else: new.append(f"('{code}{ref}', '{prev}', '{lab}')")
if bad: print('NOT FOUND:', ' ; '.join(bad))
p = os.path.join(PIPE, 'labels6.py'); s = open(p, encoding='utf8').read()
mark = "]\nREAD_BY_HAND"
assert s.count(mark) == 1
s = s.replace(mark, "    " + ', '.join(new) + ",\n" + mark) if new else s
open(p, 'w', encoding='utf8').write(s); print('added', len(new))
