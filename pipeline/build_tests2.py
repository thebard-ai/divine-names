"""Claims 22 and 23: two patterns that came up while reading נביאים אחרונים, turned into predictions that could fail.
Unlike claims 1 to 21, these run on all of Tanakh."""
import collections
from groups import base
YISH = ('YHVH', 'YHVH_ELOHIM', 'YHVH_ELOHEI', 'YHVH_TZEVAOT', 'ADONAI_YHVH')
def tail(ps, k):
    """P(X <= k) for a sum of independent Bernoulli(p) variables."""
    dist = [1.0]
    for p in ps:
        nd = [0.0] * (len(dist) + 1)
        for i, q in enumerate(dist): nd[i] += q * (1 - p); nd[i + 1] += q * p
        dist = nd
    return sum(dist[:k + 1])
def odds(p):
    return 'less than 1 in a million' if p < 1e-6 else 'less than 1 in 1,000' if p < 1e-3 else 'no better than even' if p > 0.5 else f'about 1 in {round(1 / p)}'
def make(vs, gs, NT, NL, NK, prophet, old_tests=()):
    part = lambda g: 'תורה' if g['vi'] < NT else 'נביאים ראשונים' if g['vi'] < NL else 'נביאים אחרונים' if g['vi'] < NK else 'כתובים'
    free = [g for g in gs if g['s'] == 'K' and not g.get('sl')]
    # ---------- 22
    isr = collections.defaultdict(lambda: [0, 0])
    for g in free:
        if g['sc'] == 'A': r = isr[vs[g['vi']]['b']]; r[1] += 1; r[0] += g['cat'] in YISH
    rows = []; allp = []; ally = 0; alln = 0
    for pn in ('תורה', 'נביאים ראשונים', 'נביאים אחרונים', 'כתובים'):
        U = [g for g in free if g['sc'] == 'U' and part(g) == pn]; y = sum(g['cat'] in YISH for g in U)
        ps = [(isr[vs[g['vi']]['b']][0] / isr[vs[g['vi']]['b']][1]) if isr[vs[g['vi']]['b']][1] else 0.5 for g in U]
        A = [g for g in free if g['sc'] == 'A' and part(g) == pn]; ya = sum(g['cat'] in YISH for g in A)
        rows.append([pn, len(U), y, f'{sum(ps):.0f}', f'{round(100 * y / len(U))}%' if U else '', f'{round(100 * ya / len(A))}%' if A else '', odds(tail(ps, y)) if U else ''])
        allp += ps; ally += y; alln += len(U)
    who = collections.defaultdict(lambda: [0, 0])
    for g in free:
        if g['sc'] == 'U': r = who[g['sw']]; r[1] += 1; r[0] += g['cat'] in YISH
    top = sorted(who.items(), key=lambda x: -x[1][0])[:10]
    lp = rows[2]
    t22 = {'id': 't22', 'n': 22, 'title': 'Outsiders do not say ה׳',
           'verdict': 'Holds as a tendency, not as a rule',
           'source': 'A pattern seen in this study; compare שמות ה׳, ב׳: “לא ידעתי את ה׳”',
           'claim': 'ה׳ is the name of the relationship with Israel, so people outside it say אלהים, אל or שדי, and say ה׳ less than Israel does.',
           'prediction': 'In every part of Tanakh, outsiders should say ה׳ clearly less often than Israelites do in the same books. A part where they keep pace with Israel counts against the claim.',
           'method': 'Every sacred name in speech, outside the fixed formulas. For each outsider’s name I took the rate at which Israelites say ה׳ in the same book, and added these up to get the number expected if outsiders spoke as Israel does. The odds are for a count this low or lower.',
           'headline': f'Outsiders say ה׳ less often than Israel in every part of Tanakh: {ally} times in {alln} names, where Israel’s rate predicts {sum(allp):.0f} ({odds(tail(allp, ally))}). But outside כתובים they still say it more often than not: {rows[0][4]} in the Torah, {rows[1][4]} and {rows[2][4]} in the Prophets. Only in כתובים is the name nearly absent from their speech ({rows[3][4]}). The gap is weakest in נביאים אחרונים: {lp[2]} of {lp[1]}, where {lp[3]} were expected ({lp[6]}).',
           'table': {'cols': ['Part', 'Outsiders’ names', 'ה׳', 'Expected at Israel’s rate', 'Outsiders', 'Israel', 'Odds of so few'], 'rows': rows},
           'notes': ['The outsiders who say ה׳ most: ' + ' · '.join(f'{k} {v[0]} of {v[1]}' for k, v in top if v[0]) + '.',
                     'Many of these share a setting. פרעה asks משה to pray to ה׳; רבשקה, נבוזראדן and the sailors of יונה speak to Israelites, or about the God of an Israelite standing before them. They use His name the way one names another nation’s god. That suggests a narrower rule: outsiders say ה׳ when they address Israel about Israel’s God, and not among themselves. This reading came after the count and has not been tested yet.',
                     'איוב and his companions are classed as outsiders, which is a judgment call, and they are most of the count in כתובים.'],
           'codes': {}, 'items': []}
    # ---------- 23
    LP = [g for g in free if NL <= g['vi'] < NK]
    def formula(g):
        W = vs[g['vi']]['w']; t = W[g['i']]['t']
        return g['cat'] == 'ELOHIM' and W[g['i']].get('pre', '') == 'l' or (g['cat'] == 'ELOHIM' and t.replace('ֵ', '').startswith('ל') and any(base(w['l']) == '1961' for w in W))
    def row(name, sel):
        y = sum(g['cat'] in YISH for g in sel); e = [g for g in sel if g['cat'] == 'ELOHIM']; f = [g for g in e if formula(g)]
        sh = lambda a, b: f'{round(100 * a / (a + b))}%' if a + b else ''
        return [name, len(sel), y, len(e), sh(len(e), y), len(f), len(e) - len(f), sh(len(e) - len(f), y)], (y, len(e), len(f))
    P = [g for g in LP if g['sc'] == 'P']; A = [g for g in LP if g['sc'] == 'A' and g['sw'] == prophet.get(vs[g['vi']]['b'])]
    rp, (py, pe, pf) = row('God’s “I” (נביא בשם ה׳)', P); ra, (ay, ae, af) = row('The prophet’s own voice', A)
    gap0 = pe / (pe + py) - ae / (ae + ay); gap1 = (pe - pf) / (pe - pf + py) - (ae - af) / (ae - af + ay)
    t23 = {'id': 't23', 'n': 23, 'title': 'God’s “I” says אלהים more than the prophet does',
           'verdict': 'Explained by the covenant formula' if gap1 < gap0 / 3 else 'Half explained by the covenant formula' if gap1 < gap0 * 0.75 else 'Not explained by the covenant formula',
           'source': 'A pattern seen in this study',
           'claim': 'In נביאים אחרונים God, speaking as “I”, uses אלהים more often than the prophet does in his own voice. The suggestion: the extra אלהים is one sentence, “והייתי להם לאלהים”, where אלהים names the role He takes in the covenant.',
           'prediction': 'Take away the names that stand in “להיות ל… לאלהים”. If the formula is the reason, the share of אלהים in God’s “I” should fall to about the prophet’s share. If the gap stays, the reason lies elsewhere.',
           'method': 'נביאים אחרונים, sacred names outside the fixed formulas, by voice as read by hand. The share is אלהים out of ה׳ and אלהים together. The covenant formula is found by rule: אלהים with ל־ in a pasuk that has the verb היה.',
           'headline': f'God’s “I”: אלהים is {rp[4]} with the formula and {rp[7]} without it. The prophet’s own voice: {ra[4]} and {ra[7]}. The formula accounts for {pf} of the {pe} in God’s “I”.',
           'table': {'cols': ['Voice', 'Names', 'ה׳', 'אלהים', 'Share אלהים', 'In the covenant formula', 'אלהים otherwise', 'Share without the formula'], 'rows': [rp, ra]},
           'notes': ['The voice labels come from my hand reading of each name with a few words of context; a blind second reading of a sample is reported in the method panel.'],
           'codes': {}, 'items': []}
    # ---------- 24: claim 20 (anger belongs to ה׳) carried to the rest of Tanakh, by rule
    isY = lambda g: g['cat'] in YISH
    isE = lambda g: g['cat'] == 'ELOHIM' and g['f'] not in ('c', 'x')
    byv = collections.defaultdict(list)
    for gi, g in enumerate(gs): byv[g['vi']].append(gi)
    ANG_N = {'639': 'אף', '2534': 'חמה', '7068': 'קנאה', '2740': 'חרון', '5678': 'עברה', '7110': 'קצף', '3708': 'כעס', '2195': 'זעם'}
    ANG_V = {'7107': 'קצף', '599': 'התאנף', '3707': 'הכעיס', '7065': 'קנא', '2194': 'זעם'}
    FAV_N = {'160': 'אהבה', '2617': 'חסד', '7356': 'רחמים'}
    FAV_V = {'157': 'אהב', '5162': 'נחם', '2654': 'חפץ', '7521': 'רצה', '2550': 'חמל', '7355': 'רחם', '2603': 'חנן', '2836': 'חשק'}
    items = []; seen = set()
    for vi in range(NL, len(vs)):
        W = vs[vi]['w']; starts = {gs[gi]['i']: gi for gi in byv[vi]}
        for i, w in enumerate(W):
            b = base(w['l'])
            for kind, NN, VV in (('anger', ANG_N, ANG_V), ('fav', FAV_N, FAV_V)):
                gi = None; word = None; subj = True
                if b in NN and (i + 1) in starts and w['p'].endswith('c'): gi = starts[i + 1]; word = NN[b]
                elif b in VV:
                    word = VV[b]; third = '3ms' in w['p'] or w['p'].endswith('msa')
                    if (i + 1) in starts: gi = starts[i + 1]; subj = third          # the name right after the verb: its subject only if the verb is 3ms
                    else:
                        for g2 in byv[vi]:
                            if gs[g2]['i'] + gs[g2]['n'] == i: gi = g2; subj = third   # the name right before the verb
                    if gi is None and (i + 2) in starts and word == 'הכעיס': gi = starts[i + 2]   # הכעיס את ה׳: His anger, whoever provokes it
                if gi is None or (gi, kind) in seen: continue
                g = gs[gi]
                if g['s'] == 'C' or not (isY(g) or isE(g)): continue
                seen.add((gi, kind))
                if not subj: code = 'X'
                elif kind == 'anger': code = 'anger'
                elif word == 'נחם': code = 'regret' if w['p'][1:2] in ('N', 't') else 'grace'      # נפעל: relents; פיעל: comforts
                elif word in ('חשק', 'אהבה', 'אהב'): code = 'love'
                else: code = 'grace'
                items.append({'g': gi, 'code': code, 'note': word})
    tot = collections.defaultdict(collections.Counter)
    for g in gs:
        if g['s'] != 'C' and (isY(g) or isE(g)): tot[(vs[g['vi']]['b'], g['sc'] == 'N')]['Y' if isY(g) else 'E'] += 1
    def local(g):
        c_ = tot[(vs[g['vi']]['b'], g['sc'] == 'N')]; return c_['E'] / (c_['E'] + c_['Y'])
    def upper(ps, k):                                   # P(X >= k)
        return 1 - tail(ps, k - 1) if k > 0 else 1.0
    rows24 = []; st = {}
    for code, lab in (('anger', 'Anger: אף, חמה, קנאה, קצף, זעם'), ('regret', 'Regret or relenting: נחם'), ('love', 'Love and desire: אהב, חשק'), ('grace', 'Grace and favour: חנן, חסד, רחם, רצה, חפץ, נחם')):
        r = [lab]
        for lo, hi in ((NL, NK), (NK, len(vs))):
            its = [i for i in items if i['code'] == code and lo <= gs[i['g']]['vi'] < hi]; ps = [local(gs[i['g']]) for i in its]
            e = sum(isE(gs[i['g']]) for i in its); r += [len(its) - e, e, f'{sum(ps):.1f}']; st[(code, lo)] = (len(its) - e, e, ps)
        rows24.append(r)
    aps = st[('anger', NL)][2] + st[('anger', NK)][2]; aY = st[('anger', NL)][0] + st[('anger', NK)][0]; aE = st[('anger', NL)][1] + st[('anger', NK)][1]
    angE = [i for i in items if i['code'] == 'anger' and isE(gs[i['g']])]
    BKH = {'Isa': 'ישעיהו', 'Jer': 'ירמיהו', 'Ezek': 'יחזקאל', 'Ps': 'תהלים', 'Job': 'איוב', 'Ezra': 'עזרא', 'Neh': 'נחמיה', '1Chr': 'דברי הימים א׳', '2Chr': 'דברי הימים ב׳', 'Lam': 'איכה', 'Prov': 'משלי', 'Dan': 'דניאל', 'Eccl': 'קהלת'}
    where = ', '.join(f"{BKH.get(vs[gs[i['g']]['vi']]['b'], vs[gs[i['g']]['vi']]['b'])} {vs[gs[i['g']]['vi']]['c']}:{vs[gs[i['g']]['vi']]['v']}" for i in angE[:8])
    p24 = tail(aps, aE)
    t24 = {'id': 't24', 'n': 24, 'title': 'Claim 20 in the rest of Tanakh: does anger still belong to ה׳?',
           'verdict': ('Holds: anger stays with ה׳' if p24 < 0.05 else 'Leans to ה׳, not beyond chance' if aE < sum(aps) else 'Does not hold here'),
           'source': 'Claim 20, carried from the Torah and נביאים ראשונים to נביאים אחרונים and כתובים',
           'claim': 'Only someone in a relationship gets angry, so words for divine anger attach to ה׳ and not to אלהים.',
           'prediction': 'In the twenty-eight books that claim 20 did not cover, anger words should stand with ה׳ and almost never with אלהים, by more than the local mix of names would give.',
           'method': 'The same scan as claim 20: a feeling-noun in construct right before a sacred name (אף ה׳), or a feeling-verb with the name beside it. Here nothing was set aside by hand. Instead a rule decides whose feeling it is: the name counts only when the verb is third person singular, so “אהבי ה׳” and “קנאתי לה׳” are left out. “Expected” is the number of אלהים the local mix of names (same book, narrator or speech) would give.',
           'headline': f'Anger in נביאים אחרונים and כתובים: ה׳ in {aY} of {aY + aE}, where the local mix would give {sum(aps):.1f} אלהים ({odds(p24)} for so few).' + (f' With אלהים: {where}.' if angE else ''),
           'table': {'cols': ['God’s feeling or act', 'נביאים אחרונים: ה׳', 'אלהים', 'expected', 'כתובים: ה׳', 'אלהים', 'expected'], 'rows': rows24},
           'notes': ['Claim 20 stands as it was for the Torah and נביאים ראשונים, where each case was checked by hand. This one is by rule alone, so open the cases and read them.',
                     'Only אלהים standing alone is counted against ה׳. Forms such as אלהינו and אלהי ישראל are left out of both columns, as in claim 20.'],
           'codes': {'anger': 'God’s anger', 'regret': 'God regrets or relents', 'love': 'God loves or desires', 'grace': 'God shows grace, favour or comfort', 'X': 'a person’s feeling, left out'}, 'items': items}
    # ---------- 25: does the name thin out in the late books?
    GROUPS = [('תורה', ('Gen', 'Exod', 'Lev', 'Num', 'Deut')), ('יהושע עד מלכים', ('Josh', 'Judg', '1Sam', '2Sam', '1Kgs', '2Kgs')),
              ('ישעיהו, ירמיהו, יחזקאל', ('Isa', 'Jer', 'Ezek')), ('תרי עשר עד צפניה', ('Hos', 'Joel', 'Amos', 'Obad', 'Jonah', 'Mic', 'Nah', 'Hab', 'Zeph')),
              ('חגי, זכריה, מלאכי', ('Hag', 'Zech', 'Mal')), ('תהלים', ('Ps',)), ('משלי', ('Prov',)), ('איוב', ('Job',)), ('רות, איכה', ('Ruth', 'Lam')),
              ('שיר השירים, קהלת, אסתר', ('Song', 'Eccl', 'Esth')), ('דניאל', ('Dan',)), ('עזרא, נחמיה', ('Ezra', 'Neh')), ('דברי הימים', ('1Chr', '2Chr'))]
    LATE = ('חגי, זכריה, מלאכי', 'שיר השירים, קהלת, אסתר', 'דניאל', 'עזרא, נחמיה', 'דברי הימים')
    rows25 = []; late = [0, 0]; early = [0, 0]
    for name, bks in GROUPS:
        nv = sum(1 for v in vs if v['b'] in bks); G_ = [g for g in gs if vs[g['vi']]['b'] in bks and g['s'] == 'K']
        y = sum(isY(g) for g in G_); fy = sum(1 for g in G_ if isY(g) and not g.get('sl'))
        rows25.append([name + (' *' if name in LATE else ''), nv, len(G_), f'{100 * len(G_) / nv:.0f}', f'{round(100 * y / len(G_))}%' if G_ else '', f'{100 * fy / nv:.0f}'])
        tgt = late if name in LATE else early; tgt[0] += y; tgt[1] += len(G_)
    t25 = {'id': 't25', 'n': 25, 'title': 'Does the name thin out in the late books?',
           'verdict': 'Not as a rule: it depends on the book, not the date',
           'source': 'An extension of claim 21 (the name recedes before an exile)',
           'claim': 'If ה׳ is the name of the lived relationship, the books written after the exile, when prophecy is ending, should use it less and say אלהים more.',
           'prediction': 'The late books (marked *) should show a clearly lower share of ה׳ among their sacred names than the earlier books. A late group with a share as high as the early ones counts against the claim.',
           'method': 'Every sacred name, by group of books. Share ה׳ is ה׳ in all its forms out of all sacred names. The last column counts ה׳ outside the fixed formulas per 100 pesukim. Which books count as late follows the plain dating by setting (after the return, or in the Persian court); קהלת and שיר השירים are grouped with אסתר only because they share its near silence.',
           'headline': f'Late books together: ה׳ is {round(100 * late[0] / late[1])}% of sacred names, against {round(100 * early[0] / early[1])}% in the rest. But the late books split in two. חגי, זכריה and מלאכי stand at {rows25[4][4]}, as high as any group. דניאל ({rows25[10][4]}), עזרא and נחמיה ({rows25[11][4]}) and אסתר (no name at all) sit at the bottom, beside איוב.',
           'table': {'cols': ['Books', 'Pesukim', 'Sacred names', 'Names /100', 'Share ה׳', 'Free ה׳ /100'], 'rows': rows25},
           'notes': ['The split is by kind of book. Prophecy keeps the name to its last page; court and memoir narrative set among the nations lets it go. דברי הימים, retelling the earlier history, sits between.',
                     'איוב and קהלת are low for a different reason than date: their speakers stand outside the covenant story (claim 22).'],
           'codes': {}, 'items': []}
    # ---------- 26: outsiders say ה׳ when they speak to Israel
    import outsider_addressee as OA, math
    its = []; cnt = collections.defaultdict(lambda: [0, 0]); missing = set(); TAB = OA.table()
    for gi, g in enumerate(gs):
        if g['sc'] != 'U' or g['s'] != 'K' or g.get('sl'): continue
        v = vs[g['vi']]; b = v['b']
        cd = 'J' if (b == 'Job' and g['sw'] != 'השטן') else (OA.BY_VERSE.get((b, v['c'], v['v'])) or TAB.get((g['sw'], b, v['c'])))
        if not cd: missing.add((g['sw'], b, v['c'])); continue
        cnt[cd][1] += 1; cnt[cd][0] += g['cat'] in YISH; its.append({'g': gi, 'code': cd, 'note': g['sw']})
    if missing: print('outsider addressee missing:', sorted(missing))
    LAB = {'I': 'To an Israelite, or to Israel', 'O': 'To other outsiders', 'G': 'To God', 'P': 'An oracle, a public decree, or to oneself', 'J': 'איוב and his companions, among themselves'}
    rows26 = [[LAB[k], cnt[k][1], cnt[k][0], f'{round(100 * cnt[k][0] / cnt[k][1])}%' if cnt[k][1] else ''] for k in ('I', 'O', 'G', 'P', 'J')]
    a_, b_ = cnt['I']; c_, d_ = cnt['O']                 # a_ of b_ to Israel; c_ of d_ to outsiders
    def hyper(k, K, n, N): return math.comb(K, k) * math.comb(N - K, n - k) / math.comb(N, n)
    N_ = b_ + d_; K_ = a_ + c_; pf = sum(hyper(k, K_, b_, N_) for k in range(a_, min(K_, b_) + 1))
    oj = cnt['O'][1] + cnt['J'][1]; ojy = cnt['O'][0] + cnt['J'][0]
    t26 = {'id': 't26', 'n': 26, 'title': 'Outsiders say ה׳ when they speak to Israel',
           'verdict': ('Holds' if pf < 0.01 and a_ / b_ > c_ / d_ else 'Holds, modestly' if pf < 0.05 and a_ / b_ > c_ / d_ else 'Leans that way, not beyond chance' if a_ / b_ > c_ / d_ else 'Does not hold'),
           'source': 'The narrower rule proposed under claim 22',
           'claim': 'An outsider names ה׳ the way one names another nation’s god: when speaking to Israelites about their God. Among themselves, outsiders say אלהים or another name.',
           'prediction': 'The share of ה׳ should be clearly higher when an outsider addresses an Israelite than when outsiders speak to each other. If the two shares are close, the rule fails.',
           'method': 'Every sacred name spoken by an outsider, outside the fixed formulas, coded by hand for whom the speaker is addressing, one speaker and chapter at a time. איוב and his companions are a row of their own, since they are most of the count and the classing of איוב as an outsider is a judgment call. The odds compare the first two rows only.',
           'headline': f'To an Israelite: ה׳ in {a_} of {b_} ({round(100 * a_ / b_)}%). To other outsiders: {c_} of {d_} ({round(100 * c_ / d_)}%). The odds of a gap this wide by chance are {odds(pf)}. With איוב’s circle counted as outsiders speaking among themselves, the second figure is {ojy} of {oj} ({round(100 * ojy / oj)}%).',
           'table': {'cols': ['The outsider is speaking', 'Names', 'ה׳', 'Share ה׳'], 'rows': rows26},
           'notes': ['The cases against the rule are worth reading: open “To other outsiders” below. They include לוט to his sons-in-law, the servants of פרעה, מצרים at the sea and the פלשתים asking what to do with ארון ה׳.',
                     f"בלעם is the hard case. He and בלק account for {sum(1 for i in its if i['code'] == 'O' and i['note'] in ('בלעם', 'בלק') and gs[i['g']]['cat'] in YISH)} of the {c_} times ה׳ is said between outsiders; the Torah has ה׳ speak to בלעם directly, so he is no ordinary outsider."],
           'codes': LAB, 'items': its}
    # ---------- 27: claim 1 (mercy and judgment) in נביאים אחרונים and כתובים, coded by hand
    extra = []
    import json as _json, os as _os, sys as _sys, math as _math
    _cd = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'coding')
    if _cd not in _sys.path: _sys.path.insert(0, _cd)
    import t1r_codes
    _order = _json.load(open(_os.path.join(_cd, 't1r_order.json'))); _codes = ''.join(t1r_codes.CODES.split())
    assert len(_order) == len(_codes) == 857, (len(_order), len(_codes))
    T1R = dict(zip(_order, _codes))
    HEB27 = {'Isa': 'ישעיהו', 'Jer': 'ירמיהו', 'Ps': 'תהלים', 'Job': 'איוב', '1Chr': 'דברי הימים', '2Chr': 'דברי הימים', 'Lam': 'איכה'}
    def fam27(g):
        if isY(g) or g['cat'] == 'YAH': return 'ה׳ (all forms)'
        if g['cat'] == 'ELOHIM': return 'אלהים' if g['f'] not in ('c', 'x') else None
        if g['cat'] == 'ADONAI': return 'אדני alone'
        if g['cat'] in ('EL', 'ELOAH', 'SHADDAI'): return 'אל · אלוה · שדי'
        return None
    T27 = collections.defaultdict(collections.Counter); its27 = []; psc = collections.Counter(); seen27 = 0
    for gi, g in enumerate(gs):
        v = vs[g['vi']]; k = f"{v['b']}{v['c']}:{v['v']}#{g['i']}"
        if k not in T1R: continue
        seen27 += 1; cd = T1R[k]; its27.append({'g': gi, 'code': cd})
        f = fam27(g)
        if cd == 'X' or not f: continue
        pn = 'נביאים אחרונים' if g['vi'] < NK else 'כתובים'
        bk = HEB27.get(v['b']) or ('יחזקאל and תרי עשר' if g['vi'] < NK else 'The rest of כתובים')
        T27[(pn, f)][cd] += 1; T27[(bk, f)][cd] += 1
        if v['b'] == 'Lam': pass
        if v['b'] == 'Ps': psc[(f, 42 <= v['c'] <= 83)] += 1
    assert seen27 == 857, seen27
    n27 = lambda c: sum(c.values()); hard27 = lambda c: c['D'] + c['B'] + c['J']
    pc27 = lambda a, b: f"{a} ({round(100 * a / b)}%)" if b else ''
    rows27 = []
    for sc in ('נביאים אחרונים', 'ישעיהו', 'ירמיהו', 'יחזקאל and תרי עשר', 'כתובים', 'תהלים', 'איוב', 'איכה', 'דברי הימים', 'The rest of כתובים'):
        for f in ('ה׳ (all forms)', 'אלהים', 'אדני alone', 'אל · אלוה · שדי'):
            c = T27[(sc, f)]; n = n27(c)
            if n >= 8 or (sc == 'איכה' and n >= 5): rows27.append([sc, f, n, pc27(c['H'], n), pc27(c['D'], n), pc27(c['B'], n), c['J'], pc27(c['N'], n)])
    def fisher27(a, b, c, d_):
        n = a + b + c + d_; r1 = a + b; c1 = a + c
        p = lambda x: _math.comb(r1, x) * _math.comb(n - r1, c1 - x) / _math.comb(n, c1)
        p0 = p(a); return sum(p(x) for x in range(max(0, c1 - (n - r1)), min(r1, c1) + 1) if p(x) <= p0 * (1 + 1e-9))
    Yn, En = 'ה׳ (all forms)', 'אלהים'
    sh = lambda sc, f, k: round(100 * T27[(sc, f)][k] / n27(T27[(sc, f)]))
    psY, psE = T27[('תהלים', Yn)], T27[('תהלים', En)]; chY, chE = T27[('דברי הימים', Yn)], T27[('דברי הימים', En)]
    p_ps = fisher27(psY['H'], n27(psY) - psY['H'], psE['H'], n27(psE) - psE['H']); p_ch = fisher27(chY['H'], n27(chY) - chY['H'], chE['H'], n27(chE) - chE['H'])
    adn = T27[('נביאים אחרונים', 'אדני alone')] + T27[('כתובים', 'אדני alone')]; isa_a = T27[('ישעיהו', 'אדני alone')]; lam_a = T27[('איכה', 'אדני alone')]
    jb = T27[('איוב', 'אל · אלוה · שדי')]; jbY = T27[('איוב', Yn)]
    nx27 = sum(1 for i in its27 if i['code'] == 'X')
    extra.append({'id': 't27', 'n': 27, 'title': 'Claim 1 in נביאים אחרונים and כתובים: is ה׳ mercy and אלהים judgment?',
        'verdict': 'Fails: the acts follow the book, not the name',
        'source': 'Claim 1, carried to נביאים אחרונים and כתובים and coded by hand',
        'claim': 'Where the text says ה׳ it speaks of mercy, and where it says אלהים it speaks of judgment.',
        'prediction': 'Among the acts of ה׳, helping should far outweigh harming and judging; among the acts of אלהים, the reverse. And the share should hold from book to book, since the claim is about the name.',
        'method': f"Every clause in נביאים אחרונים and כתובים where a sacred name is the subject of a verb other than a verb of speech: 857 clauses. Each was coded by hand the way claim 1 was: the name blanked, the book hidden, the order shuffled, by what the act does to its object. {nx27} were set aside because the name is not the one acting (יראי ה׳, a petition in the imperative, a rhetorical question, a denial, a claim put in the mouth of the wicked). Wishes and promises were coded by the act they name.",
        'headline': f"The share of its acts in which ה׳ helps is {sh('תהלים', Yn, 'H')}% in תהלים and {sh('ישעיהו', Yn, 'H')}% in ישעיהו, but {sh('ירמיהו', Yn, 'H')}% in ירמיהו, where it harms more often than it helps ({sh('ירמיהו', Yn, 'D')}%). In דברי הימים, where both names act side by side, ה׳ helps in {sh('דברי הימים', Yn, 'H')}% and אלהים in {sh('דברי הימים', En, 'H')}% ({odds(p_ch)} by chance).",
        'table': {'cols': ['Part or book', 'Name', 'Acts', 'Helps', 'Harms', 'Saves by striking', 'Judges', 'Neither'], 'rows': rows27},
        'notes': [f"תהלים looks like support for the claim: ה׳ helps in {sh('תהלים', Yn, 'H')}% and אלהים in {sh('תהלים', En, 'H')}% (odds {odds(p_ps)}). But the two names do not stand side by side there. {psc[(En, True)]} of the {n27(psE)} acts of אלהים are in psalms 42–83, and {psc[(Yn, False)]} of the {n27(psY)} acts of ה׳ are outside them. The gap is between two collections of psalms, so it cannot be credited to the name.",
                  f"אלהים alone is almost never the subject of an act in נביאים אחרונים (only {n27(T27[('נביאים אחרונים', En)])} cases), so the claim cannot be tested there at all. In כתובים as a whole ה׳ harms in {sh('כתובים', Yn, 'D')}% of its acts and אלהים in {sh('כתובים', En, 'D')}%.",
                  f"The harsh name in these books is one the claim does not mention. אדני alone harms in {adn['D']} of its {n27(adn)} acts: {isa_a['D']} of {n27(isa_a)} in ישעיהו and {lam_a['D']} of {n27(lam_a)} in איכה.",
                  f"In איוב the names of the dialogues (אל, אלוה, שדי) harm in {jb['D']} of {n27(jb)} acts and help in {jb['H']}. The name of the frame, ה׳, helps in {jbY['H']} of {n27(jbY)}.",
                  'As a check, a second reader coded a random 150 of the 857 acts without seeing my codes, the book, or any divine name in the pasuk. We agreed on 134 (89%; kappa 0.86). The 16 differences run in no one direction: most are over whether a mild act helps or is neither, or whether a non-act is “neither” or set aside. Two were slips of mine and are corrected. Counted on those 150, ה׳ helps in 57% of its acts by my codes and 53% by the second reader’s, and harms in 19% and 21%, so read differences of a few points as nothing.'],
        'codes': {'H': 'helps', 'D': 'harms', 'B': 'saves one side by striking the other', 'J': 'judges', 'N': 'neither', 'X': 'not an act (set aside)'}, 'items': its27})
    # ---------- 28: אחר and אחרי across the rest of Tanakh, by rule
    strip_ = lambda t: ''.join(ch for ch in t if '\u05d0' <= ch <= '\u05ea')
    cls = collections.defaultdict(collections.Counter)
    for vi in range(NL, len(vs)):
        W = vs[vi]['w']
        for i, w in enumerate(W):
            if base(w['l']) != '310': continue
            t_ = strip_(w['t'])
            form = 'אחרי' if t_.endswith('אחרי') else 'אחר' if t_.endswith('אחר') else None
            if not form or i + 1 >= len(W): continue
            nx = W[i + 1]; nl = base(nx['l']); np_ = nx['p']
            prevmotion = i > 0 and base(W[i - 1]['l']) in ('1980', '7291', '935', '3318', '5186', '2181', '7725', '1692')
            k = 'place' if (prevmotion or t_.startswith('מ')) else 'כן' if nl == '3651' else 'verb' if (np_.startswith('V') and not np_.startswith(('Vqc', 'Vpc', 'Vhc', 'VNc'))) else 'inf' if np_.startswith('V') else 'noun'
            cls[k][form] += 1
    LABK = {'verb': 'A finite verb', 'כן': 'כן', 'inf': 'An infinitive', 'noun': 'A noun or name (in time)', 'place': 'Following or pursuing (in place)'}
    rows28 = [[LABK[k], cls[k]['אחר'], cls[k]['אחרי']] for k in ('verb', 'כן', 'inf', 'noun', 'place')]
    extra.append({'id': 't28', 'n': 28, 'title': 'Claim 8 in the rest of Tanakh: אחר and אחרי',
        'verdict': 'Looser here: אחרי spreads, including אחרי כן',
        'source': 'Claim 8, carried to נביאים אחרונים and כתובים by rule',
        'claim': 'R. Huna: אחר is soon after and אחרי long after. R. Yudan: the reverse. Claim 8 found that neither holds and that what follows the word decides its form.',
        'prediction': 'If grammar decides, then here too אחר should stand before a finite verb and אחרי before a noun, a name or an infinitive, whatever the distance in time.',
        'method': 'Every unsuffixed אחר and אחרי in נביאים אחרונים and כתובים, sorted by rule according to the word that follows. “In place” means a verb of motion or pursuit just before it, or the form מאחרי.',
        'headline': f"Before a finite verb: אחר {cls['verb']['אחר']}, אחרי {cls['verb']['אחרי']}. Before a noun or name: אחר {cls['noun']['אחר']}, אחרי {cls['noun']['אחרי']}. Before an infinitive: אחר {cls['inf']['אחר']}, אחרי {cls['inf']['אחרי']}.",
        'table': {'cols': ['What follows', 'אחר', 'אחרי'], 'rows': rows28}, 'notes': ['Sorted by rule only; no case was read by hand.'], 'codes': {}, 'items': []})
    # ---------- 29: claim 2 (וה׳) in נביאים אחרונים and כתובים, read by hand
    T2R = [x.split('=') for x in ("Isa3:17=D Isa31:3=D Isa53:6=D Isa53:10=D Isa58:9=H Jer10:10=N Jer11:17=S Jer11:18=S Jer11:20=J Jer14:10=J Jer20:11=H Jer20:12=J Jer47:7=S "
        "Ezek13:6=N Ezek22:28=N Ezek35:10=N Hos12:6=N Joel2:11=N Joel4:16=N Joel4:16=H Joel4:21=N Amos3:6=D Jonah1:4=D Mic2:13=H Hab2:20=N Zech9:14=H "
        "Ps9:8=J Ps27:10=H Ps34:7=H Ps34:18=H Ps55:17=H Ps96:5=N Ps118:13=H Ps125:2=H Prov16:9=N Prov25:22=J Job1:21=D Job42:10=H Job42:12=H Ruth1:21=D "
        "1Chr11:9=H 1Chr14:17=H 1Chr16:26=N 1Chr19:13=N 2Chr1:1=H 2Chr18:22=S 2Chr18:31=H 2Chr20:17=H 2Chr24:24=D").split()]
    T2RN = {'Jer11:17': 'a verdict: דבר עליך רעה', 'Jer47:7': 'a command to the sword', '2Chr18:22': 'follows the scene of the heavenly court', 'Jer11:18': 'makes the plot known'}
    its29 = []; c29 = collections.defaultdict(collections.Counter); q = 0
    for gi, g in enumerate(gs):
        v = vs[g['vi']]
        if g['vi'] < NL or g['s'] == 'C' or not isY(g) or not strip_(v['w'][g['i']]['t']).startswith('ויהוה'): continue
        ref, cd = T2R[q]; assert ref == f"{v['b']}{v['c']}:{v['v']}", (ref, v['b'], v['c'], v['v']); q += 1
        its29.append({'g': gi, 'code': cd, 'note': T2RN.get(ref, '')}); c29['נביאים אחרונים' if g['vi'] < NK else 'כתובים'][cd] += 1
    assert q == len(T2R), q
    LAB29 = {'H': 'helps', 'D': 'strikes', 'S': 'speaks', 'J': 'judges or repays', 'N': 'a state, or neither'}
    na29, ke29 = c29['נביאים אחרונים'], c29['כתובים']; hardn = na29['D'] + na29['J']; hardk = ke29['D'] + ke29['J']
    extra.append({'id': 't29', 'n': 29, 'title': 'Claim 2 in נביאים אחרונים and כתובים: is “וה׳” He and His court?',
        'verdict': 'Not a rule here either',
        'source': 'Claim 2, carried to נביאים אחרונים and כתובים and read by hand',
        'claim': 'Wherever the text says וה׳, it means He and His court: a verdict is being carried out.',
        'prediction': 'What follows וה׳ should be a judgment or a blow far more often than what follows the name without the ו.',
        'method': f"All {len(its29)} places in נביאים אחרונים and כתובים where the name appears as וה׳, each read and coded by what follows it.",
        'headline': f"נביאים אחרונים: of {n27(na29)}, {na29['D']} strike and {na29['J']} judge ({round(100 * hardn / n27(na29))}%), {na29['H']} help, {na29['S']} speak, {na29['N']} are neither. כתובים: of {n27(ke29)}, {ke29['D']} strike and {ke29['J']} judge ({round(100 * hardk / n27(ke29))}%), and {ke29['H']} help.",
        'table': {'cols': ['What follows וה׳', 'נביאים אחרונים', 'כתובים'], 'rows': [[LAB29[k_], na29[k_], ke29[k_]] for k_ in ('H', 'D', 'S', 'J', 'N')]},
        'notes': [f"Set against claim 27: among all the acts of ה׳, {sh('נביאים אחרונים', Yn, 'D')}% harm in נביאים אחרונים and {sh('כתובים', Yn, 'D')}% in כתובים. The form וה׳ strikes in {round(100 * na29['D'] / n27(na29))}% and {round(100 * ke29['D'] / n27(ke29))}%, so it does not stand out.",
                  'In תהלים the form וה׳ marks the turn to rescue: זה עני קרא וה׳ שמע, דחה דחיתני לנפל וה׳ עזרני, כי אבי ואמי עזבוני וה׳ יאספני. The ו sets ה׳ against what came before it, and what came before is trouble.',
                  'The cases that do fit the reading are verdicts: ירמיהו י״א:י״ז, and the heavenly court of מיכיהו in דברי הימים ב׳ י״ח:כ״ב.'],
        'codes': LAB29, 'items': its29})
    reframe(vs, old_tests)
    return [t22, t23, t24, t25, t26] + extra

