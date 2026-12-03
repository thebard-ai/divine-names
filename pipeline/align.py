#!/usr/bin/env python3
"""Attach to every name group in the six new books its ETCBC clause, text type and the narrative clause that introduces its outermost quotation."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIPE = os.path.join(ROOT, 'pipeline')
import json, sys, re, difflib, bisect
sys.path.insert(0, PIPE)
from groups import find_groups, strip, base
NEW = {'Isa': 'Jesaia', 'Jer': 'Jeremia', 'Ezek': 'Ezechiel', 'Hos': 'Hosea', 'Joel': 'Joel', 'Amos': 'Amos', 'Obad': 'Obadia', 'Jonah': 'Jona', 'Mic': 'Micha',
       'Nah': 'Nahum', 'Hab': 'Habakuk', 'Zeph': 'Zephania', 'Hag': 'Haggai', 'Zech': 'Sacharia', 'Mal': 'Maleachi',
       'Ruth': 'Ruth', 'Dan': 'Daniel', 'Ezra': 'Esra', 'Neh': 'Nehemia', 'Job': 'Iob', 'Esth': 'Esther',
       '1Chr': 'Chronica_I', '2Chr': 'Chronica_II', 'Josh': 'Josua', 'Judg': 'Judices', '1Sam': 'Samuel_I', '2Sam': 'Samuel_II', '1Kgs': 'Reges_I', '2Kgs': 'Reges_II',
       'Gen': 'Genesis', 'Exod': 'Exodus', 'Lev': 'Leviticus', 'Num': 'Numeri', 'Deut': 'Deuteronomium'}
TR = dict(zip('>BGDHWZXVJKLMNS<PYQRFCT', 'אבגדהוזחטיכלמנסעפצקרששת'))
FIN = str.maketrans('ךםןףץ', 'כמנפצ')
def heb(s): return ''.join(TR.get(ch, '') for ch in s)
def letters(t): return re.sub('[^א-ת]', '', t).translate(FIN)
def load():
    vs = json.load(open(os.path.join(PIPE, 'verses.json')))
    B = json.load(open(os.path.join(PIPE, 'bhsa.json')))
    cl = {int(k): v for k, v in B['cl'].items()}
    return vs, B['v'], cl
def run(vs, BV, cl, books):
    gs = find_groups(vs)
    cids = sorted(cl)
    # clause -> hebrew text, subject phrase text
    ctext = {}; csubj = {}; cverb = {}
    for bk, d in BV.items():
        for ref, words in d.items():
            for cons, lex, c, sp, fn, ph in words:
                ctext.setdefault(c, []).append(heb(cons))
                if fn == 'Subj': csubj.setdefault(c, []).append(heb(cons))
                if fn == 'Pred' and sp == 'verb': cverb.setdefault(c, lex)
    out = []; bad = 0
    for g in gs:
        v = vs[g['vi']]
        if v['b'] not in books: continue
        bw = BV[NEW[v['b']]][f"{v['c']}:{v['v']}"]
        A = [letters(w['t']) for w in v['w']]
        Bc = [heb(w[0]) for w in bw]
        sa, sb = ''.join(A), ''.join(Bc)
        endA = sum(len(x) for x in A[:g['i'] + 1]) - 1   # last letter of the group's first word
        if sa == sb: pb = endA
        else:
            pb = None
            for a0, b0, n in difflib.SequenceMatcher(None, sa, sb, autojunk=False).get_matching_blocks():
                if a0 <= endA < a0 + n: pb = b0 + (endA - a0)
            if pb is None: bad += 1; pb = min(endA, len(sb) - 1)
        acc = 0; c = bw[-1][2]
        for w in bw:
            acc += len(heb(w[0]))
            if pb < acc: c = w[2]; break
        txt = cl[c][0]
        core = txt.lstrip('?')
        intro = None
        if 'Q' in core:
            k = bisect.bisect_left(cids, c) - 1
            while k >= 0 and 'Q' in cl[cids[k]][0]: k -= 1
            intro = cids[k] if k >= 0 else None
        out.append({'vi': g['vi'], 'i': g['i'], 'c': c, 'txt': txt, 'intro': intro,
                    'itext': ' '.join(ctext.get(intro, [])) if intro else '', 'isubj': ' '.join(csubj.get(intro, [])) if intro else '',
                    'iverb': cverb.get(intro, '') if intro else ''})
    return gs, out, bad
if __name__ == '__main__':
    import collections
    vs, BV, cl = load()
    gs, out, bad = run(vs, BV, cl, ('Josh', 'Judg', '1Sam', '2Sam', '1Kgs', '2Kgs', '1Chr', '2Chr', 'Ruth', 'Dan', 'Ezra', 'Neh', 'Job',
                                   'Isa', 'Jer', 'Ezek', 'Hos', 'Joel', 'Amos', 'Obad', 'Jonah', 'Mic', 'Nah', 'Hab', 'Zeph', 'Hag', 'Zech', 'Mal'))
    print('groups', len(out), 'unaligned', bad)
    print(collections.Counter(o['txt'] for o in out).most_common(40))
    q = [o for o in out if o['intro']]
    print('in quotation', len(q), 'unique intro clauses', len({o['intro'] for o in q}), 'with explicit subject', len({o['intro'] for o in q if o['isubj']}))
    print('no Q, has D or only ?:', sum(1 for o in out if 'Q' not in o['txt'] and o['txt'].strip('?') != 'N'))
    json.dump(out, open(os.path.join(PIPE, 'align.json'), 'w'), ensure_ascii=False)
