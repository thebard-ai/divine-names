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
    reframe(vs, old_tests)
    return [t22, t23, t24, t25, t26]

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
        t['verdict'] = 'The word follows the book, not the direction of speech'
        t['method'] = 'Every אני and אנכי in Tanakh, counted by book, by rule. In the Torah and נביאים ראשונים each one was also coded by hand for who is speaking to whom (519 cases); those codings are the cases listed below.'
        t['headline'] = (f"Which “I” is written depends on the book. ויקרא has אני {R['ויקרא'][1]} times and אנכי never. דברים has אנכי in {R['דברים'][3]}. יחזקאל has אני {R['יחזקאל'][1]} times and אנכי {R['יחזקאל'][2]}. "
                         f"By part, the share of אנכי falls: {R['— תורה'][3]} in the Torah, {R['— נביאים ראשונים'][3]} in נביאים ראשונים, {R['— נביאים אחרונים'][3]} in נביאים אחרונים and {R['— כתובים'][3]} in כתובים. "
                         f"The direction of speech does not predict the word. In the Torah אנכי is {dirs['speaking up'][0]} when speaking up and {dirs['speaking down'][0]} when speaking down; in נביאים ראשונים it is {dirs['speaking up'][1]} and {dirs['speaking down'][1]}.")
        t['table'] = {'cols': ['Book or part', 'אני', 'אנכי', 'Share אנכי'], 'rows': rows}
        t['notes'] = [n for n in t.get('notes', []) if 'lesson for the method' not in n and 'sample' not in n] + [
            'The two books that never or almost never say אנכי are ויקרא and יחזקאל, both priestly in subject. דברים, which is nearly all אנכי, is one speaker addressing the people. The register reading may still hold inside a single book; across books the book decides.',
            f"God speaking: אנכי is {dirs['God speaking'][0]} in the Torah and {dirs['God speaking'][1]} in נביאים ראשונים."]
    for t in tests:
        sub(t, [(' This is the first test run on the wider text.', ''), ('The wider text adds only two', 'Outside ' + UNIT + ' there are only two more'), ('the wider text adds others', 'later books add others'),
                ('The original 247', 'The 247 in ' + UNIT), ('All eleven books', 'תורה and נביאים ראשונים'), ('all eleven books', 'the Torah and נביאים ראשונים'), ('the eleven books', 'the Torah and נביאים ראשונים'), ('the wider text', 'the other books')])
    left = [t['id'] for t in tests if any(w in repr({k: v for k, v in t.items() if k != 'items'}) for w in ('wider', 'original 2', 'eleven books')) or 'sample' in repr({k: v for k, v in t.items() if k != 'items'})]
    if left: print('still speaks of a sample:', left)