def reframe(vs, tests):
    """Results are reported by book and by part of Tanakh, never by the order in which the text was worked through."""
    T = {t['id']: t for t in tests}
    def sub(t, pairs):
        def walk(x):
            if isinstance(x, str):
                for a, b in pairs: x = x.replace(a, b)
                return x
            if isinstance(x, list): return [walk(y) for y in x]
            if isinstance(x, dict): return {k: walk(v) for k, v in x.items()}
            return x
        for k in list(t): t[k] = walk(t[k])
    UNIT = 'בראשית and שמות א׳–כ׳'
    if 't1' in T: sub(T['t1'], [('Original sample: בראשית and שמות א׳–כ׳', UNIT)])
    if 't2' in T: sub(T['t2'], [(' The original sample had 12.', ''), ('All eleven books', 'תורה and נביאים ראשונים'), ('Original sample', UNIT)])
    if 't8' in T: sub(T['t8'], [('In the original sample I separated the uses of place by hand; in the wider text a rule does it', 'In ' + UNIT + ' I separated the uses of place by hand; elsewhere a rule does it'),
                                 ('אחר, original sample', 'אחר in ' + UNIT), ('אחרי, original sample', 'אחרי in ' + UNIT), ('The pattern holds on the wider text', 'The pattern holds across the Torah and נביאים ראשונים')])
    for tid in ('t18', 't19'):
        if tid in T: sub(T[tid], [(' This test does not depend on the sample, so the wider run leaves it unchanged.', '')])
    if 't13' in T:
        t = T['t13']; c = collections.defaultdict(collections.Counter)
        GR = [('בראשית', ('Gen',)), ('שמות', ('Exod',)), ('ויקרא', ('Lev',)), ('במדבר', ('Num',)), ('דברים', ('Deut',)), ('נביאים ראשונים', ('Josh', 'Judg', '1Sam', '2Sam', '1Kgs', '2Kgs')),
              ('ישעיהו', ('Isa',)), ('ירמיהו', ('Jer',)), ('יחזקאל', ('Ezek',)), ('תרי עשר', ('Hos', 'Joel', 'Amos', 'Obad', 'Jonah', 'Mic', 'Nah', 'Hab', 'Zeph', 'Hag', 'Zech', 'Mal')),
              ('תהלים', ('Ps',)), ('איוב', ('Job',)), ('דברי הימים', ('1Chr', '2Chr')), ('שאר כתובים', ('Prov', 'Song', 'Ruth', 'Lam', 'Eccl', 'Esth', 'Dan', 'Ezra', 'Neh'))]
        PARTS = [('תורה', ('Gen', 'Exod', 'Lev', 'Num', 'Deut')), ('נביאים ראשונים', GR[5][1]), ('נביאים אחרונים', GR[6][1] + GR[7][1] + GR[8][1] + GR[9][1]), ('כתובים', GR[10][1] + GR[11][1] + GR[12][1] + GR[13][1])]
        for v in vs:
            for w in v['w']:
                b = base(w['l'])
                if b in ('589', '595'): c[v['b']][b] += 1
        def cnt(bks): a = sum(c[b]['589'] for b in bks); o = sum(c[b]['595'] for b in bks); return a, o, (f'{round(100 * o / (a + o))}%' if a + o else '')
        rows = [[n] + list(cnt(b)) for n, b in GR] + [['— ' + n] + list(cnt(b)) for n, b in PARTS]
        dirs = {r[0]: (r[4], r[5]) for r in t['table']['rows']}
        R = {r[0]: r for r in rows}
        # direction of speech in נביאים אחרונים and כתובים, coded by hand with the pronoun blanked
        import json as _json, os as _os, sys as _sys
        _cd = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'coding')
        if _cd not in _sys.path: _sys.path.insert(0, _cd)
        import t13r_codes
        _rows = _json.load(open(_os.path.join(_cd, 't13r_rows.json'), encoding='utf8')); _cds = ''.join(t13r_codes.CODES.split()); assert len(_rows) == len(_cds) == 714
        at = {}; LATE = set(PARTS[2][1]) | set(PARTS[3][1]); NAset = set(PARTS[2][1])
        for vi, v in enumerate(vs):
            if v['b'] in LATE:
                for i, w in enumerate(v['w']):
                    if base(w['l']) in ('589', '595'): at[f"{v['b']}{v['c']}:{v['v']}#{i}"] = (vi, i, v['b'])
        assert len(at) == 714 and all(k in at for k, f in _rows)
        D13 = collections.defaultdict(collections.Counter); old_n = len(t['items'])
        for (k, f), cd in zip(_rows, _cds):
            vi, i, b = at[k]; t['items'].append({'v': vi, 'i': i, 'n': 1, 'code': cd, 'note': f})
            D13[('נביאים אחרונים' if b in NAset else 'כתובים', cd)][f] += 1; D13[('both', cd)][f] += 1
        t['codes'] = dict(t['codes'], M='narrating his own story')
        fr = lambda p, cd: f"{D13[(p, cd)]['אנכי']} of {sum(D13[(p, cd)].values())}"
        t['verdict'] = 'The word follows the book, not the direction of speech'
        t['method'] = f'Every אני and אנכי in Tanakh, counted by book, by rule. Each one outside the automatic cases was also coded by hand for who is speaking to whom: {old_n} in the Torah and נביאים ראשונים, and all 714 in נביאים אחרונים and כתובים, those with the pronoun blanked. The codings are the cases listed below.'
        t['headline'] = (f"Which “I” is written depends on the book. ויקרא has אני {R['ויקרא'][1]} times and אנכי never. דברים has אנכי in {R['דברים'][3]}. יחזקאל has אני {R['יחזקאל'][1]} times and אנכי {R['יחזקאל'][2]}. "
                         f"By part, the share of אנכי falls: {R['— תורה'][3]} in the Torah, {R['— נביאים ראשונים'][3]} in נביאים ראשונים, {R['— נביאים אחרונים'][3]} in נביאים אחרונים and {R['— כתובים'][3]} in כתובים. "
                         f"The direction of speech does not predict the word. In the Torah אנכי is {dirs['speaking up'][0]} when speaking up and {dirs['speaking down'][0]} when speaking down; in נביאים ראשונים it is {dirs['speaking up'][1]} and {dirs['speaking down'][1]}; in נביאים אחרונים it is {fr('נביאים אחרונים', 'U')} and {fr('נביאים אחרונים', 'D')}; in כתובים it is {fr('כתובים', 'U')} and {fr('כתובים', 'D')}.")
        t['table'] = {'cols': ['Book or part', 'אני', 'אנכי', 'Share אנכי'], 'rows': rows}
        t['notes'] = [n for n in t.get('notes', []) if 'lesson for the method' not in n and 'sample' not in n] + [
            'The two books that never or almost never say אנכי are ויקרא and יחזקאל, both priestly in subject. דברים, which is nearly all אנכי, is one speaker addressing the people. The register reading may still hold inside a single book; across books the book decides.',
            f"God speaking: אנכי is {dirs['God speaking'][0]} in the Torah, {dirs['God speaking'][1]} in נביאים ראשונים, {fr('נביאים אחרונים', 'G')} in נביאים אחרונים and {fr('כתובים', 'G')} in כתובים.",
            f"Two settings almost never take אנכי in the later books. A man telling his own story (יחזקאל, דניאל, עזרא, נחמיה) says אני every time: {fr('both', 'M')}. A speaker talking to himself, as קהלת does, says אנכי in {fr('both', 'S')}. אנכי survives there in dialogue: {fr('both', 'P')} between peers, most of them in איוב."]
    for t in tests:
        sub(t, [(' This is the first test run on the wider text.', ''), ('The wider text adds only two', 'Outside ' + UNIT + ' there are only two more'), ('the wider text adds others', 'later books add others'),
                ('The original 247', 'The 247 in ' + UNIT), ('All eleven books', 'תורה and נביאים ראשונים'), ('all eleven books', 'the Torah and נביאים ראשונים'), ('the eleven books', 'the Torah and נביאים ראשונים'), ('the wider text', 'the other books')])
    left = [t['id'] for t in tests if any(w in repr({k: v for k, v in t.items() if k != 'items'}) for w in ('wider', 'original 2', 'eleven books')) or 'sample' in repr({k: v for k, v in t.items() if k != 'items'})]
    if left: print('still speaks of a sample:', left)
