#!/usr/bin/env python3
"""Assemble data.json for the explorer.
usage: build.py verses.json HebrewStrong.xml out_data.json
"""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIPE = os.path.join(ROOT, 'pipeline')
import sys, json, gzip, re, collections
import xml.etree.ElementTree as ET
sys.path.insert(0, PIPE)
from groups import find_groups, strip, base
import labels as LB

vs = json.load(open(sys.argv[1]))
BK = {'Gen': 'G', 'Exod': 'E', 'Lev': 'L', 'Num': 'N', 'Deut': 'D', 'Josh': 'Jos', 'Judg': 'Jdg', '1Sam': '1S', '2Sam': '2S', '1Kgs': '1K', '2Kgs': '2K',
      'Isa': 'Is', 'Jer': 'Je', 'Ezek': 'Ezk', 'Hos': 'Ho', 'Joel': 'Jl', 'Amos': 'Am', 'Obad': 'Ob', 'Jonah': 'Jon', 'Mic': 'Mi', 'Nah': 'Na', 'Hab': 'Hab', 'Zeph': 'Zp', 'Hag': 'Hg', 'Zech': 'Zc', 'Mal': 'Ml',
      'Ps': 'Ps', 'Prov': 'Pr', 'Job': 'Job', 'Song': 'So', 'Ruth': 'Ru', 'Lam': 'La', 'Eccl': 'Ec', 'Esth': 'Es', 'Dan': 'Da', 'Ezra': 'Ezr', 'Neh': 'Ne',
      '1Chr': '1C', '2Chr': '2C'}
BIDX = {b: i for i, b in enumerate(BK)}
NEVIIM = ('Josh', 'Judg', '1Sam', '2Sam', '1Kgs', '2Kgs')
POETRY = ('Ps', 'Prov', 'Song', 'Lam', 'Eccl')
KETUVIM = ('Ps', 'Prov', 'Job', 'Song', 'Ruth', 'Lam', 'Eccl', 'Esth', 'Dan', 'Ezra', 'Neh', '1Chr', '2Chr')
LATTER = ('Isa', 'Jer', 'Ezek', 'Hos', 'Joel', 'Amos', 'Obad', 'Jonah', 'Mic', 'Nah', 'Hab', 'Zeph', 'Hag', 'Zech', 'Mal')
LATER = NEVIIM + LATTER + KETUVIM
NT = sum(1 for v in vs if v['b'] not in LATER)   # Torah verses come first
NL = sum(1 for v in vs if v['b'] not in LATTER + KETUVIM)   # then the Former Prophets
NK = sum(1 for v in vs if v['b'] not in KETUVIM)            # then the Latter Prophets; כתובים last

def key(v):
    return f"{BK[v['b']]}{v['c']}:{v['v']}"

vidx = {key(v): i for i, v in enumerate(vs)}

# ---------- lexicon headwords
heads = {}
root = ET.parse(sys.argv[2]).getroot()
for e in root.iter('{http://openscriptures.github.com/morphhb/namespace}entry'):
    w = e.find('{http://openscriptures.github.com/morphhb/namespace}w')
    if w is not None and w.text:
        heads[e.get('id')[1:]] = strip(w.text)
if not heads:
    for e in root.iter():
        if e.tag.endswith('entry'):
            for w in e:
                if w.tag.endswith('}w') or w.tag == 'w':
                    heads[e.get('id')[1:]] = strip(w.text or '')
                    break
print('lexicon entries', len(heads))

PFX = {'b': 'ב', 'l': 'ל', 'k': 'כ', 'm': 'מ', 'c': 'ו', 'd': 'ה', 's': 'ש', 'i': 'ה'}
lem_index = {}
lemmas = []
def lem(l):
    b = base(l)
    if b not in lem_index:
        lem_index[b] = len(lemmas)
        lemmas.append([b, heads.get(b, PFX.get(b, b))])
    return lem_index[b]

for v in vs:
    for w in v['w']:
        w['li'] = lem(w['l'])

# ---------- groups
gs = find_groups(vs)
# manual addition: Gen 18:3 אדני
v183 = vidx['G18:3']
for i, w in enumerate(vs[v183]['w']):
    if strip(w['t']) == 'אדני':
        gs.append({'vi': v183, 'i': i, 'n': 1, 'cat': 'ADONAI'})
        break
else:
    raise SystemExit('Gen 18:3 adonai not found')
