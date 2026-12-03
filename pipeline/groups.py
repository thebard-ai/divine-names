#!/usr/bin/env python3
"""Find divine-name groups. usage: groups.py verses.json groups.json [--list start end]"""
import sys, json, re

def strip(s):
    return re.sub('[֑-ׇ]', '', s)

def base(l):
    return l.split(' ')[0]

LATTER = ('Isa', 'Jer', 'Ezek', 'Hos', 'Joel', 'Amos', 'Obad', 'Jonah', 'Mic', 'Nah', 'Hab', 'Zeph', 'Hag', 'Zech', 'Mal')

def find_groups(vs):
    groups = []
    for vi, v in enumerate(vs):
        W = v['w']
        i = 0
        n = len(W)
        ref = (v['b'], v['c'], v['v'])
        while i < n:
            w = W[i]
            b = base(w['l'])
            nxt = W[i + 1] if i + 1 < n else None
            nb = base(nxt['l']) if nxt else None
            cat = None
            span = 1
            nx2 = W[i + 2] if i + 2 < n else None
            def cstr(x): return x is not None and base(x['l']) == '430' and (x['suf'] or x['p'].endswith('c'))
            if b == '3068' and nb == '430' and nx2 is not None and base(nx2['l']) == '6635':
                cat = 'YHVH_TZEVAOT'; span = 3                           # ה׳ אלהים צבאות (תהלים)
            elif b == '3068' and nb == '6635':
                cat = 'YHVH_TZEVAOT'; span = 3 if cstr(nx2) else 2      # ה׳ צבאות (אלהי ישראל)
            elif b == '3068' and cstr(nxt) and nx2 is not None and base(nx2['l']) == '6635':
                cat = 'YHVH_TZEVAOT'; span = 3                           # ה׳ אלהי צבאות
            elif b == '3068':
                if nb == '430':
                    absolute = nxt['p'].endswith('a') and not nxt['suf']
                    cat = 'YHVH_ELOHIM' if absolute else 'YHVH_ELOHEI'
                    span = 2
                else:
                    cat = 'YHVH'
            elif b == '3069' and nb == '136':
                cat = 'ADONAI_YHVH'; span = 2                            # יֱהוִה אדני (תהלים)
            elif b == '3069':
                cat = 'YHVH'
            elif b == '136':
                if nb == '3069':
                    cat = 'ADONAI_YHVH'; span = 3 if (nx2 is not None and base(nx2['l']) == '6635') else 2   # אדני ה׳ (צבאות)
                else:
                    cat = 'ADONAI'
            elif b == '430':
                cat = 'ELOHIM'
                if nb == '6635': span = 2                                # אלהים צבאות (תהלים פ׳)
            elif b == '426':
                cat = 'ELAH'                                             # Aramaic אלהא
                if nb == '5943': span = 2                                # אלהא עליא
            elif b in ('5943', '5946'):
                cat = 'ELYON'                                            # Aramaic עליא, עליונין
            elif b == '6268' and nb == '3118':
                cat = 'EPITHET'; span = 2                                # עתיק יומין
            elif b == '410' and ref == ('2Sam', 2, 30):
                pass                      # עשה־אל: the name Asahel written as two words
            elif b == '410':
                if nb == '7706' and not nxt['pre']:
                    cat = 'EL_SHADDAI'; span = 2
                elif nb == '5945':
                    cat = 'EL_ELYON'; span = 2
                elif nxt and strip(nxt['t']) == 'עולם':
                    cat = 'EL_OLAM'; span = 2
                elif nxt and strip(nxt['t']) == 'ראי':
                    cat = 'EL_ROI'; span = 2
                elif nb == '430' and (nxt['suf'] or nxt['p'].endswith('c')):
                    cat = 'EL'; span = 2   # אל אלהי ישראל, האל אלהי אביך: one name
                else:
                    cat = 'EL'
            elif b == '7706':
                cat = 'SHADDAI'
            elif w['l'] == '5945 b':
                cat = 'ELYON'
            elif b == '433':
                cat = 'ELOAH'
            elif b == '6697' and v['b'] == 'Deut' and v['c'] == 32:
                cat = 'EPITHET'
            elif b == '6697' and ref in (('1Sam', 2, 2), ('2Sam', 22, 32), ('2Sam', 22, 47), ('2Sam', 23, 3)) \
                    and not (i > 0 and base(W[i - 1]['l']) == '430'):
                cat = 'EPITHET'; span = 2 if ref == ('2Sam', 23, 3) else 1   # צור, צור ישראל
            elif b == '5331' and ref == ('1Sam', 15, 29):
                cat = 'EPITHET'; span = 2                                    # נצח ישראל
            elif b == '6697' and ref in (('Ps', 18, 32), ('Ps', 18, 47)):
                cat = 'EPITHET'                                          # צור, as counted in the parallel שמואל ב׳ כ״ב
            elif b == '6918' and nb == '3478' and ref in (('Ps', 71, 22), ('Ps', 78, 41), ('Ps', 89, 19)):
                cat = 'EPITHET'; span = 2                                # קדוש ישראל
            elif b == '46' and ref in (('Ps', 132, 2), ('Ps', 132, 5)):
                cat = 'EPITHET'; span = 2                                # אביר יעקב
            elif b == '6918' and nb == '3478' and v['b'] in LATTER:
                cat = 'EPITHET'; span = 2                                # קדוש ישראל
            elif b == '46' and nb in ('3290', '3478') and v['b'] in LATTER:
                cat = 'EPITHET'; span = 2                                # אביר יעקב, אביר ישראל
            elif b == '6918' and ref == ('2Kgs', 19, 22):
                cat = 'EPITHET'; span = 2                                    # קדוש ישראל
            elif b == '3071' and strip(w['t']).endswith('יהוה'):
                cat = 'YHVH'
            elif b == '3050':
                cat = 'YAH'
            elif ref == ('Exod', 3, 14) and b == '1961':
                if i == 4:
                    cat = 'EHYEH'; span = 3
                elif i == 12:
                    cat = 'EHYEH'
            elif b == '6343' and ref in (('Gen', 31, 42), ('Gen', 31, 53)):
                cat = 'EPITHET'
                # פחד יצחק / פחד אביו יצחק
                span = 2 if ref[2] == 42 else 3
            elif b == '46' and ref == ('Gen', 49, 24):
                cat = 'EPITHET'; span = 2
            if cat:
                groups.append({'vi': vi, 'i': i, 'n': span, 'cat': cat})
                i += span
            else:
                i += 1
    return groups

