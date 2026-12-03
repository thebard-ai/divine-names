#!/usr/bin/env python3
"""Candidates for התגלויות in יהושע–מלכים ב׳: narrative clauses whose subject is God, מלאך ה׳ or דבר ה׳ with a verb of speaking or appearing, and how far the quoted speech after them runs."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIPE = os.path.join(ROOT, 'pipeline')
import json, sys, collections
sys.path.insert(0, PIPE)
import align
CODE = {'Josua': 'Jos', 'Judices': 'Jdg', 'Samuel_I': '1S', 'Samuel_II': '2S', 'Reges_I': '1K', 'Reges_II': '2K'}
VERBS = {'>MR[', 'DBR[', 'QR>[', 'YWH[', 'R>H[', '<NH[', 'BW>[', 'HJH[', 'CLX[', 'JRH[', 'GLH['}
def run():
    _, BV, cl = align.load()
    cw = collections.OrderedDict(); cref = {}; clast = {}
    for bk in CODE:
        refs = sorted(BV[bk], key=lambda r: tuple(map(int, r.split(':'))))
        for ref in refs:
            for cons, lex, c, sp, fn, ph in BV[bk][ref]:
                cw.setdefault(c, []).append((align.heb(cons), lex, sp, fn))
                cref.setdefault(c, (bk, ref)); clast[c] = (bk, ref)
    cids = sorted(cw)
    out = []
    for k, c in enumerate(cids):
        if 'Q' in cl[c][0]: continue
        w = cw[c]
        subj = [l for h, l, sp, fn in w if fn == 'Subj' and sp != 'art']
        if not subj: continue
        div = subj[0] in ('JHWH/', '>LHJM/') or (subj[0] in ('ML>K/', 'DBR/', 'KBWD/', 'JD/', 'RWX/') and any(l in ('JHWH/', '>LHJM/') for l in subj[1:3]))
        if not div: continue
        if not any(l in VERBS for h, l, sp, fn in w): continue
        j = k + 1
        while j < len(cids) and 'Q' in cl[cids[j]][0] and cref[cids[j]][0] == cref[c][0]: j += 1
        end = clast[cids[j - 1]] if j > k + 1 else None
        out.append((CODE[cref[c][0]], cref[c][1], ' '.join(h for h, l, sp, fn in w)[:60], end[1] if end else '-'))
    return out
if __name__ == '__main__':
    cur = None
    for b, ref, text, end in run():
        if b != cur: cur = b; print('##', b)
        print(f"{ref} {text} →{end}")