v192 = vidx['G19:2']
for i, w in enumerate(vs[v192]['w']):
    if strip(w['t']) == 'אדני':
        gs.append({'vi': v192, 'i': i, 'n': 1, 'cat': 'ADONAI'})
        break
else:
    raise SystemExit('Gen 19:2 adonai not found')
gs.sort(key=lambda g: (g['vi'], g['i']))

byv = collections.defaultdict(list)
for g in gs:
    byv[g['vi']].append(g)

# speakers
for k, lab in LB.SPEAKERS.items():
    assert k in vidx, 'bad verse ' + k
    grp = byv.get(vidx[k])
    assert grp, 'no groups in ' + k
    parts = lab.split(',')
    if len(parts) == 1:
        parts = parts * len(grp)
    assert len(parts) == len(grp), f'{k}: {len(parts)} labels for {len(grp)} groups'
    for g, p in zip(grp, parts):
        if ':' in p:
            g['sc'], g['sw'] = p.split(':', 1)
        else:
            g['sc'], g['sw'] = p, ''
for g in gs:
    g.setdefault('sc', 'N'); g.setdefault('sw', '')
    g['s'] = 'K'; g['k'] = ''; g['nt'] = ''
for (k, gi), (st, kind, note) in LB.STATUS.items():
    assert k in vidx, 'bad status verse ' + k
    grp = byv[vidx[k]]
    assert gi < len(grp), f'status {k} idx {gi}'
    grp[gi]['s'], grp[gi]['k'], grp[gi]['nt'] = st, kind, note

# ---------- the rest of the Torah: speakers by block, then by pasuk
import labels2 as L2
def is_new(v): return v['b'] in ('Lev', 'Num', 'Deut') or (v['b'] == 'Exod' and v['c'] >= 21)
def rng(v):
    lab = 'N'
    for bb, c1, v1, c2, v2, l in L2.RANGES:
        if BK[v['b']] == bb and (c1, v1) <= (v['c'], v['v']) <= (c2, v2): lab = l
    return lab
def intro(g):
    W = vs[g['vi']]['w']
    if g['i'] > 4 or any(x['i'] < g['i'] for x in byv[g['vi']]): return False
    return any(base(W[j]['l']) in ('559', '1696', '7121') and re.match(r'V.w3ms', W[j]['p']) for j in range(0, min(3, g['i'])))
for g in gs:
    v = vs[g['vi']]; g['q'] = 0
    if not is_new(v): continue
    lab = rng(v)
    if lab.startswith('G') and intro(g): lab = 'N'
    g['sc'], g['sw'] = lab.split(':', 1) if ':' in lab else (lab, '')
    g['q'] = 1
for k, lab in L2.VERSES.items():
    assert k in vidx, 'bad verse ' + k
    grp = byv[vidx[k]]; parts = lab.split(',')
    if len(parts) == 1: parts = parts * len(grp)
    assert len(parts) == len(grp), k
    for g, p in zip(grp, parts):
        g['sc'], g['sw'] = p.split(':', 1) if ':' in p else (p, '')
        g['q'] = 0
for g in gs: g['q'] = 0   # every block label has now been read pasuk by pasuk
for k, surf, st_, kind, note in L2.ST:
    hit = [g for g in byv[vidx[k]] if strip(vs[g['vi']]['w'][g['i']]['t']) == surf]
    assert hit, f'status: {surf} not in {k}'
    for g in hit: g['s'], g['k'], g['nt'] = st_, kind, note

# ---------- יהושע – מלכים ב׳: narrator vs speech from ETCBC, speakers by hand (labels3), then קודש / חול
import speak3, labels3 as L3, labels4 as L4, labels5 as L5
_, RES = speak3.resolve()
import speak6, labels6 as L6, slots
R6, WHY6 = speak6.resolve(vs, gs)
for k_, lab in R6.items(): RES[k_] = (tuple(lab.split(':', 1)) if ':' in lab else (lab, '')) + ('rule',)
def _ref6(g): v = vs[g['vi']]; return (BK[v['b']], v['c'], v['v'])
for bk_, c1, v1, c2, v2, lab in L6.RANGES:              # second pass: read by hand
    for g in gs:
        r_ = _ref6(g)
        if r_[0] == bk_ and (c1, v1) <= r_[1:] <= (c2, v2) and not (slots.slot(vs, g) in ('k', 'n', 'a', 'd')): RES[(g['vi'], g['i'])] = (tuple(lab.split(':', 1)) if ':' in lab else (lab, '')) + ('hand',)
