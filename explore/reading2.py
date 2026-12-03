#!/usr/bin/env python3
"""Reading 2, tested: which name owns divine anger and divine favour. Direct scan of the text (no syntax heuristic):
a feeling-noun in construct right before a name (אף ה׳), or a feeling-verb with a name within two words after it or right before it."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIPE = os.path.join(ROOT, 'pipeline')
import json, collections, re
def run():
    d = json.load(open(os.path.join(ROOT, 'site', 'data.json'))); V = d['v']; G = d['g']; L = d['L']; NT = d['nt']
    YF = ('YHVH', 'YHVH_ELOHIM', 'YHVH_ELOHEI', 'YHVH_TZEVAOT')
    def fam(g):
        if g[4] == 'C': return 'C'
        if g[3] in YF: return 'Y'
        if g[3] == 'ELOHIM': return 'EX' if g[12] in ('c', 'x') else 'E'
        return 'o'
    GV = collections.defaultdict(list)
    for gi, g in enumerate(G): GV[g[0]].append(gi)
    S = lambda w: L[w[1]][0].split()[0]
    ANG_V = {'7107': 'קצף', '599': 'התאנף', '3707': 'כעס', '7065': 'קנא', '2194': 'זעם'}
    ANG_N = {'639': 'אף', '2534': 'חמה', '7068': 'קנאה', '2740': 'חרון', '5678': 'עברה', '7110': 'קצף', '3708': 'כעס'}
    FAV_V = {'157': 'אהב', '5162': 'נחם', '2654': 'חפץ', '7521': 'רצה', '2550': 'חמל', '7355': 'רחם', '2603': 'חנן', '2836': 'חשק'}
    FAV_N = {'160': 'אהבה', '2617': 'חסד', '7356': 'רחמים'}
    out = []
    for vi, v in enumerate(V):
        W = v[4]; starts = {G[gi][1]: gi for gi in GV[vi]}
        seen = set()
        for i, w in enumerate(W):
            s = S(w)
            for kind, NN, VV in (('anger', ANG_N, ANG_V), ('favour', FAV_N, FAV_V)):
                gi = None; word = None
                if s in NN and (i + 1) in starts: gi = starts[i + 1]; word = NN[s]
                elif s in VV:
                    word = VV[s]
                    for j in (i + 1, i + 2):
                        if j in starts: gi = starts[j]; break
                    if gi is None:
                        for g2 in GV[vi]:
                            if G[g2][1] + G[g2][2] == i: gi = g2
                if gi is not None and (gi, kind) not in seen:
                    seen.add((gi, kind)); out.append({'g': gi, 'kind': kind, 'word': word, 'fam': fam(G[gi]), 'vi': vi, 'i': i})
    return d, out
if __name__ == '__main__':
    d, out = run(); V = d['v']; G = d['g']; NT = d['nt']
    B = ['בר', 'שמ', 'ויק', 'במ', 'דב', 'יהו', 'שופ', 'שמא', 'שמב', 'מלא', 'מלב']
    st = lambda t: re.sub('[^א-ת]', '', t)
    for kind in ('anger', 'favour'):
        o = [x for x in out if x['kind'] == kind]
        print(kind, len(o), dict(collections.Counter(x['fam'] for x in o)), 'Torah', dict(collections.Counter(x['fam'] for x in o if x['vi'] < NT)), 'Prophets', dict(collections.Counter(x['fam'] for x in o if x['vi'] >= NT)))
        print('  by word', {w: dict(collections.Counter(x['fam'] for x in o if x['word'] == w)) for w in sorted({x['word'] for x in o})})
        for x in o:
            if x['fam'] != 'Y':
                v = V[x['vi']]; W = [st(w[0]) for w in v[4]]
                print('   ', x['fam'], f"{B[v[0]]}{v[1]}:{v[2]}", G[x['g']][7], G[x['g']][8], '|', ' '.join(W[max(0, x['i'] - 2):x['i'] + 5]))
