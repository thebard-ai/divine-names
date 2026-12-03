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
def make(vs, gs, NT, NL, NK, prophet):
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
    return [t22, t23]