PILOT = {'read': 0, 'agree': 0, 'moved': {}, 'by': {}}
_grp = lambda b: b if b in ('Isa', 'Jer', 'Ezek') else 'Twelve'
for g in gs:
    b_ = vs[g['vi']]['b']
    if b_ in L6.READ_BY_HAND and slots.slot(vs, g) not in ('k', 'n', 'a', 'd') and RES[(g['vi'], g['i'])][0] != 'N':
        PILOT['read'] += 1; PILOT['by'].setdefault(_grp(b_), [0, 0])[0] += 1
for k_, prev_, lab in L6.HAND:
    v_ = vs[vidx[k_]]; W_ = v_['w']
    hit = [g for g in byv[vidx[k_]] if (strip(W_[g['i'] - 1]['t']).replace('־', '') if g['i'] else '') == prev_ and slots.slot(vs, g) not in ('k', 'n', 'a', 'd')]
    assert hit, ('hand', k_, prev_)
    who_ = L6.PROPHET[v_['b']]; new = ('P', who_) if lab == 'P' else ('A', who_) if lab == 'a' else ('N', '') if lab == 'N' else tuple(lab.split(':', 1))
    for g in hit:
        old = RES[(g['vi'], g['i'])]
        if old[0] != 'N' and old[:2] != new:
            PILOT['moved'][old[0] + '>' + new[0]] = PILOT['moved'].get(old[0] + '>' + new[0], 0) + 1; PILOT['by'][_grp(v_['b'])][1] += 1
            if os.environ.get('DUMP_PA') and old[0] == 'P' and new[0] == 'A': open('/tmp/pa.tsv', 'a', encoding='utf8').write(f"{g['vi']}\t{g['i']}\t{k_}\t{prev_}\n")
        RES[(g['vi'], g['i'])] = new + ('hand',)
PILOT['agree'] = PILOT['read'] - sum(PILOT['moved'].values())
print('hand reading: read', PILOT['read'], 'agree', PILOT['agree'], PILOT['moved'], {k: (v[0], v[0] - v[1]) for k, v in PILOT['by'].items()})
for k_, lab in L6.VERSES.items():
    hit = sorted(byv[vidx[k_]], key=lambda g: g['i']); parts = lab.split(',')

    if len(parts) == 1: parts = parts * len(hit)
    assert len(parts) == len(hit), k_
    for g, p in zip(hit, parts):
        if p != '=': RES[(g['vi'], g['i'])] = (tuple(p.split(':', 1)) if ':' in p else (p, '')) + ('hand',)
POET = L5.poetry(vs, strip)
for g in gs:                                          # poetry: one voice per unit, by rule
    if vs[g['vi']]['b'] in POETRY:
        lab = POET[g['vi']]; RES[(g['vi'], g['i'])] = (tuple(lab.split(':', 1)) if ':' in lab else (lab, '')) + ('r',)
for k_, lab in L5.VERSES.items():
    if not k_.startswith('Ps'): continue
    hit = sorted(byv[vidx[k_]], key=lambda g: g['i']); parts = lab.split(',')
    if len(parts) == 1: parts = parts * len(hit)
    assert len(parts) == len(hit), k_
    for g, p in zip(hit, parts): RES[(g['vi'], g['i'])] = (tuple(p.split(':', 1)) if ':' in p else (p, '')) + ('v',)
for g in gs:
    v = vs[g['vi']]
    if v['b'] not in LATER: continue
    g['sc'], g['sw'], g['how'] = RES[(g['vi'], g['i'])]
    W = v['w']; j = g['i'] + g['n']
    if g['cat'] == 'ELOHIM' and j < len(W) and base(W[j]['l']) == '312':
        g['s'], g['k'], g['nt'] = 'C', 'gods', 'אלהים אחרים'
for k, surf, st_, kind, note in L3.ST + L4.ST + L5.ST + L6.ST:
    nth = None
    if '#' in surf: surf, nth = surf.split('#'); nth = int(nth)
    hit = [g for g in byv[vidx[k]] if strip(vs[g['vi']]['w'][g['i']]['t']) == surf]
    assert hit, f'status: {surf} not in {k}'
    if nth: hit = [hit[nth - 1]]
    for g in hit: g['s'], g['k'], g['nt'] = st_, kind, note

