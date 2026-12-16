#!/usr/bin/env python3
"""List the names of a book for the hand reading of נביאים אחרונים: every name outside the fixed formulas, outside narration,
and outside אני ה׳ (which is God's "I" by definition), with the rule's tag and a few words of context.
usage: read_list.py Isa 1 12      (book, first chapter, last chapter)"""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PIPE = os.path.join(ROOT, 'pipeline')
import json, re, sys
sys.path.insert(0, PIPE); import synoptic
d = synoptic.load(); V = d['v']; G = d['g']; BK = d['bk']
st = lambda s: re.sub('[֑-ׇ]', '', s).replace('־', '')
b, c1, c2 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); out = []; n = 0
for g in G:
    v = V[g[0]]
    if BK[v[0]] != b or not (c1 <= v[1] <= c2) or g[14] or g[7] == 'N': continue
    n += 1; W = v[4]; i = g[1]
    out.append(f"{v[1]}:{v[2]}{'P' if g[7] == 'P' else 'a' if g[7] == 'A' else g[7]} {' '.join(st(w[0]) for w in W[max(0, i - 3):i])} [{st(W[i][0])}] {' '.join(st(w[0]) for w in W[i + g[2]:i + g[2] + 2])}")
print(n); print(' | '.join(out))