if __name__ == '__main__':
    vs = json.load(open(sys.argv[1]))
    gs = find_groups(vs)
    json.dump(gs, open(sys.argv[2], 'w'), ensure_ascii=False)
    if '--list' in sys.argv:
        k = sys.argv.index('--list')
        a, b = int(sys.argv[k + 1]), int(sys.argv[k + 2])
        byv = {}
        for gi, g in enumerate(gs):
            byv.setdefault(g['vi'], []).append((gi, g))
        vis = sorted(byv)[a:b]
        for vi in vis:
            v = vs[vi]
            marks = {}
            for gi, g in byv[vi]:
                marks[g['i']] = '['
                marks[g['i'] + g['n'] - 1] = marks.get(g['i'] + g['n'] - 1, '') + ']'
            out = []
            for i, w in enumerate(v['w']):
                t = strip(w['t'])
                m = marks.get(i, '')
                if m == '[': t = '[' + t
                elif m == ']': t = t + ']'
                elif m == '[]': t = '[' + t + ']'
                out.append(t)
            print(f"{v['b']} {v['c']}:{v['v']} {' '.join(out)}")
    else:
        import collections
        c = collections.Counter(g['cat'] for g in gs)
        print(len(gs), dict(c))
        print('verses with names', len({g['vi'] for g in gs}))