# ---------- syntax (ETCBC BHSA phrase functions across all 39 books + same-phrase construct heads)
import align
BV = json.load(open(os.path.join(PIPE, 'bhsa.json'), encoding='utf8'))['v']
c_words = collections.defaultdict(list)  # clause_id -> [(ord_k, vi, bi, word_tuple), ...]
valign = {}
ord_k = 0
for vi, v in enumerate(vs):
    bw = BV[align.NEW[v['b']]][f"{v['c']}:{v['v']}"]
    c_map_local = []
    for bi, item in enumerate(bw):
        ord_k += 1
        c_words[item[2]].append((ord_k, vi, bi, item))
        c_map_local.append(ord_k)
    valign[vi] = (bw, c_map_local, None, None)

def get_valign(vi):
    bw, ords, o2b, b2o = valign[vi]
    if o2b is None:
        o2b, b2o = align.align_words(vs[vi]['w'], bw)
        valign[vi] = (bw, ords, o2b, b2o)
    return bw, ords, o2b, b2o

PREPS = {'b', 'l', 'k', 'm'}
group_end = {}  # (vi, end_i) -> (phrase_id, role)
for g in gs:
    vi = g['vi']
    W = vs[vi]['w']
    i, n = g['i'], g['n']
    first = W[i]
    prev = W[i - 1] if i > 0 else None
    prev2 = W[i - 2] if i > 1 else None
    pre = [p for p in first['pre'] if p in PREPS]

    bw, ords, o2b, _ = get_valign(vi)
    bi = align.pick_bhsa_word(bw, o2b[i])
    wb = bw[bi]
    cid, fn, ph = wb[2], wb[4], wb[5]
    my_ord = ords[bi]
    bi_prev = align.pick_bhsa_word(bw, o2b[i - 1]) if i > 0 else -1

    is_prev_c = (
        prev is not None and not prev['suf'] and bw[bi_prev][5] == ph
        and base(prev['l']) not in ('3068', '3069', '430', '410', '136', '426')
        and (((prev['p'].startswith('N') or prev['p'].startswith('A') or re.match(r'^V.[rs]', prev['p'])) and prev['p'].endswith('c'))
             or base(prev['l']) == '639')
    )
    is_aramaic_di_c = (
        prev is not None and base(prev['l']) == '1768'
        and prev2 is not None and prev2['p'].startswith('N')
        and bw[bi_prev][5] == ph
    )
    prev_grp = group_end.get((vi, i))
    appos_to_non_subj = (
        prev_grp is not None and prev_grp[0] == ph and prev_grp[1] in ('g', 'p')
        and 'c' not in first['pre']
    )

    role, vb, hd = 'x', -1, -1
    if is_prev_c:
        role, hd = 'g', prev['li']
    elif is_aramaic_di_c:
        role, hd = 'g', prev2['li']
    elif pre:
        role, hd = 'p', lem(pre[0])
    elif prev is not None and not prev['suf'] and (prev['p'].startswith('R') or base(prev['l']) == '7125'):
        role, hd = 'p', prev['li']
    elif appos_to_non_subj:
        role = 'x'
    elif fn == 'Objc' or (prev is not None and base(prev['l']) == '853' and not prev['suf']):
        role = 'o'
    elif fn in ('Subj', 'ExsS', 'IntS', 'ModS', 'NCoS', 'PrcS'):
        cws = c_words[cid]
        v_cands = [x for x in cws if x[3][3] == 'verb' and x[3][4] in ('Pred', 'PreO', 'PreS', 'PtcO')]
        if not v_cands:
            v_cands = [x for x in cws if x[3][3] == 'verb' and x[3][4] == 'PreC']
        if v_cands:
            best_o, v_vi, v_bi, best_w = min(v_cands, key=lambda x: abs(x[0] - my_ord))
            _, _, _, v_b2o = get_valign(v_vi)
            vw = vs[v_vi]['w'][v_b2o[v_bi]]
            if vw['p'].startswith('V') and not (best_w[4] == 'PreC' and len(vw['p']) >= 3 and vw['p'][2] == 's'):
                role, vb = 's', vw['li']
    g['r'], g['vb'], g['hd'] = role, vb, hd
    group_end[(vi, i + n)] = (ph, role)
    # form of an elohim/el token (last token of the group carries it)
    last = W[i + n - 1]
    f = ''
    if base(last['l']) in ('430', '410'):
        if last['suf']:
            f = 'x'
        elif last['p'].endswith('c'):
            f = 'c'
        elif last['art']:
            f = 'd'
        else:
            f = 'a'
    g['f'] = f

