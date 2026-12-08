"""Claims tested, wider run: the eight tests on all eleven books.
The original-sample codings come from build_tests_v1 (בראשית and שמות א׳–כ׳); the codings added for the wider text are in
t1w_keys.json, t13w_keys.json and the small tables below."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIPE = os.path.join(ROOT, 'pipeline')
import json, re, collections, sys
sys.path.insert(0, PIPE)
import build_tests_v1 as V1
T1W = json.load(open(os.path.join(PIPE, 't1w_keys.json')))
T13W = json.load(open(os.path.join(PIPE, 't13w_keys.json')))
REVS = []   # set by build.py before make_tests: the התגלויות rows
st = V1.st; heb = V1.heb
pct = lambda a, b: f'{round(100 * a / b)}%' if b else '—'
frac = lambda a, b: f'{a} of {b} ({pct(a, b)})' if b else '—'
BKL = {'Gen': 'G', 'Exod': 'E', 'Lev': 'L', 'Num': 'N', 'Deut': 'D', 'Josh': 'Jos', 'Judg': 'Jdg', '1Sam': '1S', '2Sam': '2S', '1Kgs': '1K', '2Kgs': '2K'}
BHE = {'Gen': 'בראשית', 'Exod': 'שמות', 'Lev': 'ויקרא', 'Num': 'במדבר', 'Deut': 'דברים', 'Josh': 'יהושע', 'Judg': 'שופטים', '1Sam': 'שמואל א׳', '2Sam': 'שמואל ב׳', '1Kgs': 'מלכים א׳', '2Kgs': 'מלכים ב׳'}
NEV = ('Josh', 'Judg', '1Sam', '2Sam', '1Kgs', '2Kgs')
YF = ('YHVH', 'YHVH_ELOHIM', 'YHVH_ELOHEI', 'YHVH_TZEVAOT', 'ADONAI_YHVH')
T2W = {'N14:9': 'H', 'N30:6': 'H', 'N30:9': 'H', 'N30:13': 'H', 'D4:21': 'D', 'D17:16': 'S', 'D26:18': 'H', 'D31:2': 'S', 'D31:8': 'H', 'D32:30': 'D',
       'Jos10:11': 'D', 'Jos23:5': 'D', 'Jdg1:22': 'H', '1S1:5': 'D', '1S3:19': 'H', '1S9:15': 'S', '1S9:17': 'S', '1S12:12': 'N', '1S15:35': 'N', '1S16:7': 'N',
       '1S16:18': 'H', '1S17:37': 'H', '1S18:14': 'H', '1S24:20': 'H', '1S26:23': 'J', '1S28:16': 'D', '2S5:10': 'H', '2S7:1': 'H', '2S10:12': 'N', '2S12:24': 'H',
       '2S14:17': 'H', '2S17:14': 'D', '2S22:29': 'H', '1K5:26': 'H', '1K14:5': 'S', '1K22:23': 'S', '2K4:27': 'N', '2K9:25': 'S', '2K10:10': 'D'}
T2N = {'1K22:23': 'follows the scene of the heavenly court', '2S17:14': 'a verdict on אבשלום', 'D31:2': 'a verdict: לא תעבר', '2K9:25': 'a verdict on אחאב'}
C3 = {'בלק': 'heard', 'רחב': 'heard', 'הגבעונים': 'heard', 'אדני בזק': 'none', 'איש מדין': 'none', 'כהני פלשתים וקסמיהם': 'witnessed', 'דואג האדמי': 'heard',
      'אכיש': 'heard', 'נער מצרי': 'none', 'אתי הגתי': 'heard', 'הכושי': 'heard', 'ארונה': 'heard', 'חירם': 'heard', 'מלכת שבא': 'heard', 'עבדי מלך ארם': 'witnessed',
      'איזבל': 'heard', 'עבדי בן הדד': 'heard', 'בן הדד': 'heard', 'אנשי מלך אשור': 'witnessed', 'מלך אשור': 'witnessed', 'רבשקה': 'heard', 'סנחריב': 'heard'}
MOTION = {'1980', '7291', '935', '3318', '5186', '2181', '4390', '7725', '6437', '1692', '5927', '3381', '5674', '7323', '5127', '1814', '5437', '3212'}

def make_tests(vs, gs, vidx):
    NT = sum(1 for v in vs if v['b'] not in NEV)
    OLD = {t['id']: t for t in V1.make_tests(vs[:NT], [g for g in gs if g['vi'] < NT], vidx)}
    K = lambda vi: f"{BKL[vs[vi]['b']]}{vs[vi]['c']}:{vs[vi]['v']}"
    old = lambda vi: vs[vi]['b'] == 'Gen' or (vs[vi]['b'] == 'Exod' and vs[vi]['c'] <= 20)
    isY = lambda g: g['cat'] in YF
    tests = []
    # ------------------------------------------------------------ T1
    o = OLD['t1']; items = [dict(i) for i in o['items']]
    for gi, g in enumerate(gs):
        k = f"{K(g['vi'])}#{g['i']}"
        if k in T1W: items.append({'g': gi, 'code': T1W[k]})
    assert len(items) == 955, len(items)
    def tally(filt):
        t = collections.defaultdict(collections.Counter)
        for it in items:
            g = gs[it['g']]
            f = 'Y' if isY(g) else ('E' if (g['cat'] == 'ELOHIM' and g['f'] not in ('c', 'x')) else 'o')
            if filt(g) and it['code'] != 'X': t[f][it['code']] += 1
        return t
    SC = (('All eleven books', lambda g: True), ('Narrator only', lambda g: g['sc'] == 'N'), ('The Torah', lambda g: g['vi'] < NT),
          ('יהושע to מלכים ב׳', lambda g: g['vi'] >= NT), ('Original sample: בראשית and שמות א׳–כ׳', lambda g: old(g['vi'])))
    rows = []; R = {}
    for label, filt in SC:
        t = tally(filt); R[label] = t
        for f, name in (('Y', 'ה׳ (all forms)'), ('E', 'אלהים')):
            c = t[f]; n = sum(c.values())
            rows.append([label, name, n, f"{c['H']} ({pct(c['H'], n)})", f"{c['D']} ({pct(c['D'], n)})", f"{c['B']} ({pct(c['B'], n)})", c['J'], f"{c['N']} ({pct(c['N'], n)})"])
    A = R['All eleven books']; T = R['The Torah']; P = R['יהושע to מלכים ב׳']
    n_ = lambda c: sum(c.values()); hard = lambda c: c['D'] + c['B'] + c['J']
    nset = sum(1 for i in items if i['code'] == 'X')
    pn = [gs[i['g']] for i in items if gs[i['g']]['vi'] >= NT and i['code'] in ('D', 'B', 'J') and gs[i['g']]['cat'] == 'ELOHIM' and gs[i['g']]['f'] not in ('c', 'x')]
    tests.append({'id': 't1', 'n': 1, 'title': o['title'], 'verdict': 'Fails in the Torah; in the Prophets the two names act alike', 'source': o['source'], 'claim': o['claim'], 'prediction': o['prediction'],
      'method': f"Every clause in the eleven books where a sacred name is the subject of a verb other than a verb of speech: {len(items)} clauses, of which {nset} turned out not to be acts and were set aside. The original 247 were coded with the name blanked and the order shuffled, and the 708 added here were coded the same way, by what the act does to its object. An act that strikes one side in order to save another (ויתן ה׳ את סיחון בידנו) is counted on its own, as “saves by striking”.",
      'headline': f"Across all eleven books אלהים harms in {A['E']['D']} of its {n_(A['E'])} acts ({pct(A['E']['D'], n_(A['E']))}) and ה׳ in {A['Y']['D']} of {n_(A['Y'])} ({pct(A['Y']['D'], n_(A['Y']))}). The Torah carries that gap: {pct(T['E']['D'], n_(T['E']))} against {pct(T['Y']['D'], n_(T['Y']))}. In יהושע through מלכים ב׳ it closes. Counting every act that harms, strikes or judges, אלהים does so in {frac(hard(P['E']), n_(P['E']))} and ה׳ in {frac(hard(P['Y']), n_(P['Y']))}.",
      'table': {'cols': ['Scope', 'Name', 'Acts', 'Helps', 'Harms', 'Saves by striking', 'Judges', 'Neither'], 'rows': rows, 'he': [1]},
      'notes': [o['notes'][0],
                f"Where אלהים strikes or judges in the Prophets ({len(pn)} acts), {sum(1 for g in pn if g['sc'] == 'N')} are the narrator’s own: יבין subdued (שופטים ד׳, כ״ג), the adversary raised against שלמה (מלכים א׳ י״א, כ״ג), and three in the story of אבימלך (שופטים ט׳, כ״ג and נ״ו–נ״ז). That chapter is told with אלהים throughout and is an explicit story of measure for measure. It fits the classical claim better than anything in the Torah.",
                f"The other {sum(1 for g in pn if g['sc'] != 'N')} are people speaking, {sum(1 for g in pn if g['sc'] == 'U')} of them outsiders: אדני בזק (כאשר עשיתי כן שלם לי אלהים), the Midianite soldier, and the Philistines.",
                f"“Saves by striking” is mostly the conquest (הוריש, נתן בידך): {A['Y']['B']} acts of ה׳. Whether those count as help or as harm, the Torah gap stays wide.",
                o['notes'][2]],
      'codes': o['codes'], 'items': items})
    # ------------------------------------------------------------ T2
    o = OLD['t2']; LAB2 = dict(o['codes']); LAB2.update({'J': 'judges or repays', 'N': 'a state, or neither'})
    items = [dict(i) for i in o['items']]
    for gi, g in enumerate(gs):
        if not old(g['vi']) and g['s'] != 'C' and isY(g) and st(vs[g['vi']]['w'][g['i']]['t']).startswith('ויהוה'):
            k = K(g['vi']); assert k in T2W, k
            items.append({'g': gi, 'code': T2W[k], 'note': T2N.get(k, '')})
    assert len(items) == 51, len(items)
    c = collections.Counter(i['code'] for i in items); co = collections.Counter(i['code'] for i in o['items']); n2 = len(items)
    tests.append({'id': 't2', 'n': 2, 'title': o['title'], 'verdict': 'Not a rule', 'source': o['source'], 'claim': o['claim'], 'prediction': o['prediction'],
      'method': f"All {n2} places in the eleven books where the name appears as וה׳, each coded by what follows. The original sample had 12.",
      'headline': f"Of {n2}, {c['H']} help, {c['D']} strike, {c['S']} are speech, {c['J']} repays and {c['N']} are neither. Strikes are {pct(c['D'], n2)}. Among the acts of ה׳ in general {pct(A['Y']['D'], n_(A['Y']))} harm, and {pct(A['Y']['D'] + A['Y']['B'], n_(A['Y']))} strike someone if the conquest is counted, so וה׳ does not stand out. The commonest thing to follow וה׳ in the Prophets is עמו.",
      'table': {'cols': ['What follows וה׳', 'All eleven books', 'Original sample'], 'rows': [[LAB2[k_], c[k_], co[k_]] for k_ in ('H', 'D', 'S', 'J', 'N')], 'he': []},
      'notes': ['Rashi himself invokes the rule only at סדום and at מכת בכורות. Both are strikes, and the wider text adds others that read as verdicts: the stones at בית חורון, the counsel of אחיתפל overturned, the house of אחאב.',
                'The one place where the text itself shows a court is מלכים א׳ כ״ב: מיכיהו sees ה׳ seated with the host of heaven standing by, and ends וה׳ דבר עליך רעה. There the vav does follow a judgment reached in council.',
                o['notes'][1]],
      'codes': LAB2, 'items': items})
    # ------------------------------------------------------------ T3
    o = OLD['t3']; items = [dict(i) for i in o['items']]
    def contact(g, k):
        sw = g['sw']
        if sw == 'בלעם': return 'none' if k == 'N22:8' else 'revelation'
        if sw in ('פלשתים', 'סרני פלשתים'): return 'heard' if k.startswith('1S4:') else 'witnessed'
        if sw == 'האלמנה הצרפית': return 'none' if k == '1K17:12' else 'witnessed'
        if sw == 'נעמן': return 'heard' if k == '2K5:11' else 'witnessed'
        assert sw in C3, (sw, k); return C3[sw]
    for gi, g in enumerate(gs):
        if not old(g['vi']) and g['s'] != 'C' and g['sc'] == 'U':
            items.append({'g': gi, 'code': contact(g, K(g['vi'])), 'note': 'says ה׳' if isY(g) else ''})
    by = collections.OrderedDict()
    for it in items:
        g = gs[it['g']]; key_ = (g['sw'], 'T' if g['vi'] < NT else 'N'); b_ = by.setdefault(key_, collections.Counter())
        b_['y' if it['note'] else 'o'] += 1; b_['e:' + it['code']] += 1
    rows = [[sw, 'Torah' if p_ == 'T' else 'Prophets', c_['y'], c_['o'], ', '.join(k_[2:] for k_ in c_ if k_.startswith('e:'))] for (sw, p_), c_ in by.items()]
    ny = sum(1 for i in items if i['note']); cex = [i for i in items if i['note'] and i['code'] == 'none']; nn = [i for i in items if i['code'] == 'none' and not i['note']]
    pv = [i for i in items if gs[i['g']]['vi'] >= NT]; pvy = sum(1 for i in pv if i['note'])
    tests.append({'id': 't3', 'n': 3, 'title': o['title'], 'verdict': 'Mostly holds: two counterexamples, and the test stays easy to pass', 'source': o['source'], 'claim': o['claim'], 'prediction': o['prediction'],
      'method': f"All {len(items)} places in the eleven books where someone outside Israel says a sacred name. For each I recorded what contact the text shows before that moment.",
      'headline': f"Outsiders say ה׳ {ny} times. {ny - len(cex)} follow hearing the name or seeing His acts. {len(cex)} do not: בלעם’s first words (במדבר כ״ב, ח׳), spoken before any contact is narrated, and the widow of צרפת, who greets אליהו with חי ה׳ אלהיך (מלכים א׳ י״ז, י״ב). The other {len(nn)} names said by people with no contact in the text are all אלהים or אל.",
      'table': {'cols': ['Speaker', 'Where', 'Says ה׳', 'Says another name', 'Contact before speaking'], 'rows': rows, 'he': [0]},
      'notes': [f"In the Prophets outsiders say ה׳ more often than not: {frac(pvy, len(pv))}. That fits the claim only because nearly all of them live beside Israel. רחב and the גבעונים say שמענו; אכיש has had David with him for sixteen months; נעמן has an Israelite girl in his house.",
                'Seeing can still lead to אלהים and not to ה׳, as with the חרטמים: the men settled in שומרון see the lions and speak of משפט אלהי הארץ, and the servants of the king of ארם, after losing a battle, speak of אלהי הרים.',
                'Both counterexamples can be answered (בלעם is a seer; the widow may simply recognise an Israelite prophet), but the answers come from outside the text, which is what the test was meant to avoid.'] + o['notes'][2:],
      'codes': o['codes'], 'items': items})
    # ------------------------------------------------------------ T5
    o = OLD['t5']; items = [dict(i) for i in o['items']]; rows = [list(r) for r in o['table']['rows']]
    for gi, g in enumerate(gs):
        if not old(g['vi']) and g['cat'] in ('EL_SHADDAI', 'SHADDAI'):
            assert vs[g['vi']]['b'] == 'Num' and vs[g['vi']]['c'] == 24, K(g['vi'])
            items.append({'g': gi, 'code': 'no promise', 'note': ''})
            rows.append([f"במדבר {heb(24)}, {heb(vs[g['vi']]['v'])}", 'בלעם, במשלו', 'מחזה שדי יחזה · נפל וגלוי עינים', 'no', 'yes'])
    assert len(items) == 9
    nprom = sum(1 for i in items if i['code'] == 'promise')
    tests.append({'id': 't5', 'n': 5, 'title': o['title'], 'verdict': 'Undecided on nine cases', 'source': o['source'], 'claim': o['claim'], 'prediction': o['prediction'],
      'method': 'All nine uses in the eleven books, with the content words found in each speech and a yes or no for each reading. The wider text adds only two, both in the oracles of בלעם.',
      'headline': f"Rashi’s reading fits {nprom} of 9. Ramban’s fits 9 of 9, but it would be hard for any pasuk to fail it. The bigger result is where the name is absent: after בלעם it does not occur once in יהושע through מלכים ב׳, in 4,318 pesukim.",
      'table': {'cols': o['table']['cols'], 'rows': rows, 'he': o['table']['he']},
      'notes': ['The silence fits שמות ו׳, ג׳ taken plainly: אל שדי is the name of the age of the Avot, and the narrative leaves it behind. ה׳ צבאות, which the Torah never uses, first appears in שמואל א׳ א׳.',
                'בלעם is the only speaker of the name outside the family of the Avot. Every other human use is a father speaking to a son.'] + o['notes'],
      'codes': o['codes'], 'items': items})
    # ------------------------------------------------------------ T8
    o = OLD['t8']; LAB8 = dict(o['codes']); LAB8['alone'] = 'stands alone or before a finite verb'; LAB8['spatial'] = 'place, not time (behind, following)'
    items = [dict(i) for i in o['items']]
    for vi, v in enumerate(vs):
        if old(vi): continue
        W = v['w']
        for i, w in enumerate(W):
            if w['l'].split(' ')[0] == '310' and not w['suf']:
                tx = st(w['t']); form = 'אחרי' if tx.endswith('אחרי') else 'אחר'
                nx = W[i + 1] if i + 1 < len(W) else None; p = nx['p'] if nx is not None else ''
                sp = ('m' in w['pre']) or any(x['l'].split(' ')[0].split('/')[-1] in MOTION and x['p'].startswith('V') for x in W[max(0, i - 3):i])
                if nx is not None and st(nx['t']) == 'כן': cls = 'ken'
                elif re.match(r'V.[ca]', p): cls = 'inf'
                elif nx is None: cls = 'alone'
                elif re.match(r'V.[rs]', p): cls = 'spatial' if sp else 'noun'
                elif p.startswith('V'): cls = 'alone'
                else: cls = 'spatial' if sp else 'noun'
                items.append({'v': vi, 'i': i, 'n': 1, 'code': cls, 'note': form + ('' if cls != 'spatial' else ' · sorted by rule')})
    t = collections.defaultdict(collections.Counter); to = collections.defaultdict(collections.Counter)
    for it in items:
        form = it['note'].split(' ')[0]; t[it['code']][form] += 1
        if old(it['v']): to[it['code']][form] += 1
    ORD = ('alone', 'ken', 'inf', 'noun', 'spatial')
    rows = [[LAB8[c_], t[c_]['אחר'], t[c_]['אחרי'], to[c_]['אחר'], to[c_]['אחרי']] for c_ in ORD]
    tests.append({'id': 't8', 'n': 8, 'title': o['title'], 'verdict': 'Neither; grammar decides the form', 'source': o['source'], 'claim': o['claim'], 'prediction': o['prediction'],
      'method': f"All {len(items)} unsuffixed uses in the eleven books, sorted by what follows the word. In the original sample I separated the uses of place by hand; in the wider text a rule does it (a verb of motion or pursuit just before, or the form מאחרי), so that row is approximate there.",
      'headline': f"The pattern holds on the wider text, as a strong tendency and no longer without exception. Standing alone, or before a finite verb, it is אחר in {frac(t['alone']['אחר'], sum(t['alone'].values()))}. Before כן it is אחרי in {frac(t['ken']['אחרי'], sum(t['ken'].values()))}. Before an infinitive it is אחרי in {frac(t['inf']['אחרי'], sum(t['inf'].values()))}. Before a noun both occur, {t['noun']['אחר']} and {t['noun']['אחרי']}.",
      'table': {'cols': ['What follows', 'אחר', 'אחרי', 'אחר, original sample', 'אחרי, original sample'], 'rows': rows, 'he': []},
      'notes': ['The exceptions before כן are all אחר כן in an instruction about what to do next: ויקרא י״ד, ל״ו; דברים כ״א, י״ג; שמואל א׳ י׳, ה׳. The one before an infinitive is אחר התגלחו (במדבר ו׳, י״ט). The two with אחרי before a finite verb mean “after he was”: אחרי נמכר (ויקרא כ״ה, מ״ח) and אחרי הסבו אתו (שמואל א׳ ה׳, ט׳).',
                f"Following a person or pursuing an enemy is nearly always אחרי ({frac(t['spatial']['אחרי'], sum(t['spatial'].values()))}), and that use dominates the Prophets."] + o['notes'][1:],
      'codes': LAB8, 'items': items})
    # ------------------------------------------------------------ T13
    o = OLD['t13']; LAB13 = o['codes']; items = [dict(i) for i in o['items']]
    for vi, v in enumerate(vs):
        if old(vi): continue
        for i, w in enumerate(v['w']):
            b = w['l'].split(' ')[0].split('/')[-1]
            if b in ('589', '595'):
                who, rel = T13W[f"{K(vi)}#{i}"]
                items.append({'v': vi, 'i': i, 'n': 1, 'code': rel, 'note': ('אנכי' if b == '595' else 'אני') + ' · ' + who})
    assert len(items) == 519, len(items)
    t = collections.defaultdict(collections.Counter)
    for it in items:
        v = vs[it['v']]; form = it['note'].split(' ')[0]; rel = it['code']; part = 'T' if it['v'] < NT else 'N'
        t[(rel, 'all')][form] += 1; t[(rel, part)][form] += 1
        if rel == 'G': t[('era', 'pre' if (v['b'] == 'Gen' or (v['b'] == 'Exod' and v['c'] < 6)) else part)][form] += 1
        else: t[('book', v['b'])][form] += 1
        if rel == 'D' and v['b'] == 'Deut': t[('moshe', 'D')][form] += 1
    sh = lambda c: frac(c['אנכי'], c['אנכי'] + c['אני'])
    rows = [[LAB13[r], t[(r, 'all')]['אנכי'], t[(r, 'all')]['אני'], pct(t[(r, 'all')]['אנכי'], sum(t[(r, 'all')].values())), sh(t[(r, 'T')]), sh(t[(r, 'N')])] for r in ('U', 'P', 'S', 'D', 'G')]
    md = t[('moshe', 'D')]
    BEN = {'Gen': 'Bereshit', 'Exod': 'Shemot', 'Num': 'Bamidbar', 'Deut': 'Devarim', 'Josh': 'Yehoshua', 'Judg': 'Shoftim', '1Sam': '1 Shmuel', '2Sam': '2 Shmuel', '1Kgs': '1 Melachim', '2Kgs': '2 Melachim', 'Lev': 'Vayikra'}
    books = ', '.join(f"{BEN[b]} {pct(t[('book', b)]['אנכי'], sum(t[('book', b)].values()))}" for b in BKL if sum(t[('book', b)].values()) >= 5)
    tests.append({'id': 't13', 'n': 13, 'title': o['title'], 'verdict': 'Held in the sample; does not hold in the wider text', 'source': o['source'], 'claim': o['claim'], 'prediction': o['prediction'],
      'method': 'All 519 uses in the eleven books. For each I recorded the speaker and whether they speak up (to God, a father, a ruler, a master), down, or to a peer. The direction is my judgment in each case. The last two columns give the share of אנכי in the Torah and in the Prophets.',
      'headline': f"In the original sample people speaking up or to a peer said אנכי 74% of the time, and אני when speaking down. On the eleven books the direction no longer predicts the word. Moshe, speaking down to Israel in דברים, says אנכי in {md['אנכי']} of {md['אנכי'] + md['אני']}. In the Prophets the share of אנכי is about the same in every direction: up {pct(t[('U', 'N')]['אנכי'], sum(t[('U', 'N')].values()))}, to a peer {pct(t[('P', 'N')]['אנכי'], sum(t[('P', 'N')].values()))}, down {pct(t[('D', 'N')]['אנכי'], sum(t[('D', 'N')].values()))}.",
      'table': {'cols': ['Direction', 'אנכי', 'אני', 'Share אנכי', 'Torah', 'Prophets'], 'rows': rows, 'he': []},
      'notes': [f"What does change is the book. Share of אנכי among human speakers: {books}. It falls steadily through the Prophets, which points to a change in the language over time and not to register.",
                f"God’s own usage moves the other way and earlier. Before שמות ו׳ He says אנכי in {sh(t[('era', 'pre')])}. From שמות ו׳ to the end of the Torah it is {sh(t[('era', 'T')])}, the rest being אני, most often in אני ה׳. In the Prophets it is {sh(t[('era', 'N')])}.",
                'The lesson for the method: a pattern that held on 144 cases with a clear margin did not survive the next 375. The sample was mostly בראשית, where speaking up happens to coincide with the older, fuller form.'],
      'codes': LAB13, 'items': items})
    # ------------------------------------------------------------ T18, T19: not sample-based
    for tid in ('t18', 't19'):
        o = dict(OLD[tid]); o['method'] = o['method'] + ' This test does not depend on the sample, so the wider run leaves it unchanged.'
        tests.append(o)
    # ------------------------------------------------------------ T20: reading 2 (anger belongs to ה׳; אלהים repays in kind)
    from groups import base
    isE = lambda g: g['cat'] == 'ELOHIM' and g['f'] not in ('c', 'x')
    byv = collections.defaultdict(list)
    for gi, g in enumerate(gs): byv[g['vi']].append(gi)
    ANG_N = {'639': 'אף', '2534': 'חמה', '7068': 'קנאה', '2740': 'חרון', '5678': 'עברה', '7110': 'קצף', '3708': 'כעס'}
    ANG_V = {'7107': 'קצף', '599': 'התאנף', '3707': 'הכעיס', '7065': 'קנא', '2194': 'זעם'}
    FAV_N = {'160': 'אהבה', '2617': 'חסד', '7356': 'רחמים'}
    FAV_V = {'157': 'אהב', '5162': 'נחם', '2654': 'חפץ', '7521': 'רצה', '2550': 'חמל', '7355': 'רחם', '2603': 'חנן', '2836': 'חשק'}
    NOTGOD = {'1K19:10', '1K19:14', 'N25:13',                       # zeal of אליהו and of פינחס, not God's
              'D3:23', '1K8:59', 'Jdg5:31', '1S1:5', 'G33:10',      # people pleading, loving, or another subject
              'Jdg13:23', '1S2:25'}                                  # חפץ להמית: a will to kill, not favour
    GODLOVES = {'D23:6', '2S12:24'}
    items = []; seen = set()
    for vi, v in enumerate(vs):
        W = v['w']; starts = {gs[gi]['i']: gi for gi in byv[vi]}
        for i, w in enumerate(W):
            b = base(w['l']); k = K(vi)
            for kind, NN, VV in (('anger', ANG_N, ANG_V), ('fav', FAV_N, FAV_V)):
                gi = None; word = None
                if b in NN and (i + 1) in starts: gi = starts[i + 1]; word = NN[b]
                elif b in VV:
                    word = VV[b]
                    for j in (i + 1, i + 2):
                        if j in starts: gi = starts[j]; break
                    if gi is None:
                        for g2 in byv[vi]:
                            if gs[g2]['i'] + gs[g2]['n'] == i: gi = g2
                if gi is None or (gi, kind) in seen: continue
                g = gs[gi]
                if g['s'] == 'C' or not (isY(g) or isE(g)): continue
                seen.add((gi, kind))
                if k in NOTGOD: code = 'X'
                elif kind == 'anger': code = 'anger'
                elif word == 'נחם': code = 'regret'
                elif word in ('חשק', 'אהבה') or (word == 'אהב' and k in GODLOVES): code = 'love'
                elif word == 'אהב': code = 'X'                       # people loving God
                elif word == 'חפץ' and k != 'N14:8': code = 'X'
                else: code = 'grace'
                items.append({'g': gi, 'code': code, 'note': word})
    tot = collections.defaultdict(collections.Counter)
    for g in gs:
        if g['s'] != 'C' and (isY(g) or isE(g)): tot[(vs[g['vi']]['b'], g['sc'] == 'N')]['Y' if isY(g) else 'E'] += 1
    def local(g):
        c_ = tot[(vs[g['vi']]['b'], g['sc'] == 'N')]; return c_['E'] / (c_['E'] + c_['Y'])
    def pmf(ps):                       # distribution of the number of אלהים if each case followed its local base rate
        dist = [1.0]
        for q in ps:
            nd = [0.0] * (len(dist) + 1)
            for x, pr in enumerate(dist): nd[x] += pr * (1 - q); nd[x + 1] += pr * q
            dist = nd
        return dist
    rows = []; stat = {}
    for code, lab in (('anger', 'Anger: אף, חמה, קצף, התאנף, הכעיס'), ('regret', 'Regret or relenting: נחם'), ('love', 'Love and desire: אהב, חשק'), ('grace', 'Grace and favour: חנן, חסד, רצה, חפץ')):
        its = [i for i in items if i['code'] == code]; ps = [local(gs[i['g']]) for i in its]
        nE = sum(1 for i in its if isE(gs[i['g']])); nY = len(its) - nE; dist = pmf(ps)
        stat[code] = (nY, nE, sum(ps), sum(dist[:nE + 1]), sum(dist[nE:]))
        rows.append([lab, nY, nE, f"{sum(ps):.1f}"])
    t1items = [t for t in tests if t['id'] == 't1'][0]['items']
    jits = [i for i in t1items if i['code'] == 'J' and (isY(gs[i['g']]) or isE(gs[i['g']]))]
    jE = sum(1 for i in jits if isE(gs[i['g']])); jps = [local(gs[i['g']]) for i in jits]; jd = pmf(jps)
    rows.append(['Repays in kind (the acts coded “judges” in test 1)', len(jits) - jE, jE, f"{sum(jps):.1f}"])
    aY, aE, aexp, aple, _ = stat['anger']; gY, gE, gexp, _, gpge = stat['grace']
    tests.append({'id': 't20', 'n': 20, 'title': 'Anger belongs to ה׳; אלהים only repays in kind', 'verdict': 'Anger leans to ה׳, though only borderline; repayment does not lean to אלהים',
      'source': 'A reading proposed in this study, not a classical source', 'claim': 'Only someone in a relationship gets angry. אלהים sustains, and where He judges it is consequence, measure for measure.',
      'prediction': 'Words for divine anger should attach to ה׳ and almost never to אלהים. Repayment in kind should lean toward אלהים. Either could fail.',
      'method': f"A direct scan of all eleven books, with no syntax guessing: a feeling-noun in construct right before a sacred name (אף ה׳), or a feeling-verb with the name right after it or right before it. I then set aside the {sum(1 for i in items if i['code'] == 'X')} hits where the feeling is a person’s (ואהבת את ה׳, קנא קנאתי לה׳). “Expected” is how many would be אלהים if each case simply followed the mix of names in its own book and voice.",
      'headline': f"Anger: ה׳ in {aY} of {aY + aE}. The one exception is ויחר אף אלהים at בלעם (במדבר כ״ב, כ״ב). By the local mix of names {aexp:.1f} would have been אלהים, so the odds of a result this lopsided by chance are about 1 in {round(1 / aple)}: suggestive, not settled. Repayment in kind does not lean toward אלהים at all: {jE} of {len(jits)}, where {sum(jps):.1f} were expected. The first half of the reading survives as a tendency. The second half was an over-reading of one chapter, the story of אבימלך.",
      'table': {'cols': ['God’s feeling or act', 'ה׳', 'אלהים', 'אלהים expected'], 'rows': rows, 'he': []},
      'notes': [f"Regret and love are also ה׳ every time ({stat['regret'][0]} and {stat['love'][0]}), but those counts are too small to mean much on their own: about {stat['regret'][2] + stat['love'][2]:.1f} אלהים were expected in the two together.",
                f"Grace is the one feeling that takes אלהים freely: {gE} of {gY + gE}. Three of the four are in בראשית, said by יעקב to עשו and by יוסף, still unrecognised, to בנימין. People in בראשית say אלהים so often that {gexp:.1f} were expected anyway, so this is not a finding yet.",
                'The expected column matters. Anger words cluster in דברים and מלכים, where אלהים alone is rare in any case. Against the flat rate for all eleven books (13%) the result would look stronger than it is.'],
      'codes': {'anger': 'God’s anger', 'regret': 'God regrets or relents', 'love': 'God loves or desires', 'grace': 'God shows grace or favour', 'X': 'a person’s feeling, set aside'}, 'items': items})
    # ------------------------------------------------------------ T21: reading 4 (two endings)
    inrev = set(); named = []
    for r in REVS:
        for vi in range(r[3], r[4] + 1): inrev.add(vi)
        if r[2] not in ('אין נמען', 'ביד עבדיו הנביאים'): named.append(r[3])
    BL = [('בראשית א׳–י״א', 'Gen', 1, 11), ('בראשית י״ב–כ״ה', 'Gen', 12, 25), ('בראשית כ״ו–ל״ו', 'Gen', 26, 36), ('בראשית ל״ז–נ׳', 'Gen', 37, 50),
          ('שמות', 'Exod', 1, 99), ('ויקרא', 'Lev', 1, 99), ('במדבר', 'Num', 1, 99), ('דברים', 'Deut', 1, 99), ('יהושע', 'Josh', 1, 99), ('שופטים', 'Judg', 1, 99),
          ('שמואל א׳', '1Sam', 1, 99), ('שמואל ב׳', '2Sam', 1, 99), ('מלכים א׳ א׳–י״א', '1Kgs', 1, 11), ('מלכים א׳ י״ב–כ״ב', '1Kgs', 12, 22),
          ('מלכים ב׳ א׳–י״ג', '2Kgs', 1, 13), ('מלכים ב׳ י״ד–כ׳', '2Kgs', 14, 20), ('מלכים ב׳ כ״א–כ״ה', '2Kgs', 21, 25)]
    rows = []; Rb = {}
    for name, b, c1, c2 in BL:
        vis = {vi for vi, v in enumerate(vs) if v['b'] == b and c1 <= v['c'] <= c2}; n = len(vis)
        gg = [g for g in gs if g['vi'] in vis and g['s'] != 'C']
        nY = sum(1 for g in gg if isY(g) and g['sc'] == 'N'); nYs = sum(1 for g in gg if isY(g) and g['sc'] == 'N' and g['r'] == 's')
        pY = sum(1 for g in gg if isY(g) and g['sc'] in ('A', 'U', 'K')); pE = sum(1 for g in gg if isE(g) and g['sc'] in ('A', 'U', 'K'))
        ad = sum(1 for vi in vis if vi in inrev); nm = sum(1 for a_ in named if a_ in vis)
        Rb[name] = (n, nY, nYs, pY, pE, ad, nm)
        rows.append([name, n, f"{100 * nY / n:.1f}", f"{100 * nYs / n:.1f}", f"{pY} : {pE}", f"{100 * ad / n:.1f}", nm])
    gy = Rb['בראשית ל״ז–נ׳']; gk = Rb['מלכים ב׳ כ״א–כ״ה']; ga = Rb['בראשית י״ב–כ״ה']; gj = Rb['בראשית כ״ו–ל״ו']; ke = Rb['מלכים א׳ י״ב–כ״ב']; k1 = Rb['מלכים ב׳ א׳–י״ג']
    tests.append({'id': 't21', 'n': 21, 'title': 'Two endings: the name recedes in בראשית, the voice in מלכים', 'verdict': 'Mostly holds; the voice breaks earlier than I said',
      'source': 'A reading proposed in this study, not a classical source', 'claim': 'Before מצרים the name itself fades from the story. Before בבל the name stays and it is the voice that goes.',
      'prediction': 'In the last block of בראשית the rate of ה׳ should be the lowest in the book. In the last block of מלכים the rate of ה׳ should not fall, and divine address should be at its lowest. Each of the three could fail.',
      'method': 'Each book, with בראשית and מלכים cut into blocks. Columns: how often the narrator says ה׳ per 100 pesukim; how often ה׳ is the subject of a verb in the narrator’s voice; what people say (ה׳ against אלהים alone); how many pesukim per 100 fall inside a divine address from the התגלויות list; and how many addresses have a named recipient. “/100” means per 100 pesukim.',
      'headline': f"The name in בראשית: holds for what people say, {ga[3]} : {ga[4]} in the אברהם chapters, {gj[3]} : {gj[4]} in the יעקב chapters and {gy[3]} : {gy[4]} from יוסף on. The narrator drops the name a block earlier, from כ״ו. The name in מלכים: it does not recede at all. In the last five chapters the narrator says ה׳ {100 * gk[1] / gk[0]:.0f} times per 100 pesukim, the highest rate in the eleven books. The voice in מלכים: it does thin out, but the break is after אליהו (from {100 * ke[5] / ke[0]:.1f} pesukim of address per 100 to {100 * k1[5] / k1[0]:.1f}), not at the end. In the last five chapters no address has a named recipient.",
      'table': {'cols': ['Block', 'Pesukim', 'Narrator: ה׳ /100', 'ה׳ acting /100', 'People: ה׳ : אלהים', 'Address /100', 'To a named person'], 'rows': rows, 'he': [0]},
      'notes': ['The two endings differ more sharply than the reading claimed. From בראשית מ׳ on the narrator all but stops naming God, and יוסף and his brothers say אלהים. In the last chapters of מלכים ב׳ the narrator says ה׳ in about every third pasuk and makes Him the stated cause: כי על אף ה׳ היתה, וישלח ה׳ בו. One exile is told with God unnamed, the other as His stated doing.',
                'What is left of the voice at the end of מלכים is two decrees with no one addressed (מלכים ב׳ כ״א, י׳ and כ״ג, כ״ז). Counted as pesukim they keep the last block from being the lowest, so on the measure I set in advance that prediction fails; it holds only on the stricter count in the last column.',
                'ויקרא and דברים look silent in the address column only because each is nearly one long speech, which the התגלויות list enters once.'],
      'codes': {}, 'items': []})
    return tests
