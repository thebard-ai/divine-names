#!/usr/bin/env python3
"""Wider run of test 13: every אני / אנכי outside the original sample, with its speaker context, for hand coding of the direction."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PIPE = os.path.join(ROOT, 'pipeline')
import json, re, sys, bisect, difflib
sys.path.insert(0, PIPE)
import align, intros, labels3, labels2 as L2
from groups import strip, base
BK = {'Gen': 'G', 'Exod': 'E', 'Lev': 'L', 'Num': 'N', 'Deut': 'D', 'Josh': 'Jos', 'Judg': 'Jdg', '1Sam': '1S', '2Sam': '2S', '1Kgs': '1K', '2Kgs': '2K'}
NEV = ('Josh', 'Judg', '1Sam', '2Sam', '1Kgs', '2Kgs')
def torah_label(v):
    k = f"{BK[v['b']]}{v['c']}:{v['v']}"
    if k in L2.VERSES: return L2.VERSES[k].split(',')[0]
    for b, c1, v1, c2, v2, lab in L2.RANGES:
        if b == BK[v['b']] and (c1, v1) <= (v['c'], v['v']) <= (c2, v2):
            return {'G': 'G:ה׳', 'M': 'A:משה'}.get(lab, lab)
    return 'N'
def rows():
    vs, BV, cl = align.load()
    _, irows, ikeys = intros.table(); IM = labels3.intro_map()
    cids = sorted(cl)
    ctext = {}; csubj = {}
    for bk, d in BV.items():
        for ref, words in d.items():
            for cons, lex, c, sp, fn, ph in words:
                ctext.setdefault(c, []).append(align.heb(cons))
                if fn == 'Subj': csubj.setdefault(c, []).append(lex)
    out = []
    for vi, v in enumerate(vs):
        old = v['b'] == 'Gen' or (v['b'] == 'Exod' and v['c'] <= 20)
        if old: continue
        for i, w in enumerate(v['w']):
            b = base(w['l'])
            if b not in ('589', '595'): continue
            form = 'אנכי' if b == '595' else 'אני'
            key = f"{BK[v['b']]}{v['c']}:{v['v']}#{i}"
            T = [strip(x['t']) for x in v['w']]
            ctx = ' '.join(T[max(0, i - 3):i]) + ' «' + T[i] + '» ' + ' '.join(T[i + 1:i + 5])
            auto = None; who = ''
            if v['b'] in NEV:
                bw = BV[align.NEW[v['b']]][f"{v['c']}:{v['v']}"]
                A = [align.letters(x['t']) for x in v['w']]; Bc = [align.heb(x[0]) for x in bw]
                sa, sb = ''.join(A), ''.join(Bc); endA = sum(len(x) for x in A[:i + 1]) - 1; pb = endA
                if sa != sb:
                    for a0, b0, n in difflib.SequenceMatcher(None, sa, sb, autojunk=False).get_matching_blocks():
                        if a0 <= endA < a0 + n: pb = b0 + (endA - a0)
                acc = 0; c = bw[-1][2]
                for x in bw:
                    acc += len(align.heb(x[0]))
                    if pb < acc: c = x[2]; break
                if 'Q' in cl[c][0]:
                    k = bisect.bisect_left(cids, c) - 1
                    while k >= 0 and 'Q' in cl[cids[k]][0]: k -= 1
                    ic = cids[k]
                    who = ' '.join(ctext.get(ic, [])[:6])
                    lab = IM.get(ikeys.get(ic, ''), '')
                    sj = csubj.get(ic, [])
                    if lab.startswith('G') or (sj and sj[0] in ('JHWH/', '>LHJM/')) or (len(sj) > 1 and sj[0] == 'ML>K/' and sj[1] in ('JHWH/', '>LHJM/')): auto = 'G'
                    if lab: who = lab.split(':', 1)[1] + ' | ' + who
                else: who = '(narration)'
            else:
                lab = torah_label(v); who = lab.split(':', 1)[1] if ':' in lab else lab
                if lab.startswith('G'): auto = 'G'
            out.append({'key': key, 'vi': vi, 'i': i, 'form': form, 'ctx': ctx, 'who': who, 'auto': auto})
    return out
if __name__ == '__main__':
    R = rows(); import collections
    print(len(R), collections.Counter(r['auto'] for r in R), collections.Counter(r['key'][:2] for r in R))
    json.dump(R, open(os.path.join(PIPE, 'coding', 't13w_rows.json'), 'w'), ensure_ascii=False)
    sel = sys.argv[1] if len(sys.argv) > 1 else ''
    n = 0
    for r in R:
        if r['auto'] == 'G' and sel != 'G': continue
        if r['auto'] != 'G' and sel == 'G': continue
        if sel and sel != 'G' and not r['key'].startswith(tuple(sel.split(','))): continue
        print(f"{n}|{r['key']} {r['form']} [{r['who'][:38]}] {r['ctx']}"); n += 1