# ---------- brit / oath rows
BRIT_PRIORITY = ['3772', '6965', '6565', '2142', '8104', '5414']
DIVINE_OATHS = {'G22:16', 'G24:7', 'G26:3', 'G50:24', 'E13:5', 'E13:11'}
def episode(k):
    b = k[0]; c = int(k[1:].split(':')[0])
    if k in LB.BRIT_V: return LB.BRIT_V[k]
    if (b, c) in LB.BRIT_C: return LB.BRIT_C[(b, c)], 'divine'
    for eb, c1, c2, label, kind in LB.BRIT_EPISODES:
        if eb == b and c1 <= c <= c2:
            return label, kind
    return '', ''
import labels7 as L7
brit = []
for vi, v in enumerate(vs):
    late_ = v['b'] in KETUVIM + LATTER
    k = key(v); nev = v['b'] in NEVIIM
    for i, w in enumerate(v['w']):
        b = base(w['l'])
        if b == '1285':
            cands = [(j, x) for j, x in enumerate(v['w']) if base(x['l']) in BRIT_PRIORITY and x['p'].startswith('V')]
            near = sorted((abs(j - i), j, x) for j, x in cands if abs(j - i) <= 2)
            before = sorted((i - j, j, x) for j, x in cands if j < i)
            after = sorted((j - i, j, x) for j, x in cands if j > i)
            pick = near or before or after
            best = pick[0][2]['li'] if pick else -1
            if late_:
                label, kind = L3.ARK if (i > 0 and base(v['w'][i - 1]['l']) == '727') else L7.BRIT6V.get(k) or L7.BRIT6C.get((BK[v['b']], v['c']), ('', ''))
                if not label: print('BRIT? no episode for', k); label, kind = 'אחר', 'divine'
            elif nev:
                label, kind = L3.ARK if (i > 0 and base(v['w'][i - 1]['l']) == '727') else L3.BRIT3.get(k, ('', ''))
            else:
                label, kind = episode(k)
            assert label, 'no episode for brit at ' + k
            brit.append({'v': vi, 'i': i, 't': 'b', 'vb': best, 'ep': label, 'kd': kind})
        elif b == '7650' and w['p'].startswith('V'):
            if late_:
                kd = 'divine' if (k in L7.DIVINE_OATHS6 and not (k == 'Is45:23' and strip(w['t']) == 'תשבע')) else 'human'
            elif nev:
                kd = 'divine' if k in L3.DIVINE_OATHS3 else 'human'
            else:
                kd = 'divine' if (k in DIVINE_OATHS or (is_new(v) and k not in LB.HUMAN_OATHS_NEW)) else 'human'
            brit.append({'v': vi, 'i': i, 't': 'o', 'vb': w['li'], 'ep': '', 'kd': kd})

# ---------- parshiyot
par = [[name, vidx[f'{b}{c}:{v}']] for name, b, c, v in LB.PARSHIYOT]
par += [[n, vidx[f'{c}1:1']] for n, c in (('יהושע', 'Jos'), ('שופטים', 'Jdg'), ('שמואל א׳', '1S'), ('שמואל ב׳', '2S'), ('מלכים א׳', '1K'), ('מלכים ב׳', '2K'), ('ישעיהו', 'Is'), ('ירמיהו', 'Je'), ('יחזקאל', 'Ezk'), ('הושע', 'Ho'), ('יואל', 'Jl'), ('עמוס', 'Am'), ('עובדיה', 'Ob'), ('יונה', 'Jon'), ('מיכה', 'Mi'), ('נחום', 'Na'), ('חבקוק', 'Hab'), ('צפניה', 'Zp'), ('חגי', 'Hg'), ('זכריה', 'Zc'), ('מלאכי', 'Ml'),
                                      ('תהלים', 'Ps'), ('משלי', 'Pr'), ('איוב', 'Job'), ('שיר השירים', 'So'), ('רות', 'Ru'), ('איכה', 'La'), ('קהלת', 'Ec'), ('אסתר', 'Es'), ('דניאל', 'Da'), ('עזרא', 'Ezr'), ('נחמיה', 'Ne'),
                                      ('דברי הימים א׳', '1C'), ('דברי הימים ב׳', '2C'))]

# ---------- pairs: resolve to verse indices
def resolve(segs):
    out = []
    for b, c1, v1, c2, v2, part in segs:
        a, z = vidx[f'{b}{c1}:{v1}'], vidx[f'{b}{c2}:{v2}']
        assert a <= z
        out.append([a, z, part])
    return out
pairs = []
for p in LB.PAIRS:
    raw_cols = p['cols'] if 'cols' in p else [p['a'], p['b']]
    cols = [{'label': c['label'], 'segs': resolve(c['segs'])} for c in raw_cols]
    entry = {'id': p['id'], 'title': p['title'], 'src': p['src'], 'a': cols[0], 'b': cols[1]}
    if len(cols) > 2:
        entry['cols'] = cols
    pairs.append(entry)

# ---------- revelations and knowledge
def phrase(spec):
    if not spec:
        return None
    k, w1, w2 = spec
    vi = vidx[k]; W = [strip(w['t']) for w in vs[vi]['w']]
    assert w1 in W, f'{k}: {w1} not in {W}'
    a = W.index(w1)
    rest = [j for j in range(a, len(W)) if W[j] == w2]
    assert rest, f'{k}: {w2} not after {w1} in {W}'
    return [vi, a, rest[0] + 1]
rev = []
ALL_LANES = LB.LANES + L3.LANES3 + L7.LANES6
def phrase_soft(spec, rid):
    try: return phrase(spec)
    except AssertionError as ex:
        print('PHRASE?', rid, ex); return None
for rid, lane, to, s, e, mode, trig, resp, note in LB.REVELATIONS:
    assert s in vidx and e in vidx and vidx[s] <= vidx[e], rid
    rev.append([rid, LB.LANES.index(lane), to, vidx[s], vidx[e], mode, phrase(trig), phrase(resp), note])
for rid, lane, to, s, e, mode, trig, resp, note in L3.REVELATIONS3:
    assert s in vidx and e in vidx and vidx[s] <= vidx[e], rid
    rev.append([rid, ALL_LANES.index(lane), to, vidx[s], vidx[e], mode, phrase_soft(trig, rid), phrase_soft(resp, rid), note])
for rid, lane, to, s, e, mode, trig, resp, note in L7.REVELATIONS6:
    assert s in vidx and e in vidx and vidx[s] <= vidx[e], rid
    rev.append([rid, ALL_LANES.index(lane), to, vidx[s], vidx[e], mode, phrase_soft(trig, rid) if trig else None, phrase_soft(resp, rid) if resp else None, note])
know = [[vidx[k], who, grp, neg] for k, who, grp, neg in LB.KNOW + L3.KNOW3]
for k, *_ in LB.KNOW + L3.KNOW3:
    assert any(base(w['l']) == '3045' for w in vs[vidx[k]]['w']), 'no yada in ' + k
gknow = [vidx[k] for k in LB.GOD_KNOWS + L3.GOD_KNOWS3]

# ---------- formula slots (all books), audience (נביאים אחרונים), and the voice 'P': a prophet speaking in God's name
for g in gs:
    g.setdefault('s', 'K')
    g['sl'] = slots.slot(vs, g); g['au'] = ''
    b_ = vs[g['vi']]['b']
    if b_ in LATTER:
        r_ = _ref6(g); g['au'] = next((a for bk_, c1, v1, c2, v2, a in L6.AUD if bk_ == r_[0] and (c1, v1) <= r_[1:] <= (c2, v2)), 'I')
    if g.get('how') == 'b': g['sc'] = 'P'; g['sw'] = g['sw'].replace(' בשם ה׳', '')
# ---------- the education ledger: every וידעו כי אני ה׳, read by hand (know_ledger.py)
import know_ledger
_led = know_ledger.ledger(); KY = []
for gi_, g in enumerate(gs):
    if g['sl'] == 'y':
        v_ = vs[g['vi']]; k_ = f"{v_['b']}{v_['c']}:{v_['v']}"
        assert k_ in _led, ('ledger', k_)
        KY.append([gi_, _led[k_][0], _led[k_][1]])
assert len(KY) == len(_led), (len(KY), len(_led))
# ---------- claims tested (13 consolidated claims: 9 on divine names, 4 language & method controls)
import build_tests
tests = build_tests.make_all_tests(vs, gs, vidx, NT, NL, NK, rev, L6.PROPHET)
# ---------- every word-event heading (ויהי דבר ה׳ אל…) past מלכים ב׳ that is not already inside a curated scene, added by rule
_LANE6 = {'Isa': 'ישעיהו', 'Jer': 'ירמיהו', 'Ezek': 'יחזקאל', '1Chr': 'דברי הימים', '2Chr': 'דברי הימים'}
_cov = [(r_[3], r_[4]) for r_ in rev]; _nw = 0
for g in gs:
    v_ = vs[g['vi']]
    if g['vi'] < NL or g['sl'] != 'd' or not any(base(w['l']) == '1961' for w in v_['w']): continue
    if any(a_ <= g['vi'] <= z_ for a_, z_ in _cov): continue
    lane_ = _LANE6.get(v_['b'], 'תרי עשר' if v_['b'] in LATTER else None)
    if lane_ is None: continue
    _nw += 1; _cov.append((g['vi'], g['vi']))
    rev.append([f'w{_nw:03d}', ALL_LANES.index(lane_), L6.PROPHET.get(v_['b'], ''), g['vi'], g['vi'], 'ויהי דבר', None, None, 'נוסף לפי כלל: כותרת דבר ה׳'])
print('word-event headings added by rule:', _nw)
# ---------- output + synoptic pairs + split gzipped word shards
full_v = [[BIDX[v['b']], v['c'], v['v'], v['end'],
           [[w['t'], w['li'], w['j']] if w['j'] else [w['t'], w['li']] for w in v['w']]] for v in vs]
out = {
    'v': full_v,
    'L': lemmas,
    'g': [[g['vi'], g['i'], g['n'], g['cat'], g['s'], g['k'], g['nt'], g['sc'], g['sw'], g['r'], g['vb'], g['hd'], g['f'], g.get('q', 0), g['sl'], g['au']] for g in gs],
    'par': par,
    'pairs': pairs,
    'brit': [[b['v'], b['i'], b['t'], b['vb'], b['ep'], b['kd']] for b in brit],
    'rev': rev, 'lanes': ALL_LANES, 'nlt': len(LB.LANES), 'nlt2': len(LB.LANES) + len(L3.LANES3), 'know': know, 'gknow': gknow,
    'ky': KY, 'pilot': PILOT, 'tests': tests, 'nt': NT, 'nl': NL, 'nk': NK, 'bk': list(BK),
}

import synoptic
_pairs, _blocks, _cmp = synoptic.run(out)
out['syn'] = {'pairs': _pairs, 'blocks': _blocks, 'cmp': _cmp}
out['tw'] = synoptic.twins(out)

all_words = [r[4] for r in full_v]
out['v0'] = all_words[:5]  # opening parshia (בראשית א׳, א׳-ה׳) for instant initial Reader paint
out['v'] = [[r[0], r[1], r[2], r[3], len(r[4])] for r in full_v]
out_path = os.path.abspath(sys.argv[3])
out_dir = os.path.dirname(out_path)
with open(out_path, 'w', encoding='utf8') as fh:
    json.dump(out, fh, ensure_ascii=False, separators=(',', ':'))
shard_bounds = ((0, NT), (NT, NL), (NL, NK), (NK, len(all_words)))
shard_sizes = []
for si, (lo, hi) in enumerate(shard_bounds):
    raw_s = json.dumps(all_words[lo:hi], ensure_ascii=False, separators=(',', ':')).encode('utf8')
    gz_s = gzip.compress(raw_s, compresslevel=9, mtime=0)
    sp = os.path.join(out_dir, f'words-{si}.json.gz')
    with open(sp, 'wb') as fh:
        fh.write(gz_s)
    shard_sizes.append(len(gz_s))

# ---------- report
print('groups', len(gs))
print('cats', dict(collections.Counter(g['cat'] for g in gs)))
print('status', dict(collections.Counter(g['s'] for g in gs)))
print('speaker class', dict(collections.Counter(g['sc'] for g in gs)))
print('roles', dict(collections.Counter(g['r'] for g in gs)))
print('forms', dict(collections.Counter(g['f'] for g in gs)))
print('brit rows', len(brit))
print('bytes', os.path.getsize(out_path), 'word shards gz', shard_sizes, 'total', os.path.getsize(out_path) + sum(shard_sizes))
print('synoptic: pesukim', len(_pairs), 'passages', len(_blocks), 'name comparisons', len(_cmp))
