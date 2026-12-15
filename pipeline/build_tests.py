"""Claims tested: assemble the thirteen consolidated tests across Tanakh.
Nine claims test divine-name usage (group='names'); four are language and method controls (group='controls')."""
import collections, json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIPE = os.path.join(ROOT, 'pipeline')
CODING = os.path.join(PIPE, 'coding')
for _p in (PIPE, CODING):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from groups import base
import outsider_addressee as OA
import t1r_codes, t13r_codes, c2_blind_codes, t13r_blind_codes

T1_V1 = json.load(open(os.path.join(PIPE, 't1_keys.json'), encoding='utf8'))
T1_W = json.load(open(os.path.join(PIPE, 't1w_keys.json'), encoding='utf8'))
T1_R_ORDER = json.load(open(os.path.join(CODING, 't1r_order.json'), encoding='utf8'))
T1_R_CODES = ''.join(t1r_codes.CODES.split())
assert len(T1_R_ORDER) == len(T1_R_CODES) == 857, (len(T1_R_ORDER), len(T1_R_CODES))
T1_R = dict(zip(T1_R_ORDER, T1_R_CODES))

T13_V1 = json.load(open(os.path.join(PIPE, 't13_keys.json'), encoding='utf8'))
T13_W = json.load(open(os.path.join(PIPE, 't13w_keys.json'), encoding='utf8'))
T13_R_ROWS = json.load(open(os.path.join(CODING, 't13r_rows.json'), encoding='utf8'))
T13_R_CODES = ''.join(t13r_codes.CODES.split())
assert len(T13_R_ROWS) == len(T13_R_CODES) == 714, (len(T13_R_ROWS), len(T13_R_CODES))

C2_BLIND_SAMPLE = json.load(open(os.path.join(CODING, 'c2_blind_sample.json'), encoding='utf8'))
C2_BLIND_CODES = ''.join(c2_blind_codes.CODES.split())
assert len(C2_BLIND_SAMPLE) == len(C2_BLIND_CODES) == 100, (len(C2_BLIND_SAMPLE), len(C2_BLIND_CODES))

T13R_BLIND_SAMPLE = json.load(open(os.path.join(CODING, 't13r_blind_sample.json'), encoding='utf8'))
T13R_BLIND_CODES = ''.join(t13r_blind_codes.CODES.split())
assert len(T13R_BLIND_SAMPLE) == len(T13R_BLIND_CODES) == 150, (len(T13R_BLIND_SAMPLE), len(T13R_BLIND_CODES))

YF = ('YHVH', 'YHVH_ELOHIM', 'YHVH_ELOHEI', 'YHVH_TZEVAOT', 'ADONAI_YHVH')
BKL11 = {'Gen': 'G', 'Exod': 'E', 'Lev': 'L', 'Num': 'N', 'Deut': 'D',
         'Josh': 'Jos', 'Judg': 'Jdg', '1Sam': '1S', '2Sam': '2S', '1Kgs': '1K', '2Kgs': '2K'}
BEN11 = {'Gen': 'Bereshit', 'Exod': 'Shemot', 'Lev': 'Vayikra', 'Num': 'Bamidbar', 'Deut': 'Devarim',
         'Josh': 'Yehoshua', 'Judg': 'Shoftim', '1Sam': '1 Shmuel', '2Sam': '2 Shmuel', '1Kgs': '1 Melachim', '2Kgs': '2 Melachim'}
BKH = {'Gen': 'בראשית', 'Exod': 'שמות', 'Lev': 'ויקרא', 'Num': 'במדבר', 'Deut': 'דברים',
       'Josh': 'יהושע', 'Judg': 'שופטים', '1Sam': 'שמואל א׳', '2Sam': 'שמואל ב׳', '1Kgs': 'מלכים א׳', '2Kgs': 'מלכים ב׳',
       'Isa': 'ישעיהו', 'Jer': 'ירמיהו', 'Ezek': 'יחזקאל',
       'Hos': 'הושע', 'Joel': 'יואל', 'Amos': 'עמוס', 'Obad': 'עובדיה', 'Jonah': 'יונה', 'Mic': 'מיכה',
       'Nah': 'נחום', 'Hab': 'חבקוק', 'Zeph': 'צפניה', 'Hag': 'חגי', 'Zech': 'זכריה', 'Mal': 'מלאכי',
       'Ps': 'תהלים', 'Prov': 'משלי', 'Job': 'איוב', 'Song': 'שיר השירים', 'Ruth': 'רות', 'Lam': 'איכה',
       'Eccl': 'קהלת', 'Esth': 'אסתר', 'Dan': 'דניאל', 'Ezra': 'עזרא', 'Neh': 'נחמיה',
       '1Chr': 'דברי הימים א׳', '2Chr': 'דברי הימים ב׳'}

st = lambda s: re.sub('[֑-ׇ]', '', s)
letters_only = lambda t: ''.join(ch for ch in t if '\u05d0' <= ch <= '\u05ea')
pct = lambda a, b: f'{round(100 * a / b)}%' if b else '-'
frac = lambda a, b: f'{a} of {b} ({pct(a, b)})' if b else '-'

def heb(n):
    o = ['', 'א', 'ב', 'ג', 'ד', 'ה', 'ו', 'ז', 'ח', 'ט']
    t = ['', 'י', 'כ', 'ל', 'מ', 'נ', 'ס', 'ע', 'פ', 'צ']
    s = ''
    if n >= 100:
        s += 'ק'
        n -= 100
    if n == 15:
        return s + 'טו'
    if n == 16:
        return s + 'טז'
    return s + t[n // 10] + o[n % 10]

def pmf(ps):
    dist = [1.0]
    for p in ps:
        nd = [0.0] * (len(dist) + 1)
        for i, q in enumerate(dist):
            nd[i] += q * (1 - p)
            nd[i + 1] += q * p
        dist = nd
    return dist

def tail(ps, k):
    """P(X <= k) for a sum of independent Bernoulli(p) variables."""
    return sum(pmf(ps)[:k + 1])

def odds(p):
    return ('less than 1 in a million' if p < 1e-6 else
            'less than 1 in 1,000' if p < 1e-3 else
            'no better than even' if p > 0.5 else
            f'about 1 in {round(1 / p)}')

def fisher_two_sided(a, b, c, d_):
    n = a + b + c + d_
    r1 = a + b
    c1 = a + c
    p = lambda x: math.comb(r1, x) * math.comb(n - r1, c1 - x) / math.comb(n, c1)
    p0 = p(a)
    return sum(p(x) for x in range(max(0, c1 - (n - r1)), min(r1, c1) + 1) if p(x) <= p0 * (1 + 1e-9))


def cohen_kappa(xs, ys):
    n = len(xs)
    assert n == len(ys) and n > 0
    agree = sum(1 for x, y in zip(xs, ys) if x == y)
    po = agree / n
    cx, cy = collections.Counter(xs), collections.Counter(ys)
    pe = sum((cx[c] / n) * (cy[c] / n) for c in set(cx) | set(cy))
    return agree, n, (po - pe) / (1 - pe) if pe < 1 else 1.0


# Hand tables for specific claims
T2_EARLY = {
    'G13:14': ('S', 'a promise'), 'G18:17': ('S', 'deliberates over סדום'), 'G19:24': ('D', ''),
    'G21:1': ('H', ''), 'G24:1': ('H', ''), 'G24:35': ('H', ''), 'G24:56': ('H', ''),
    'E9:23': ('D', ''), 'E10:13': ('D', ''), 'E12:29': ('D', ''), 'E12:36': ('H', ''), 'E13:21': ('H', ''),
    'N14:9': ('H', ''), 'N30:6': ('H', ''), 'N30:9': ('H', ''), 'N30:13': ('H', ''),
    'D4:21': ('D', ''), 'D17:16': ('S', ''), 'D26:18': ('H', ''), 'D31:2': ('S', 'a verdict: לא תעבר'),
    'D31:8': ('H', ''), 'D32:30': ('D', ''),
    'Jos10:11': ('D', ''), 'Jos23:5': ('D', ''), 'Jdg1:22': ('H', ''),
    '1S1:5': ('D', ''), '1S3:19': ('H', ''), '1S9:15': ('S', ''), '1S9:17': ('S', ''),
    '1S12:12': ('N', ''), '1S15:35': ('N', ''), '1S16:7': ('N', ''), '1S16:18': ('H', ''),
    '1S17:37': ('H', ''), '1S18:14': ('H', ''), '1S24:20': ('H', ''), '1S26:23': ('J', ''),
    '1S28:16': ('D', ''), '2S5:10': ('H', ''), '2S7:1': ('H', ''), '2S10:12': ('N', ''),
    '2S12:24': ('H', ''), '2S14:17': ('H', ''), '2S17:14': ('D', 'a verdict on אבשלום'),
    '2S22:29': ('H', ''), '1K5:26': ('H', ''), '1K14:5': ('S', ''),
    '1K22:23': ('S', 'follows the scene of the heavenly court'),
    '2K4:27': ('N', ''), '2K9:25': ('S', 'a verdict on אחאב'), '2K10:10': ('D', ''),
}
T2_LATE = [x.split('=') for x in (
    "Isa3:17=D Isa31:3=D Isa53:6=D Isa53:10=D Isa58:9=H Jer10:10=N Jer11:17=S Jer11:18=S Jer11:20=J Jer14:10=J Jer20:11=H Jer20:12=J Jer47:7=S "
    "Ezek13:6=N Ezek22:28=N Ezek35:10=N Hos12:6=N Joel2:11=N Joel4:16=N Joel4:16=H Joel4:21=N Amos3:6=D Jonah1:4=D Mic2:13=H Hab2:20=N Zech9:14=H "
    "Ps9:8=J Ps27:10=H Ps34:7=H Ps34:18=H Ps55:17=H Ps96:5=N Ps118:13=H Ps125:2=H Prov16:9=N Prov25:22=J Job1:21=D Job42:10=H Job42:12=H Ruth1:21=D "
    "1Chr11:9=H 1Chr14:17=H 1Chr16:26=N 1Chr19:13=N 2Chr1:1=H 2Chr18:22=S 2Chr18:31=H 2Chr20:17=H 2Chr24:24=D"
).split()]
T2_LATE_NOTES = {
    'Jer11:17': 'a verdict: דבר עליך רעה',
    'Jer47:7': 'a command to the sword',
    '2Chr18:22': 'follows the scene of the heavenly court',
    'Jer11:18': 'makes the plot known',
}

EXP3 = {
    'G14:19': 'none', 'G14:20': 'none', 'G16:13': 'revelation', 'G19:14': 'heard', 'G19:18': 'heard',
    'G20:4': 'revelation', 'G21:22': 'revelation', 'G21:23': 'revelation', 'G23:6': 'none',
    'G24:31': 'heard', 'G24:50': 'heard', 'G24:51': 'heard', 'G26:28': 'witnessed', 'G26:29': 'witnessed',
    'G30:27': 'heard', 'G31:29': 'revelation', 'G31:49': 'heard', 'G31:50': 'heard', 'G31:53': 'heard',
    'G41:38': 'heard', 'G41:39': 'heard', 'G43:23': 'heard',
    'E5:2': 'heard', 'E5:8': 'heard', 'E5:17': 'heard', 'E8:15': 'witnessed',
    'E18:10': 'heard', 'E18:11': 'heard', 'E18:19': 'heard', 'E18:21': 'heard', 'E18:23': 'heard',
}
C3 = {
    'בלק': 'heard', 'רחב': 'heard', 'הגבעונים': 'heard', 'אדני בזק': 'none', 'איש מדין': 'none',
    'כהני פלשתים וקסמיהם': 'witnessed', 'דואג האדמי': 'heard', 'אכיש': 'heard', 'נער מצרי': 'none',
    'אתי הגתי': 'heard', 'הכושי': 'heard', 'ארונה': 'heard', 'חירם': 'heard', 'מלכת שבא': 'heard',
    'עבדי מלך ארם': 'witnessed', 'איזבל': 'heard', 'עבדי בן הדד': 'heard', 'בן הדד': 'heard',
    'אנשי מלך אשור': 'witnessed', 'מלך אשור': 'witnessed', 'רבשקה': 'heard', 'סנחריב': 'heard',
    'מלך בבל': 'none', 'נבוזראדן': 'heard', 'רב החבל': 'none', 'המלחים': 'heard', 'מלך נינוה': 'heard',
    'השטן': 'revelation', 'המבשר': 'none', 'אשת איוב': 'none',
    'איוב': 'none', 'אליפז': 'none', 'בלדד': 'none', 'צופר': 'none', 'אליהוא': 'none',
    'נבוכדנצר': 'witnessed', 'המלכה': 'witnessed', 'בלשאצר': 'heard', 'הסרכים': 'heard',
    'כורש': 'heard', 'צרי יהודה ובנימין': 'heard', 'תתני': 'heard', 'ארתחשסתא': 'heard',
    'חורם': 'heard', 'נכו': 'none',
}

JOB_BLOW5 = {'Job5:17', 'Job6:4', 'Job21:20', 'Job23:16', 'Job27:2', 'Job27:13', 'Job40:2'}
SH5_NONJOB = {
    'Gen17:1': ('הקב״ה אל אברם', 'פרו ורבו · זרע · ארץ · ברית', 'yes', 'yes', 'promise'),
    'Gen28:3': ('יצחק אל יעקב', 'פרו ורבו · זרע · ארץ', 'yes', 'yes', 'promise'),
    'Gen35:11': ('הקב״ה אל יעקב', 'פרו ורבו · זרע · ארץ · מלכים', 'yes', 'yes', 'promise'),
    'Gen43:14': ('יעקב אל בניו', 'רחמים לפני האיש', 'no', 'yes', 'providence'),
    'Gen48:3': ('יעקב אל יוסף', 'פרו ורבו · זרע · ארץ', 'yes', 'yes', 'promise'),
    'Gen49:25': ('יעקב אל יוסף', 'ברכות שדים ורחם', 'no', 'yes', 'providence'),
    'Exod6:3': ('הקב״ה אל משה', 'ארץ · ברית', 'yes', 'yes', 'promise'),
    'Num24:4': ('בלעם, במשלו', 'מחזה שדי יחזה · נפל וגלוי עינים', 'no', 'yes', 'vision'),
    'Num24:16': ('בלעם, במשלו', 'מחזה שדי יחזה · נפל וגלוי עינים', 'no', 'yes', 'vision'),
    'Isa13:6': ('ישעיהו, משא בבל', 'קרוב יום ה׳ · כשד משדי יבוא', 'no', 'yes', 'blow'),
    'Ezek1:24': ('יחזקאל, במראה', 'קול כנפיהם כקול מים רבים כקול שדי', 'no', 'yes', 'vision'),
    'Ezek10:5': ('יחזקאל, במראה', 'קול כנפי הכרובים … כקול אל שדי בדברו', 'no', 'yes', 'vision'),
    'Joel1:15': ('יואל, על השד', 'קרוב יום ה׳ וכשד משדי יבוא', 'no', 'yes', 'blow'),
    'Ps68:15': ('דוד, מזמור', 'בפרש שדי מלכים בה תשלג בצלמון', 'no', 'yes', 'providence'),
    'Ps91:1': ('המשורר', 'ישב בסתר עליון בצל שדי יתלונן', 'no', 'yes', 'providence'),
    'Ruth1:20': ('נעמי אל נשי בית לחם', 'קראן לי מרא כי המר שדי לי מאד', 'no', 'yes', 'blow'),
    'Ruth1:21': ('נעמי אל נשי בית לחם', 'ה׳ ענה בי ושדי הרע לי', 'no', 'yes', 'blow'),
}

SPATIAL8 = {'G24:61', 'G32:20', 'G35:5', 'G37:17', 'G44:4', 'E3:1', 'E11:5', 'E14:8'}
OTHER8 = {'G22:13', 'G16:13'}
NOTE8 = {
    'G11:10': 'two years, stated', 'G9:28': '350 years, beginning at once',
    'G24:55': 'a year or ten months first, stated', 'G24:67': 'about three years by the Torah’s numbers',
    'E7:25': 'seven days, stated', 'G25:26': 'moments: the second twin', 'G38:30': 'moments: the second twin',
    'G22:1': 'the pasuk before says ימים רבים', 'G13:14': 'the same scene',
    'G15:1': 'no chronology given', 'G39:7': 'no chronology given', 'G40:1': 'no chronology given',
    'G22:20': 'no chronology given', 'G48:1': 'no chronology given',
}
MOTION = {'1980', '7291', '935', '3318', '5186', '2181', '4390', '7725', '6437', '1692', '5927', '3381', '5674', '7323', '5127', '1814', '5437', '3212'}


def make_all_tests(vs, gs, vidx, NT, NL, NK, revs, prophet):
    isY = lambda g: g['cat'] in YF
    isE = lambda g: g['cat'] == 'ELOHIM' and g['f'] not in ('c', 'x')
    old = lambda vi: vs[vi]['b'] == 'Gen' or (vs[vi]['b'] == 'Exod' and vs[vi]['c'] <= 20)
    K11 = lambda vi: f"{BKL11[vs[vi]['b']]}{vs[vi]['c']}:{vs[vi]['v']}"
    part_of = lambda vi: 'תורה' if vi < NT else 'נביאים ראשונים' if vi < NL else 'נביאים אחרונים' if vi < NK else 'כתובים'
    free = [g for g in gs if g['s'] == 'K' and not g.get('sl')]

    # Local book-and-voice base rate of אלהים vs ה׳ across all 39 books
    tot_ye = collections.defaultdict(collections.Counter)
    for g in gs:
        if g['s'] != 'C' and (isY(g) or isE(g)):
            tot_ye[(vs[g['vi']]['b'], g['sc'] == 'N')]['Y' if isY(g) else 'E'] += 1

    def local_e_rate(g):
        c_ = tot_ye[(vs[g['vi']]['b'], g['sc'] == 'N')]
        return c_['E'] / (c_['E'] + c_['Y'])

    tests = []

    # =========================================================================
    # CLAIM 1: ה׳ is רחמים, אלהים is דין (all of Tanakh: 1,812 hand-coded clauses)
    # =========================================================================
    LAB1 = {
        'H': 'helps',
        'D': 'harms',
        'B': 'saves one side by striking the other',
        'J': 'judges',
        'N': 'neither',
        'X': 'not an act (set aside)',
    }

    def fam1(g):
        if g['s'] == 'C':
            return None
        if isY(g):
            return 'ה׳ (all forms)'
        if g['cat'] == 'ELOHIM':
            return 'אלהים' if g['f'] not in ('c', 'x') else None
        if g['cat'] == 'ADONAI':
            return 'אדני alone'
        if g['cat'] in ('EL', 'ELOAH', 'SHADDAI', 'EL_SHADDAI', 'EL_ELYON', 'EL_OLAM', 'EL_ROI'):
            return 'אל · אלוה · שדי'
        return None

    items1 = []
    psc1 = collections.Counter()
    for gi, g in enumerate(gs):
        v = vs[g['vi']]
        if g['vi'] < NL:
            k = f"{K11(g['vi'])}#{g['i']}"
            cd = T1_V1.get(k) or T1_W.get(k)
        else:
            k = f"{v['b']}{v['c']}:{v['v']}#{g['i']}"
            cd = T1_R.get(k)
        if cd is None:
            continue
        items1.append({'g': gi, 'code': cd})
        f1 = fam1(g)
        if cd != 'X' and f1 and v['b'] == 'Ps':
            psc1[(f1, 42 <= v['c'] <= 83)] += 1
    assert len(items1) == 1812, len(items1)

    def tally1(filt):
        t = collections.defaultdict(collections.Counter)
        for it in items1:
            if it['code'] == 'X':
                continue
            g = gs[it['g']]
            f = fam1(g)
            if f and filt(g):
                t[f][it['code']] += 1
        return t

    pc1 = lambda a, b: f"{a} ({round(100 * a / b)}%)" if b else '0 (0%)'
    n_c = lambda c: sum(c.values())
    hard_c = lambda c: c['D'] + c['B'] + c['J']
    Yn, En, An, Ln = 'ה׳ (all forms)', 'אלהים', 'אדני alone', 'אל · אלוה · שדי'

    def add_rows1(target, label, t, names=(Yn, En, An, Ln), min_n=8):
        for f in names:
            c = t[f]
            n = n_c(c)
            if n >= min_n or (f in (Yn, En) and n > 0 and min_n == 0):
                target.append([label, f, n, pc1(c['H'], n), pc1(c['D'], n), pc1(c['B'], n), c['J'], pc1(c['N'], n)])

    PART_SCOPES = (
        ('כל התנ״ך', lambda g: True, (Yn, En, An, Ln), 8),
        ('תורה', lambda g: g['vi'] < NT, (Yn, En, An, Ln), 8),
        ('נביאים ראשונים', lambda g: NT <= g['vi'] < NL, (Yn, En), 0),
        ('נביאים אחרונים', lambda g: NL <= g['vi'] < NK, (Yn, En, An), 7),
        ('כתובים', lambda g: g['vi'] >= NK, (Yn, En, An, Ln), 8),
    )
    rows1_parts = []
    R1 = {}
    for label, filt, nms, mn in PART_SCOPES:
        t = tally1(filt)
        R1[label] = t
        add_rows1(rows1_parts, label, t, nms, mn)

    BOOK_SCOPES = (
        ('בראשית and שמות א׳–כ׳', lambda g: old(g['vi']), (Yn, En), 0),
        ('תורה and נביאים ראשונים, narrator only', lambda g: g['vi'] < NL and g['sc'] == 'N', (Yn, En), 0),
        ('ישעיהו', lambda g: vs[g['vi']]['b'] == 'Isa', (Yn, En, An, Ln), 8),
        ('ירמיהו', lambda g: vs[g['vi']]['b'] == 'Jer', (Yn, En, An, Ln), 8),
        ('יחזקאל and תרי עשר', lambda g: NL <= g['vi'] < NK and vs[g['vi']]['b'] not in ('Isa', 'Jer'), (Yn, En, An, Ln), 8),
        ('תהלים', lambda g: vs[g['vi']]['b'] == 'Ps', (Yn, En, An, Ln), 8),
        ('איוב', lambda g: vs[g['vi']]['b'] == 'Job', (Yn, En, An, Ln), 8),
        ('איכה', lambda g: vs[g['vi']]['b'] == 'Lam', (Yn, En, An, Ln), 5),
        ('דברי הימים', lambda g: vs[g['vi']]['b'] in ('1Chr', '2Chr'), (Yn, En, An, Ln), 8),
        ('The rest of כתובים', lambda g: g['vi'] >= NK and vs[g['vi']]['b'] not in ('Ps', 'Job', 'Lam', '1Chr', '2Chr'), (Yn, En, An, Ln), 8),
    )
    rows1_books = []
    for label, filt, nms, mn in BOOK_SCOPES:
        t = tally1(filt)
        R1[label] = t
        add_rows1(rows1_books, label, t, nms, mn)

    nset1 = sum(1 for i in items1 if i['code'] == 'X')
    ALL1, TOR1, FP1, LP1, KET1 = R1['כל התנ״ך'], R1['תורה'], R1['נביאים ראשונים'], R1['נביאים אחרונים'], R1['כתובים']
    pn_fp = [gs[i['g']] for i in items1 if NT <= gs[i['g']]['vi'] < NL and i['code'] in ('D', 'B', 'J') and isE(gs[i['g']])]
    psY, psE = R1['תהלים'][Yn], R1['תהלים'][En]
    chY, chE = R1['דברי הימים'][Yn], R1['דברי הימים'][En]
    p_ps = fisher_two_sided(psY['H'], n_c(psY) - psY['H'], psE['H'], n_c(psE) - psE['H'])
    p_ch = fisher_two_sided(chY['H'], n_c(chY) - chY['H'], chE['H'], n_c(chE) - chE['H'])
    adn_late = LP1[An] + KET1[An]
    isa_a, lam_a = R1['ישעיהו'][An], R1['איכה'][An]
    jbL, jbY = R1['איוב'][Ln], R1['איוב'][Yn]
    sh1 = lambda sc, f, k: round(100 * R1[sc][f][k] / n_c(R1[sc][f]))

    tests.append({
        'id': 'c1', 'n': 1, 'group': 'names',
        'title': 'ה׳ is רחמים, אלהים is דין',
        'verdict': 'Fails: in the Torah ה׳ harms more; elsewhere the acts follow the book, not the name',
        'source': 'ספרי דברים כ״ו; רש״י בראשית א׳, א׳; שמות רבה ג׳, ו׳',
        'claim': 'Where Tanakh says ה׳ it speaks of mercy, and where it says אלהים it speaks of judgment.',
        'prediction': 'If the names sort acts this way, אלהים should be the subject of the harming acts and ה׳ of the helping ones, and that difference should hold from book to book.',
        'method': (f"Every clause in Tanakh where a sacred name is the subject of a verb other than a verb of speech: {len(items1):,} clauses, "
                   f"each coded by hand with the name blanked and the order shuffled, by what the act does to its object "
                   f"(in נביאים אחרונים and כתובים the book was hidden too; wishes and promises were coded by the act they name). "
                   f"{nset1} turned out not to be acts and were set aside. An act that strikes one side in order to save another "
                   f"(ויתן ה׳ את סיחון בידנו) is counted on its own, as “saves by striking”."),
        'headline': (f"Across all of Tanakh אלהים harms in {ALL1[En]['D']} of its {n_c(ALL1[En])} acts ({pct(ALL1[En]['D'], n_c(ALL1[En]))}) "
                     f"and ה׳ in {ALL1[Yn]['D']} of {n_c(ALL1[Yn]):,} ({pct(ALL1[Yn]['D'], n_c(ALL1[Yn]))}). "
                     f"In the Torah the gap runs the opposite way from the claim: אלהים harms in {pct(TOR1[En]['D'], n_c(TOR1[En]))} and ה׳ in {pct(TOR1[Yn]['D'], n_c(TOR1[Yn]))}. "
                     f"In נביאים ראשונים it closes (harming, striking or judging: אלהים {frac(hard_c(FP1[En]), n_c(FP1[En]))}, ה׳ {frac(hard_c(FP1[Yn]), n_c(FP1[Yn]))}). "
                     f"In נביאים אחרונים and כתובים the share follows the book: ה׳ helps in {sh1('תהלים', Yn, 'H')}% of its acts in תהלים and {sh1('ישעיהו', Yn, 'H')}% in ישעיהו, "
                     f"but {sh1('ירמיהו', Yn, 'H')}% in ירמיהו, where it harms in {sh1('ירמיהו', Yn, 'D')}%. "
                     f"In דברי הימים, where both names act side by side, ה׳ helps in {sh1('דברי הימים', Yn, 'H')}% and אלהים in {sh1('דברי הימים', En, 'H')}% ({odds(p_ch)} by chance)."),
        'tables': [
            {'title': 'By part of Tanakh', 'cols': ['Part', 'Name', 'Acts', 'Helps', 'Harms', 'Saves by striking', 'Judges', 'Neither'], 'rows': rows1_parts, 'he': [0, 1]},
            {'title': 'By book and voice', 'cols': ['Scope or book', 'Name', 'Acts', 'Helps', 'Harms', 'Saves by striking', 'Judges', 'Neither'], 'rows': rows1_books, 'he': [1]},
        ],
        'notes': [
            'What God says is not coded, only what He does. Many decrees are speech (the curses of גן עדן, the announcement of the flood), so this is half the picture.',
            (f"Where אלהים strikes or judges in נביאים ראשונים ({len(pn_fp)} acts), {sum(1 for g in pn_fp if g['sc'] == 'N')} are the narrator’s own: "
             f"יבין subdued (שופטים ד׳, כ״ג), the adversary raised against שלמה (מלכים א׳ י״א, כ״ג), and three in the story of אבימלך (שופטים ט׳, כ״ג and נ״ו–נ״ז). "
             f"That chapter is told with אלהים throughout and is an explicit story of measure for measure. It fits the classical claim better than anything in the Torah. "
             f"The other {sum(1 for g in pn_fp if g['sc'] != 'N')} are people speaking, {sum(1 for g in pn_fp if g['sc'] == 'U')} of them outsiders: אדני בזק (כאשר עשיתי כן שלם לי אלהים), the Midianite soldier, and the Philistines."),
            f"“Saves by striking” in the Torah and נביאים ראשונים is mostly the conquest (הוריש, נתן בידך): {TOR1[Yn]['B'] + FP1[Yn]['B']} acts of ה׳. Whether those count as help or as harm, the Torah gap stays wide.",
            (f"תהלים looks at first like support for the claim: ה׳ helps in {sh1('תהלים', Yn, 'H')}% and אלהים in {sh1('תהלים', En, 'H')}% (odds {odds(p_ps)}). "
             f"But the two names do not stand side by side there. {psc1[(En, True)]} of the {n_c(psE)} acts of אלהים are in psalms 42–83, and {psc1[(Yn, False)]} of the {n_c(psY)} acts of ה׳ are outside them. "
             f"The gap is between two collections of psalms, so it cannot be credited to the name."),
            (f"אלהים alone is almost never the subject of an act in נביאים אחרונים (only {n_c(LP1[En])} cases). "
             f"In כתובים as a whole ה׳ harms in {sh1('כתובים', Yn, 'D')}% of its acts and אלהים in {sh1('כתובים', En, 'D')}%."),
            (f"The harsh name in the later books is one the claim does not mention. אדני standing alone (apart from אדני ה׳) harms in {adn_late['D']} of its {n_c(adn_late)} acts in נביאים אחרונים and כתובים: "
             f"{isa_a['D']} of {n_c(isa_a)} in ישעיהו and {lam_a['D']} of {n_c(lam_a)} in איכה."),
            f"In איוב the names of the dialogues (אל, אלוה, שדי) harm in {jbL['D']} of {n_c(jbL)} acts and help in {jbL['H']}. The name of the frame, ה׳, helps in {jbY['H']} of {n_c(jbY)}.",
            ('As a check, a second reader coded a random 150 of the 857 acts in נביאים אחרונים and כתובים without seeing my codes, the book, or any divine name in the pasuk. '
             'We agreed on 134 (89%; kappa 0.86). The 16 differences run in no one direction: most are over whether a mild act helps or is neither, or whether a non-act is “neither” or set aside. '
             'Two were slips of mine and are corrected. Counted on those 150, ה׳ helps in 57% of its acts by my codes and 53% by the second reader’s, and harms in 19% and 21%, so read differences of a few points as nothing.'),
            'The claim can survive in a different sense: דין as fixed order, not punishment. On that reading the result agrees with it. What fails is the plain version, that אלהים is the name that strikes.',
        ],
        'codes': LAB1,
        'items': items1,
    })

    # =========================================================================
    # CLAIM 2: “וה׳” means הוא ובית דינו (all of Tanakh: 100 hand-coded places)
    # =========================================================================
    LAB2 = {'H': 'helps', 'D': 'strikes', 'S': 'speaks', 'J': 'judges or repays', 'N': 'a state, or neither'}
    items2 = []
    c2_map = {}
    c2_by = collections.defaultdict(collections.Counter)
    q2 = 0
    for gi, g in enumerate(gs):
        v = vs[g['vi']]
        if g['s'] == 'C' or not isY(g):
            continue
        if g['vi'] < NL:
            if not st(v['w'][g['i']]['t']).startswith('ויהוה'):
                continue
            k = K11(g['vi'])
            assert k in T2_EARLY, k
            cd, nt = T2_EARLY[k]
        else:
            if not letters_only(v['w'][g['i']]['t']).startswith('ויהוה'):
                continue
            ref, cd = T2_LATE[q2]
            assert ref == f"{v['b']}{v['c']}:{v['v']}", (ref, v['b'], v['c'], v['v'])
            q2 += 1
            nt = T2_LATE_NOTES.get(ref, '')
        c2_map[f"{v['b']}{v['c']}:{v['v']}#{g['i']}"] = cd
        items2.append({'g': gi, 'code': cd, 'note': nt})
        c2_by[part_of(g['vi'])][cd] += 1
        c2_by['כל התנ״ך'][cd] += 1
    assert q2 == len(T2_LATE) and len(items2) == 100, (q2, len(items2))

    ag2, n2, kap2 = cohen_kappa([c2_map[k] for k in C2_BLIND_SAMPLE], list(C2_BLIND_CODES))
    assert ag2 == 91, (ag2, n2, kap2)
    c2_r2_cnt = collections.Counter(C2_BLIND_CODES)

    ALL2 = c2_by['כל התנ״ך']
    rows2 = [[LAB2[k_], ALL2[k_], c2_by['תורה'][k_], c2_by['נביאים ראשונים'][k_], c2_by['נביאים אחרונים'][k_], c2_by['כתובים'][k_]]
             for k_ in ('H', 'D', 'S', 'J', 'N')]

    tests.append({
        'id': 'c2', 'n': 2, 'group': 'names',
        'title': '“וה׳” means הוא ובית דינו',
        'verdict': 'Not a rule; a grammatical pairing with what just came before',
        'source': 'רש״י בראשית י״ט, כ״ד ושמות י״ב, כ״ט, על פי ר׳ אליעזר בבראשית רבה נ״א',
        'claim': 'Wherever Tanakh writes וה׳ with a vav, it means He and His court: a verdict reached in judgment.',
        'prediction': 'If the vav marks a judicial verdict, what follows וה׳ should be a blow or a judgment far more often than what follows ה׳ without the vav.',
        'method': 'All 100 places in Tanakh where a sacred name appears with a prefixed vav as וה׳, each read by hand and coded by what follows.',
        'headline': (f"Across all 100 places in Tanakh, {ALL2['H']} help, {ALL2['D']} strike, {ALL2['S']} are speech, {ALL2['J']} judge or repay and {ALL2['N']} are a state or neither. "
                     f"Strikes are {pct(ALL2['D'], len(items2))} (with judgments, {pct(ALL2['D'] + ALL2['J'], len(items2))}). "
                     f"Among all acts of ה׳ in Claim 1, {pct(ALL1[Yn]['D'], n_c(ALL1[Yn]))} harm ({pct(hard_c(ALL1[Yn]), n_c(ALL1[Yn]))} if saving by striking and judging are added), so וה׳ does not stand out in any part of Tanakh."),
        'table': {'cols': ['What follows וה׳', 'כל התנ״ך', 'תורה', 'נביאים ראשונים', 'נביאים אחרונים', 'כתובים'], 'rows': rows2, 'he': []},
        'notes': [
            'Rashi himself invokes the rule only at סדום and at מכת בכורות. Both are strikes, and other books add cases that read as verdicts: the stones at בית חורון, the counsel of אחיתפל overturned, the house of אחאב, and ירמיהו י״א, י״ז.',
            'The one scene where the text itself shows a court is מיכיהו’s vision (מלכים א׳ כ״ב, כ״ג and דברי הימים ב׳ י״ח, כ״ב): ה׳ seated with the host of heaven standing by, ending וה׳ דבר עליך רעה. There the vav does follow a judgment reached in council.',
            (f"Set part by part against Claim 1: ה׳ harms in {pct(TOR1[Yn]['D'], n_c(TOR1[Yn]))} of its acts in the Torah, {pct(FP1[Yn]['D'], n_c(FP1[Yn]))} in נביאים ראשונים, "
             f"{pct(LP1[Yn]['D'], n_c(LP1[Yn]))} in נביאים אחרונים and {pct(KET1[Yn]['D'], n_c(KET1[Yn]))} in כתובים; וה׳ strikes in "
             f"{pct(c2_by['תורה']['D'], n_c(c2_by['תורה']))}, {pct(c2_by['נביאים ראשונים']['D'], n_c(c2_by['נביאים ראשונים']))}, "
             f"{pct(c2_by['נביאים אחרונים']['D'], n_c(c2_by['נביאים אחרונים']))} and {pct(c2_by['כתובים']['D'], n_c(c2_by['כתובים']))}."),
            ('What the cases share is syntax: the vav pairs ה׳ with a prior actor or situation. In narrative, a person acts and ה׳ answers (משה stretches out his staff, וה׳ נתן קולות; לוט parts, וה׳ אמר אל אברם); '
             'in נביאים ראשונים the commonest sequel is עמו; in תהלים the vav marks the turn from trouble to rescue (זה עני קרא וה׳ שמע, דחה דחיתני לנפל וה׳ עזרני, כי אבי ואמי עזבוני וה׳ יאספני). That reading is mine, not Rashi’s.'),
            (f"As a check, a second reader coded all {n2} occurrences in shuffled order with the target name shown as ו▢, other divine names as ◇, and no book or reference. "
             f"We agreed on {ag2} ({pct(ag2, n2)}; kappa {kap2:.2f}). By the second reader’s codes {c2_r2_cnt['D']} strike, {c2_r2_cnt['J']} judge or repay, {c2_r2_cnt['H']} help, {c2_r2_cnt['S']} speak and {c2_r2_cnt['N']} are a state or neither, leaving the strike and judgment counts ({c2_r2_cnt['D']} and {c2_r2_cnt['J']}) unchanged."),
        ],
        'codes': LAB2,
        'items': items2,
    })

    # =========================================================================
    # CLAIM 3: Kuzari reason vs prophecy (all of Tanakh: 370 cases)
    # =========================================================================
    LAB3 = {
        'heard': 'had heard the name from Israel or a messenger',
        'witnessed': 'had witnessed His acts',
        'revelation': 'had a dream or vision',
        'none': 'no contact in the text',
    }

    def contact3(g):
        vi = g['vi']
        v = vs[vi]
        if old(vi):
            k = K11(vi)
            e = EXP3.get(k) or ('witnessed' if k[0] == 'E' else None)
            assert e, k
            return e
        sw = g['sw']
        ref = f"{v['b']}{v['c']}:{v['v']}"
        if sw == 'בלעם':
            return 'none' if ref == 'Num22:8' else 'revelation'
        if sw in ('פלשתים', 'סרני פלשתים'):
            return 'heard' if ref.startswith('1Sam4:') else 'witnessed'
        if sw == 'האלמנה הצרפית':
            return 'none' if ref == '1Kgs17:12' else 'witnessed'
        if sw == 'נעמן':
            return 'heard' if ref == '2Kgs5:11' else 'witnessed'
        if sw == 'דריוש':
            return 'witnessed' if ref == 'Dan6:27' else 'heard'
        assert sw in C3, (sw, ref)
        return C3[sw]

    items3 = []
    by3 = collections.OrderedDict()
    for gi, g in enumerate(gs):
        if g['s'] != 'C' and g['sc'] == 'U':
            cd = contact3(g)
            y = isY(g)
            items3.append({'g': gi, 'code': cd, 'note': 'says ה׳' if y else ''})
            key_ = (g['sw'], part_of(g['vi']))
            b_ = by3.setdefault(key_, collections.Counter())
            b_['y' if y else 'o'] += 1
            b_['e:' + cd] += 1
    assert len(items3) == 370, len(items3)

    rows3_parts = []
    SCOPES3 = (
        ('תורה', lambda v, vi: vi < NT),
        ('נביאים ראשונים', lambda v, vi: NT <= vi < NL),
        ('נביאים אחרונים', lambda v, vi: NL <= vi < NK),
        ('איוב (א׳–ב׳, prologue)', lambda v, vi: v['b'] == 'Job' and v['c'] <= 2),
        ('איוב (ג׳–ל״ז, dialogues)', lambda v, vi: v['b'] == 'Job' and v['c'] >= 3),
        ('דניאל, עזרא ודברי הימים', lambda v, vi: v['b'] in ('Dan', 'Ezra', '2Chr')),
        ('כל התנ״ך', lambda v, vi: True),
    )
    for label, filt in SCOPES3:
        sub = [it for it in items3 if filt(vs[gs[it['g']]['vi']], gs[it['g']]['vi'])]
        sy = sum(1 for it in sub if it['note'])
        so = len(sub) - sy
        nc = [it for it in sub if it['code'] == 'none']
        ncy = sum(1 for it in nc if it['note'])
        rows3_parts.append([label, len(sub), sy, so, f"{len(nc) - ncy} of {len(nc)}" if nc else '-'])

    rows3_spk = [[sw, prt, c_['y'], c_['o'], ', '.join(k_[2:] for k_ in c_ if k_.startswith('e:'))]
                 for (sw, prt), c_ in by3.items()]
    ny3 = sum(1 for i in items3 if i['note'])
    cex3 = [i for i in items3 if i['note'] and i['code'] == 'none']
    nn3 = [i for i in items3 if i['code'] == 'none' and not i['note']]
    nc_all3 = len(cex3) + len(nn3)
    job_dlg3 = [i for i in items3 if vs[gs[i['g']]['vi']]['b'] == 'Job' and vs[gs[i['g']]['vi']]['c'] >= 3]
    job_dlg_ok = sum(1 for i in job_dlg3 if not i['note'])
    pv3 = [i for i in items3 if NT <= gs[i['g']]['vi'] < NL]
    pvy3 = sum(1 for i in pv3 if i['note'])

    tests.append({
        'id': 'c3', 'n': 3, 'group': 'names',
        'title': 'אלהים is reached by reason, ה׳ by prophecy and testimony',
        'verdict': f"Holds across {len(nn3)} of {nc_all3} no-contact names ({pct(len(nn3), nc_all3)}); {len(cex3)} counterexamples",
        'source': 'כוזרי, מאמר רביעי (from memory, not rechecked today)',
        'claim': 'אלהים is a general term that any thinking person arrives at. ה׳ is a proper name, known only through direct experience or reliable report.',
        'prediction': 'No outsider should say ה׳ before hearing it from Israel or a divine messenger, or witnessing His acts. Outsiders with no such contact should say אלהים or אל.',
        'method': f"All {len(items3)} places across all thirty-nine books of Tanakh where someone outside Israel says a sacred name. For each I recorded what contact the text shows before that speaker speaks.",
        'headline': (f"Across all of Tanakh, outsiders say ה׳ {ny3} times and other names {len(items3) - ny3} times; {ny3 - len(cex3)} of the {ny3} uses of ה׳ follow hearing the name, witnessing His acts, or a vision. "
                     f"Among {nc_all3} occurrences with no prior contact in the text, {len(nn3)} ({pct(len(nn3), nc_all3)}) avoid ה׳, including {job_dlg_ok} of {len(job_dlg3)} in the dialogues of איוב. "
                     f"Six occurrences stand against the rule: בלעם at במדבר כ״ב, ח׳, the widow of צרפת at מלכים א׳ י״ז, י״ב, and איוב at א׳, כ״א (3 times) and י״ב, ט׳."),
        'tables': [
            {'title': 'By part of Tanakh', 'cols': ['Scope', 'Names', 'Says ה׳', 'Says another name', 'No contact: avoids ה׳'], 'rows': rows3_parts, 'he': [0]},
            {'title': 'By speaker', 'cols': ['Speaker', 'Where', 'Says ה׳', 'Says another name', 'Contact before speaking'], 'rows': rows3_spk, 'he': [0, 1]},
        ],
        'notes': [
            (f"In נביאים ראשונים outsiders say ה׳ more often than not ({frac(pvy3, len(pv3))}), and in דברי הימים ב׳ and עזרא א׳ they do as well (חורם, מלכת שבא, כורש), because they speak alongside Israel or quote royal decrees acknowledged to ה׳. "
             f"In יונה the rule plays out step by step: the captain has not heard the name and says אלהים (א׳, ו׳); the sailors hear יונה confess את ה׳ אלהי השמים (א׳, ט׳) and then pray to ה׳ (א׳, י״ד); נינוה hears a four-word warning that never names ה׳ and repents to אלהים (ג׳, ח׳–ט׳)."),
            (f"איוב is the strongest case for the Kuzari’s distinction outside the Torah: in {job_dlg_ok} of {len(job_dlg3)} divine names across the speeches (ג׳–ל״ז) איוב and his companions use אל, אלוה, שדי or אלהים, never ה׳; "
             f"the single exception is י״ב, ט׳ (כי יד ה׳ עשתה זאת), beside איוב’s three uses of ה׳ in the prologue (א׳, כ״א). Note also that treating איוב’s circle as outsiders follows בבא בתרא ט״ו ע״ב and is a judgment call."),
            'In דניאל and עזרא, Nebuchadnezzar, Darius, Balshazzar, Tattenai and Artaxerxes use Aramaic אלהא or עליון across dozens of names even after witnessing miracles; Pharaoh Necho likewise says אלהים (דברי הימים ב׳ ל״ה, כ״א), while only Cyrus’s Hebrew proclamation (עזרא א׳, ב׳–ג׳; דברי הימים ב׳ ל״ו, כ״ג) names ה׳ אלהי השמים.',
            'Seeing can still lead to אלהים and not to ה׳ (the חרטמים with אצבע אלהים; Nebuchadnezzar with אלהא עלאה), and the Torah/Prophets counterexamples can be answered from outside the text (בלעם is a seer; איוב knows God by tradition). Because contact is present for most speakers outside איוב, the test remains easiest to challenge in prologue/dialogue settings.',
        ],
        'codes': LAB3,
        'items': items3,
    })

    # =========================================================================
    # CLAIM 4: Outsiders and ה׳ across Tanakh + addressee rule (all of Tanakh: 348 cases)
    # =========================================================================
    isr4 = collections.defaultdict(lambda: [0, 0])
    for g in free:
        if g['sc'] == 'A':
            r = isr4[vs[g['vi']]['b']]
            r[1] += 1
            r[0] += isY(g)

    rows4_parts = []
    allp4 = []
    ally4 = 0
    alln4 = 0
    for pn in ('תורה', 'נביאים ראשונים', 'נביאים אחרונים', 'כתובים'):
        U = [g for g in free if g['sc'] == 'U' and part_of(g['vi']) == pn]
        y = sum(isY(g) for g in U)
        ps = [(isr4[vs[g['vi']]['b']][0] / isr4[vs[g['vi']]['b']][1]) if isr4[vs[g['vi']]['b']][1] else 0.5 for g in U]
        A_ = [g for g in free if g['sc'] == 'A' and part_of(g['vi']) == pn]
        ya = sum(isY(g) for g in A_)
        rows4_parts.append([pn, len(U), y, f'{sum(ps):.0f}', f'{round(100 * y / len(U))}%' if U else '', f'{round(100 * ya / len(A_))}%' if A_ else '', odds(tail(ps, y)) if U else ''])
        allp4 += ps
        ally4 += y
        alln4 += len(U)

    who4 = collections.defaultdict(lambda: [0, 0])
    for g in free:
        if g['sc'] == 'U':
            r = who4[g['sw']]
            r[1] += 1
            r[0] += isY(g)
    top4 = sorted(who4.items(), key=lambda x: -x[1][0])[:10]

    items4 = []
    cnt4 = collections.defaultdict(lambda: [0, 0])
    missing4 = set()
    TAB4 = OA.table()
    for gi, g in enumerate(gs):
        if g['sc'] != 'U' or g['s'] != 'K' or g.get('sl'):
            continue
        v = vs[g['vi']]
        b = v['b']
        cd = 'J' if (b == 'Job' and g['sw'] != 'השטן') else (OA.BY_VERSE.get((b, v['c'], v['v'])) or TAB4.get((g['sw'], b, v['c'])))
        if not cd:
            missing4.add((g['sw'], b, v['c']))
            continue
        cnt4[cd][1] += 1
        cnt4[cd][0] += isY(g)
        items4.append({'g': gi, 'code': cd, 'note': g['sw']})
    assert not missing4 and len(items4) == 348, (missing4, len(items4))

    LAB4 = {
        'I': 'To an Israelite, or to Israel',
        'O': 'To other outsiders',
        'G': 'To God',
        'P': 'An oracle, a public decree, or to oneself',
        'J': 'איוב and his companions, among themselves',
    }
    rows4_addr = [[LAB4[k], cnt4[k][1], cnt4[k][0], f'{round(100 * cnt4[k][0] / cnt4[k][1])}%' if cnt4[k][1] else ''] for k in ('I', 'O', 'G', 'P', 'J')]
    a4, b4 = cnt4['I']
    c4, d4 = cnt4['O']
    hyper4 = lambda k, K_, n, N_: math.comb(K_, k) * math.comb(N_ - K_, n - k) / math.comb(N_, n)
    pf4 = sum(hyper4(k, a4 + c4, b4, b4 + d4) for k in range(a4, min(a4 + c4, b4) + 1))
    oj4 = cnt4['O'][1] + cnt4['J'][1]
    ojy4 = cnt4['O'][0] + cnt4['J'][0]
    lp4 = rows4_parts[2]

    tests.append({
        'id': 'c4', 'n': 4, 'group': 'names',
        'title': 'Outsiders say ה׳ less than Israel, and chiefly when addressing Israel',
        'verdict': 'Holds as a tendency, and the addressee rule holds modestly',
        'source': 'A pattern seen in this study; compare שמות ה׳, ב׳: “לא ידעתי את ה׳”',
        'claim': 'ה׳ is the name of the relationship with Israel, so outsiders use it less than Israelites do; when they do name ה׳, it is chiefly when speaking to Israelites about their God rather than among themselves.',
        'prediction': 'In every part of Tanakh outsiders should say ה׳ clearly less often than Israelites in the same books, and their share of ה׳ should be clearly higher when addressing an Israelite than when speaking to other outsiders.',
        'method': ('Every sacred name in speech across Tanakh, outside the fixed formulas (348 outsider names). '
                   'First, each outsider occurrence is compared against the rate at which Israelites say ה׳ in the same book. '
                   'Second, every outsider occurrence was coded by hand for whom the speaker is addressing, one speaker and chapter at a time. '
                   'איוב and his companions have their own row because classing them as outsiders is a judgment call; the addressee odds compare the first two rows only.'),
        'headline': (f"Outsiders say ה׳ less often than Israel in every part of Tanakh: {ally4} of {alln4} names, where Israel’s book-by-book rate predicts {sum(allp4):.0f} ({odds(tail(allp4, ally4))}). "
                     f"Yet outside כתובים ({rows4_parts[3][4]}) they still say it more often than not ({rows4_parts[0][4]} in the Torah, {rows4_parts[1][4]} and {rows4_parts[2][4]} in the Prophets; weakest gap in נביאים אחרונים, {lp4[2]} of {lp4[1]} vs {lp4[3]} expected, {lp4[6]}). "
                     f"Whom they address explains part of why: speaking to an Israelite they say ה׳ in {a4} of {b4} ({round(100 * a4 / b4)}%), against {c4} of {d4} ({round(100 * c4 / d4)}%) to other outsiders ({odds(pf4)}; "
                     f"or {ojy4} of {oj4}, {round(100 * ojy4 / oj4)}%, if איוב’s circle is included)."),
        'tables': [
            {'title': 'Outsiders against Israel, by part of Tanakh', 'cols': ['Part', 'Outsiders’ names', 'ה׳', 'Expected at Israel’s rate', 'Outsiders', 'Israel', 'Odds of so few'], 'rows': rows4_parts, 'he': [0]},
            {'title': 'By whom the outsider is addressing', 'cols': ['The outsider is speaking', 'Names', 'ה׳', 'Share ה׳'], 'rows': rows4_addr, 'he': []},
        ],
        'notes': [
            'The outsiders who say ה׳ most: ' + ' · '.join(f'{k} {v[0]} of {v[1]}' for k, v in top4 if v[0]) + '.',
            'The cases against the addressee rule are worth reading (filter by “To other outsiders” below): לוט to his sons-in-law, the servants of פרעה, מצרים at the sea and the פלשתים asking what to do with ארון ה׳.',
            (f"בלעם is the hard case. He and בלק account for {sum(1 for i in items4 if i['code'] == 'O' and i['note'] in ('בלעם', 'בלק') and isY(gs[i['g']]))} of the {c4} times ה׳ is said between outsiders; "
             f"the Torah has ה׳ speak to בלעם directly, so he is no ordinary outsider."),
        ],
        'codes': LAB4,
        'items': items4,
    })

    # =========================================================================
    # CLAIM 5: אל שדי: Rashi against Ramban (all of Tanakh: 48 cases)
    # =========================================================================
    LAB5 = {
        'promise': 'beside an unfulfilled promise',
        'vision': 'prophetic vision or heavenly voice',
        'blow': 'blow, ruin or bitter providence',
        'providence': 'blessing, shelter, justice or plea',
    }
    items5 = []
    rows5_nonjob = []
    for gi, g in enumerate(gs):
        if g['s'] != 'C' and g['cat'] in ('EL_SHADDAI', 'SHADDAI'):
            v = vs[g['vi']]
            ref = f"{v['b']}{v['c']}:{v['v']}"
            if v['b'] == 'Job':
                cd = 'blow' if ref in JOB_BLOW5 else 'providence'
                items5.append({'g': gi, 'code': cd, 'note': g['sw']})
            else:
                s = SH5_NONJOB[ref]
                items5.append({'g': gi, 'code': s[4], 'note': s[0]})
                rows5_nonjob.append([f"{BKH[v['b']]} {heb(v['c'])}, {heb(v['v'])}", 'אל שדי' if g['cat'] == 'EL_SHADDAI' else 'שדי', s[0], s[1], s[2], s[3]])
    assert len(items5) == 48, len(items5)

    GROUPS5 = (
        ('בראשית ושמות ו׳, ג׳', lambda g, v: old(g['vi']), '5 promises to the Avot, 2 blessings'),
        ('במדבר כ״ד (בלעם)', lambda g, v: v['b'] == 'Num', 'prophetic vision (מחזה שדי)'),
        ('יהושע עד מלכים ב׳', lambda g, v: NT <= g['vi'] < NL, 'absent from all 4,318 pesukim'),
        ('ישעיהו ויואל', lambda g, v: v['b'] in ('Isa', 'Joel'), 'destruction (כשד משדי יבוא)'),
        ('יחזקאל', lambda g, v: v['b'] == 'Ezek', 'sound of the כרובים (once as אל שדי)'),
        ('תהלים', lambda g, v: v['b'] == 'Ps', 'shelter and victory'),
        ('רות', lambda g, v: v['b'] == 'Ruth', 'Naomi: המר שדי לי מאד'),
        ('איוב', lambda g, v: v['b'] == 'Job', 'debates of suffering and justice (31 times)'),
        ('כל התנ״ך', lambda g, v: True, 'אל שדי fades after the Avot; שדי turns poetic'),
    )
    rows5_books = []
    for label, filt, how_txt in GROUPS5:
        sub = [i for i in items5 if filt(gs[i['g']], vs[gs[i['g']]['vi']])]
        esd = sum(1 for i in sub if gs[i['g']]['cat'] == 'EL_SHADDAI')
        sd = sum(1 for i in sub if gs[i['g']]['cat'] == 'SHADDAI')
        prom = sum(1 for i in sub if i['code'] == 'promise')
        rows5_books.append([label, esd, sd, prom, len(sub), how_txt])

    nprom5 = sum(1 for i in items5 if i['code'] == 'promise')
    nesd5 = sum(1 for i in items5 if gs[i['g']]['cat'] == 'EL_SHADDAI')
    nsd5 = len(items5) - nesd5
    njob5 = sum(1 for i in items5 if vs[gs[i['g']]['vi']]['b'] == 'Job')

    tests.append({
        'id': 'c5', 'n': 5, 'group': 'names',
        'title': 'אל שדי: Rashi against Ramban',
        'verdict': 'אל שדי ends with the Avot; שדי becomes a poetic name across Tanakh',
        'source': 'רש״י ורמב״ן שמות ו׳, ג׳; רמב״ן בראשית י״ז, א׳',
        'claim': 'Rashi: אל שדי is the name under which promises were made and not yet kept. Ramban: it is the name of hidden miracles, providence that works inside nature.',
        'prediction': 'Rashi: every use should sit beside an unfulfilled promise. Ramban: no use should involve an open break in nature.',
        'method': 'All 48 sacred uses of אל שדי (7) and שדי alone (41) across all thirty-nine books of Tanakh, classified by promise, vision, affliction, or providence.',
        'headline': (f"All {nesd5} occurrences of the compound אל שדי sit in בראשית, שמות ו׳, ג׳ and one echo in יחזקאל י׳, ה׳; "
                     f"all {nprom5} uses tied to an unfulfilled promise occur before שמות ו׳, ג׳ (5 of 7 there, 0 of 41 after it). "
                     f"After בלעם the name disappears across all 4,318 pesukim of יהושע through מלכים ב׳, then returns 39 times in poetry and prophecy as plain שדי ({njob5} in איוב)."),
        'tables': [
            {'title': 'Across all thirty-nine books', 'cols': ['Books', 'אל שדי', 'שדי alone', 'Promise (Rashi)', 'Within nature (Ramban)', 'How it is used'], 'rows': rows5_books, 'he': [0]},
            {'title': 'Every occurrence outside איוב', 'cols': ['Where', 'Form', 'Who to whom', 'What the line holds', 'A promise? (Rashi)', 'Within nature? (Ramban)'], 'rows': rows5_nonjob, 'he': [0, 1, 2, 3]},
        ],
        'notes': [
            'The Torah and נביאים ראשונים fit שמות ו׳, ג׳ taken plainly: אל שדי is the name of the age of the Avot, and prose history after בלעם leaves it behind (0 occurrences from יהושע through מלכים ב׳, דניאל, עזרא, נחמיה and דברי הימים).',
            'In the poetic and prophetic books plain שדי flips both halves of Rashi’s rule: there are no covenant promises left in it, and in ישעיהו י״ג, יואל א׳, רות א׳ and איוב it repeatedly names affliction and wordplay on שד (כשד משדי יבוא; המר שדי לי).',
            'Ramban’s reading fits the human prayers and איוב debates, though even there שדי appears alongside prophetic visions in בלעם and יחזקאל (including the lone post-Torah אל שדי in יחזקאל י׳, ה׳).',
        ],
        'codes': LAB5,
        'items': items5,
    })

    # =========================================================================
    # CLAIM 6: Anger belongs to ה׳; אלהים only repays in kind (all of Tanakh: 194 cases)
    # =========================================================================
    byv = collections.defaultdict(list)
    for gi, g in enumerate(gs):
        byv[g['vi']].append(gi)

    ANG_N_EARLY = {'639': 'אף', '2534': 'חמה', '7068': 'קנאה', '2740': 'חרון', '5678': 'עברה', '7110': 'קצף', '3708': 'כעס'}
    ANG_N_LATE = dict(ANG_N_EARLY, **{'2195': 'זעם'})
    ANG_V = {'7107': 'קצף', '599': 'התאנף', '3707': 'הכעיס', '7065': 'קנא', '2194': 'זעם'}
    FAV_N = {'160': 'אהבה', '2617': 'חסד', '7356': 'רחמים'}
    FAV_V = {'157': 'אהב', '5162': 'נחם', '2654': 'חפץ', '7521': 'רצה', '2550': 'חמל', '7355': 'רחם', '2603': 'חנן', '2836': 'חשק'}
    NOTGOD6 = {'1K19:10', '1K19:14', 'N25:13', 'D3:23', '1K8:59', 'Jdg5:31', '1S1:5', 'G33:10', 'Jdg13:23', '1S2:25'}
    GODLOVES6 = {'D23:6', '2S12:24'}

    items6 = []
    seen6 = set()
    for vi, v in enumerate(vs):
        W = v['w']
        starts = {gs[gi]['i']: gi for gi in byv[vi]}
        if vi < NL:
            k = K11(vi)
            for i, w in enumerate(W):
                b = base(w['l'])
                for kind, NN, VV in (('anger', ANG_N_EARLY, ANG_V), ('fav', FAV_N, FAV_V)):
                    gi = None
                    word = None
                    if b in NN and (i + 1) in starts:
                        gi = starts[i + 1]
                        word = NN[b]
                    elif b in VV:
                        word = VV[b]
                        for j in (i + 1, i + 2):
                            if j in starts:
                                gi = starts[j]
                                break
                        if gi is None:
                            for g2 in byv[vi]:
                                if gs[g2]['i'] + gs[g2]['n'] == i:
                                    gi = g2
                    if gi is None or (gi, kind) in seen6:
                        continue
                    g = gs[gi]
                    if g['s'] == 'C' or not (isY(g) or isE(g)):
                        continue
                    seen6.add((gi, kind))
                    if k in NOTGOD6:
                        code = 'X'
                    elif kind == 'anger':
                        code = 'anger'
                    elif word == 'נחם':
                        code = 'regret'
                    elif word in ('חשק', 'אהבה') or (word == 'אהב' and k in GODLOVES6):
                        code = 'love'
                    elif word == 'אהב':
                        code = 'X'
                    elif word == 'חפץ' and k != 'N14:8':
                        code = 'X'
                    else:
                        code = 'grace'
                    items6.append({'g': gi, 'code': code, 'note': word})
        else:
            for i, w in enumerate(W):
                b = base(w['l'])
                for kind, NN, VV in (('anger', ANG_N_LATE, ANG_V), ('fav', FAV_N, FAV_V)):
                    gi = None
                    word = None
                    subj = True
                    if b in NN and (i + 1) in starts and w['p'].endswith('c'):
                        gi = starts[i + 1]
                        word = NN[b]
                    elif b in VV:
                        word = VV[b]
                        third = '3ms' in w['p'] or w['p'].endswith('msa')
                        if (i + 1) in starts:
                            gi = starts[i + 1]
                            subj = third
                        else:
                            for g2 in byv[vi]:
                                if gs[g2]['i'] + gs[g2]['n'] == i:
                                    gi = g2
                                    subj = third
                        if gi is None and (i + 2) in starts and word == 'הכעיס':
                            gi = starts[i + 2]
                    if gi is None or (gi, kind) in seen6:
                        continue
                    g = gs[gi]
                    if g['s'] == 'C' or not (isY(g) or isE(g)):
                        continue
                    seen6.add((gi, kind))
                    if not subj:
                        code = 'X'
                    elif kind == 'anger':
                        code = 'anger'
                    elif word == 'נחם':
                        code = 'regret' if w['p'][1:2] in ('N', 't') else 'grace'
                    elif word in ('חשק', 'אהבה', 'אהב'):
                        code = 'love'
                    else:
                        code = 'grace'
                    items6.append({'g': gi, 'code': code, 'note': word})
    assert len(items6) == 194, len(items6)

    rows6 = []
    stat6 = {}
    FEEL_ROWS = (
        ('anger', 'Anger: אף, חמה, קנאה, קצף, זעם, התאנף, הכעיס'),
        ('regret', 'Regret or relenting: נחם'),
        ('love', 'Love and desire: אהב, חשק'),
        ('grace', 'Grace, favour or comfort: חנן, חסד, רחם, רצה, חפץ, נחם'),
    )
    for code, lab in FEEL_ROWS:
        all_its = [i for i in items6 if i['code'] == code]
        early_its = [i for i in all_its if gs[i['g']]['vi'] < NL]
        late_its = [i for i in all_its if gs[i['g']]['vi'] >= NL]
        row = [lab]
        for tag, sub in (('all', all_its), ('early', early_its), ('late', late_its)):
            ps = [local_e_rate(gs[i['g']]) for i in sub]
            nE = sum(1 for i in sub if isE(gs[i['g']]))
            nY = len(sub) - nE
            stat6[(code, tag)] = (nY, nE, sum(ps), tail(ps, nE))
            row += [nY, nE, f'{sum(ps):.1f}']
        rows6.append(row)

    j_all = [i for i in items1 if i['code'] == 'J' and (isY(gs[i['g']]) or isE(gs[i['g']]))]
    j_early = [i for i in j_all if gs[i['g']]['vi'] < NL]
    j_late = [i for i in j_all if gs[i['g']]['vi'] >= NL]
    jrow = ['Repays in kind (the acts coded “judges” in Claim 1)']
    jstat = {}
    for tag, sub in (('all', j_all), ('early', j_early), ('late', j_late)):
        ps = [local_e_rate(gs[i['g']]) for i in sub]
        nE = sum(1 for i in sub if isE(gs[i['g']]))
        nY = len(sub) - nE
        jstat[tag] = (nY, nE, sum(ps))
        jrow += [nY, nE, f'{sum(ps):.1f}']
    rows6.append(jrow)

    aY_all, aE_all, aexp_all, ap_all = stat6[('anger', 'all')]
    aY_e, aE_e, aexp_e, ap_e = stat6[('anger', 'early')]
    aY_l, aE_l, aexp_l, _ = stat6[('anger', 'late')]
    angE_refs = [f"{BKH[vs[gs[i['g']]['vi']]['b']]} {heb(vs[gs[i['g']]['vi']]['c'])}, {heb(vs[gs[i['g']]['vi']]['v'])}"
                 for i in items6 if i['code'] == 'anger' and isE(gs[i['g']])]
    nX_early = sum(1 for i in items6 if i['code'] == 'X' and gs[i['g']]['vi'] < NL)
    nX_late = sum(1 for i in items6 if i['code'] == 'X' and gs[i['g']]['vi'] >= NL)

    tests.append({
        'id': 'c6', 'n': 6, 'group': 'names',
        'title': 'Anger belongs to ה׳; אלהים only repays in kind',
        'verdict': 'Anger leans to ה׳ across Tanakh (borderline); repayment does not lean to אלהים',
        'source': 'A reading proposed in this study, not a classical source',
        'claim': 'Only someone in a relationship gets angry. אלהים sustains, and where He judges it is consequence, measure for measure.',
        'prediction': 'Words for divine anger should attach to ה׳ and almost never to אלהים, by more than the local mix of names would give. Repayment in kind should lean toward אלהים. Either could fail.',
        'method': (f"A direct scan of all thirty-nine books: a feeling-noun in construct right before a sacred name (אף ה׳), or a feeling-verb with the name beside it. "
                   f"In the Torah and נביאים ראשונים I set aside by hand the {nX_early} hits where the feeling is a person’s (ואהבת את ה׳, קנא קנאתי לה׳); "
                   f"in נביאים אחרונים and כתובים a grammatical rule sets aside {nX_late} non-3ms verb hits (“אהבי ה׳”). "
                   f"Only אלהים standing alone is counted against ה׳ (forms such as אלהינו are left out of both columns). "
                   f"“Expected” is how many would be אלהים if each case followed the mix of names in its own book and voice."),
        'headline': (f"Across all of Tanakh, divine anger stands with ה׳ in {aY_all} of {aY_all + aE_all} places ({aY_e} of {aY_e + aE_e} in the Torah and נביאים ראשונים; {aY_l} of {aY_l + aE_l} in נביאים אחרונים and כתובים). "
                     f"The {aE_all} with אלהים are {', '.join(angE_refs)}. By the local mix of names {aexp_all:.1f} would have been אלהים, so the odds of {aE_all} or fewer by chance are {odds(ap_all)}: suggestive, not settled. "
                     f"Repayment in kind does not lean toward אלהים: {jstat['all'][1]} of {jstat['all'][0] + jstat['all'][1]} across Tanakh, where {jstat['all'][2]:.1f} were expected. "
                     f"The first half of the reading survives as a tendency; the second half was an over-reading of one chapter, the story of אבימלך."),
        'table': {
            'cols': ['God’s feeling or act', 'כל התנ״ך: ה׳', 'אלהים', 'expected', 'תורה ונביאים ראשונים: ה׳', 'אלהים', 'expected', 'נביאים אחרונים וכתובים: ה׳', 'אלהים', 'expected'],
            'rows': rows6, 'he': [],
        },
        'notes': [
            (f"Love and desire stand with ה׳ every time ({stat6[('love', 'all')][0]} of {stat6[('love', 'all')][0]}), and regret or relenting in {stat6[('regret', 'all')][0]} of {stat6[('regret', 'all')][0] + stat6[('regret', 'all')][1]}, "
             f"though only {stat6[('love', 'all')][2] + stat6[('regret', 'all')][2]:.1f} אלהים were expected in the two together."),
            (f"Grace, favour and comfort take אלהים freely: {stat6[('grace', 'all')][1]} of {stat6[('grace', 'all')][0] + stat6[('grace', 'all')][1]} across Tanakh, matching the {stat6[('grace', 'all')][2]:.1f} expected from the local mix "
             f"(three of the early four are in בראשית, said by יעקב to עשו and by יוסף, still unrecognised, to בנימין)."),
            'The expected column matters. Anger words cluster in דברים, מלכים and the Latter Prophets, where אלהים alone is rare in any case. Against a flat Tanakh-wide rate the result would look much stronger than it is.',
        ],
        'codes': {
            'anger': 'God’s anger',
            'regret': 'God regrets or relents',
            'love': 'God loves or desires',
            'grace': 'God shows grace, favour or comfort',
            'X': 'a person’s feeling, set aside',
        },
        'items': items6,
    })

    # =========================================================================
    # CLAIM 7: God’s “I” says אלהים more than the prophet does (נביאים אחרונים)
    # =========================================================================
    LP_free = [g for g in free if NL <= g['vi'] < NK]

    def cov_formula(g):
        W = vs[g['vi']]['w']
        t = W[g['i']]['t']
        return ((g['cat'] == 'ELOHIM' and W[g['i']].get('pre', '') == 'l') or
                (g['cat'] == 'ELOHIM' and t.replace('ֵ', '').startswith('ל') and any(base(w['l']) == '1961' for w in W)))

    def row7(name, sel):
        y = sum(isY(g) for g in sel)
        e = [g for g in sel if g['cat'] == 'ELOHIM']
        f = [g for g in e if cov_formula(g)]
        sh = lambda a, b: f'{round(100 * a / (a + b))}%' if a + b else ''
        return [name, len(sel), y, len(e), sh(len(e), y), len(f), len(e) - len(f), sh(len(e) - len(f), y)], (y, len(e), len(f))

    P7 = [g for g in LP_free if g['sc'] == 'P']
    A7 = [g for g in LP_free if g['sc'] == 'A' and g['sw'] == prophet.get(vs[g['vi']]['b'])]
    rp7, (py7, pe7, pf7) = row7('God’s “I” (נביא בשם ה׳)', P7)
    ra7, (ay7, ae7, af7) = row7('The prophet’s own voice', A7)
    gap0 = pe7 / (pe7 + py7) - ae7 / (ae7 + ay7)
    gap1 = (pe7 - pf7) / (pe7 - pf7 + py7) - (ae7 - af7) / (ae7 - af7 + ay7)

    tests.append({
        'id': 'c7', 'n': 7, 'group': 'names',
        'title': 'God’s “I” says אלהים more than the prophet does',
        'verdict': ('Explained by the covenant formula' if gap1 < gap0 / 3 else
                    'Half explained by the covenant formula' if gap1 < gap0 * 0.75 else
                    'Not explained by the covenant formula'),
        'source': 'A pattern seen in this study',
        'claim': 'In נביאים אחרונים God, speaking as “I”, uses אלהים more often than the prophet does in his own voice. The suggestion: the extra אלהים is one sentence, “והייתי להם לאלהים”, where אלהים names the role He takes in the covenant.',
        'prediction': 'Take away the names that stand in “להיות ל… לאלהים”. If the formula is the reason, the share of אלהים in God’s “I” should fall to about the prophet’s share. If the gap stays, the reason lies elsewhere.',
        'method': 'נביאים אחרונים, sacred names outside the fixed formulas, by voice as read by hand. The share is אלהים out of ה׳ and אלהים together. The covenant formula is found by rule: אלהים with ל־ in a pasuk that has the verb היה.',
        'headline': f"God’s “I”: אלהים is {rp7[4]} with the formula and {rp7[7]} without it. The prophet’s own voice: {ra7[4]} and {ra7[7]}. The formula accounts for {pf7} of the {pe7} in God’s “I”.",
        'table': {'cols': ['Voice', 'Names', 'ה׳', 'אלהים', 'Share אלהים', 'In the covenant formula', 'אלהים otherwise', 'Share without the formula'], 'rows': [rp7, ra7], 'he': []},
        'notes': ['The voice labels come from my hand reading of each name with a few words of context; a blind second reading of a random 150 names agreed on 136 (91%), reported in the method panel.'],
        'codes': {},
        'items': [],
    })

    # =========================================================================
    # CLAIM 8: Two endings: בראשית vs מלכים, and how the late books follow them
    # =========================================================================
    inrev = set()
    named = []
    for r in revs:
        for vi in range(r[3], r[4] + 1):
            inrev.add(vi)
        if r[2] not in ('', 'אין נמען', 'ביד עבדיו הנביאים'):
            named.append(r[3])

    BL8_EARLY = [
        ('בראשית א׳–י״א', ('Gen',), 1, 11), ('בראשית י״ב–כ״ה', ('Gen',), 12, 25),
        ('בראשית כ״ו–ל״ו', ('Gen',), 26, 36), ('בראשית ל״ז–נ׳', ('Gen',), 37, 50),
        ('שמות', ('Exod',), 1, 99), ('ויקרא', ('Lev',), 1, 99), ('במדבר', ('Num',), 1, 99), ('דברים', ('Deut',), 1, 99),
        ('יהושע', ('Josh',), 1, 99), ('שופטים', ('Judg',), 1, 99), ('שמואל א׳', ('1Sam',), 1, 99), ('שמואל ב׳', ('2Sam',), 1, 99),
        ('מלכים א׳ א׳–י״א', ('1Kgs',), 1, 11), ('מלכים א׳ י״ב–כ״ב', ('1Kgs',), 12, 22),
        ('מלכים ב׳ א׳–י״ג', ('2Kgs',), 1, 13), ('מלכים ב׳ י״ד–כ׳', ('2Kgs',), 14, 20), ('מלכים ב׳ כ״א–כ״ה', ('2Kgs',), 21, 25),
    ]
    BL8_LATE = [
        ('ישעיהו', ('Isa',), 1, 99),
        ('ירמיהו', ('Jer',), 1, 99),
        ('יחזקאל', ('Ezek',), 1, 99),
        ('תרי עשר עד צפניה', ('Hos', 'Joel', 'Amos', 'Obad', 'Jonah', 'Mic', 'Nah', 'Hab', 'Zeph'), 1, 99),
        ('חגי, זכריה, מלאכי', ('Hag', 'Zech', 'Mal'), 1, 99),
        ('תהלים', ('Ps',), 1, 999),
        ('משלי', ('Prov',), 1, 99),
        ('איוב', ('Job',), 1, 99),
        ('רות', ('Ruth',), 1, 99),
        ('איכה', ('Lam',), 1, 99),
        ('שיר השירים, קהלת', ('Song', 'Eccl'), 1, 99),
        ('אסתר', ('Esth',), 1, 99),
        ('דניאל א׳–ו׳', ('Dan',), 1, 6),
        ('דניאל ז׳–י״ב', ('Dan',), 7, 12),
        ('עזרא', ('Ezra',), 1, 99),
        ('נחמיה', ('Neh',), 1, 99),
        ('דברי הימים א׳', ('1Chr',), 1, 99),
        ('דברי הימים ב׳ א׳–ל״ב', ('2Chr',), 1, 32),
        ('דברי הימים ב׳ ל״ג–ל״ו', ('2Chr',), 33, 36),
    ]

    def build_rows8(blocks):
        rows_ = []
        rb_ = {}
        for name, bks, c1, c2 in blocks:
            vis = {vi for vi in range(len(vs)) if vs[vi]['b'] in bks and c1 <= vs[vi]['c'] <= c2}
            n = len(vis)
            gg = [g for g in gs if g['vi'] in vis and g['s'] != 'C']
            nY = sum(1 for g in gg if isY(g) and g['sc'] == 'N')
            nYs = sum(1 for g in gg if isY(g) and g['sc'] == 'N' and g['r'] == 's')
            pY = sum(1 for g in gg if isY(g) and g['sc'] in ('A', 'U', 'K'))
            pE = sum(1 for g in gg if isE(g) and g['sc'] in ('A', 'U', 'K'))
            ad = sum(1 for vi in vis if vi in inrev)
            nm = sum(1 for a_ in named if a_ in vis)
            rb_[name] = (n, nY, nYs, pY, pE, ad, nm)
            rows_.append([name, n, f"{100 * nY / n:.1f}", f"{100 * nYs / n:.1f}", f"{pY} : {pE}", f"{100 * ad / n:.1f}", nm])
        return rows_, rb_

    rows8_early, Rb8 = build_rows8(BL8_EARLY)
    rows8_late, Rb8L = build_rows8(BL8_LATE)
    assert sum(r[1] for r in rows8_early) + sum(r[1] for r in rows8_late) == len(vs)

    gy, gk = Rb8['בראשית ל״ז–נ׳'], Rb8['מלכים ב׳ כ״א–כ״ה']
    ga, gj = Rb8['בראשית י״ב–כ״ה'], Rb8['בראשית כ״ו–ל״ו']
    ke, k1 = Rb8['מלכים א׳ י״ב–כ״ב'], Rb8['מלכים ב׳ א׳–י״ג']
    ch_end = Rb8L['דברי הימים ב׳ ל״ג–ל״ו']
    dan_court = Rb8L['דניאל א׳–ו׳']
    est_b = Rb8L['אסתר']
    ezr_b, neh_b = Rb8L['עזרא'], Rb8L['נחמיה']
    hag_b = Rb8L['חגי, זכריה, מלאכי']

    tests.append({
        'id': 'c8', 'n': 8, 'group': 'names',
        'title': 'Two endings: the name recedes in בראשית, the voice in מלכים',
        'verdict': 'Mostly holds across Tanakh; exile narratives split cleanly along the same two poles',
        'source': 'A reading proposed in this study, not a classical source',
        'claim': 'Before מצרים the name itself fades from the story. Before בבל the name stays and it is the voice that goes.',
        'prediction': 'In the last block of בראשית the rate of ה׳ should be the lowest in the book. In the last block of מלכים the rate of ה׳ should not fall, and divine address should be at its lowest. Across the later books, prose set before the return should follow one of these two endings.',
        'method': 'All thirty-nine books of Tanakh across two tables: the Torah and נביאים ראשונים (with בראשית and מלכים cut into blocks), followed by נביאים אחרונים and כתובים. Columns: narrator ה׳ per 100 pesukim; ה׳ acting as verb subject in narration; human speech (ה׳ against אלהים alone); pesukim inside a divine address per 100; and addresses with a named recipient.',
        'headline': (f"The name in בראשית: holds for people’s speech ({ga[3]} : {ga[4]} to {gj[3]} : {gj[4]} to {gy[3]} : {gy[4]}), while the narrator drops it from כ״ו. "
                     f"In מלכים ב׳ כ״א–כ״ה narrator ה׳ rises to {100 * gk[1] / gk[0]:.1f}/100 with zero named addresses, and דברי הימים ב׳ ל״ג–ל״ו reaches {100 * ch_end[1] / ch_end[0]:.1f}/100 with zero addresses. "
                     f"In the exile narratives of אסתר and דניאל א׳–ו׳ both narrator ה׳ ({est_b[1]}, {dan_court[1]}) and direct address disappear; עזרא ({100 * ezr_b[1] / ezr_b[0]:.1f}/100) and נחמיה ({100 * neh_b[1] / neh_b[0]:.1f}/100) restore the name without named revelations, while חגי, זכריה and מלאכי keep direct prophetic address alive ({100 * hag_b[5] / hag_b[0]:.1f} addr/100, {hag_b[6]} named)."),
        'tables': [
            {'title': 'Torah and נביאים ראשונים: from בראשית to מלכים ב׳', 'cols': ['Block', 'Pesukim', 'Narrator: ה׳ /100', 'ה׳ acting /100', 'People: ה׳ : אלהים', 'Address /100', 'To a named person'], 'rows': rows8_early, 'he': [0]},
            {'title': 'נביאים אחרונים and כתובים: prophecy, foreign courts, return, and דברי הימים', 'cols': ['Books or block', 'Pesukim', 'Narrator: ה׳ /100', 'ה׳ acting /100', 'People: ה׳ : אלהים', 'Address /100', 'To a named person'], 'rows': rows8_late, 'he': [0]},
        ],
        'notes': [
            'The two pre-exilic endings repeat across the rest of כתובים: דברי הימים ב׳ ל״ג–ל״ו intensifies מלכים (48.1 narrator uses per 100 pesukim and zero prophetic addresses to kings), whereas דניאל א׳–ו׳ and אסתר echo יוסף in מצרים with zero Hebrew divine names from narrator or speakers.',
            f"Within מלכים, the thinning of direct revelation starts after אליהו (from {100 * ke[5] / ke[0]:.1f} pesukim of address per 100 to {100 * k1[5] / k1[0]:.1f}); at the end of מלכים only two unaddressed decrees remain (כ״א, י׳ and כ״ג, כ״ז), so the prediction fails on raw address pesukim and holds only on named recipients.",
            'ויקרא and דברים look silent in the address column only because each is nearly one long speech, which the התגלויות list enters once.',
        ],
        'codes': {},
        'items': [],
    })

    # =========================================================================
    # CLAIM 9: Does the name thin out in the late books? (all of Tanakh)
    # =========================================================================
    GROUPS9 = [
        ('תורה', ('Gen', 'Exod', 'Lev', 'Num', 'Deut')),
        ('יהושע עד מלכים', ('Josh', 'Judg', '1Sam', '2Sam', '1Kgs', '2Kgs')),
        ('ישעיהו, ירמיהו, יחזקאל', ('Isa', 'Jer', 'Ezek')),
        ('תרי עשר עד צפניה', ('Hos', 'Joel', 'Amos', 'Obad', 'Jonah', 'Mic', 'Nah', 'Hab', 'Zeph')),
        ('חגי, זכריה, מלאכי', ('Hag', 'Zech', 'Mal')),
        ('תהלים', ('Ps',)), ('משלי', ('Prov',)), ('איוב', ('Job',)), ('רות, איכה', ('Ruth', 'Lam')),
        ('שיר השירים, קהלת, אסתר', ('Song', 'Eccl', 'Esth')),
        ('דניאל', ('Dan',)), ('עזרא, נחמיה', ('Ezra', 'Neh')), ('דברי הימים', ('1Chr', '2Chr')),
    ]
    LATE9 = ('חגי, זכריה, מלאכי', 'שיר השירים, קהלת, אסתר', 'דניאל', 'עזרא, נחמיה', 'דברי הימים')
    rows9 = []
    late9 = [0, 0]
    early9 = [0, 0]
    for name, bks in GROUPS9:
        nv = sum(1 for v in vs if v['b'] in bks)
        G_ = [g for g in gs if vs[g['vi']]['b'] in bks and g['s'] == 'K']
        y = sum(isY(g) for g in G_)
        fy = sum(1 for g in G_ if isY(g) and not g.get('sl'))
        rows9.append([name + (' *' if name in LATE9 else ''), nv, len(G_), f'{100 * len(G_) / nv:.0f}', f'{round(100 * y / len(G_))}%' if G_ else '', f'{100 * fy / nv:.0f}'])
        tgt = late9 if name in LATE9 else early9
        tgt[0] += y
        tgt[1] += len(G_)

    tests.append({
        'id': 'c9', 'n': 9, 'group': 'names',
        'title': 'Does the name thin out in the late books?',
        'verdict': 'Not as a rule: it depends on the book, not the date',
        'source': 'An extension of Claim 8 (the name recedes before an exile)',
        'claim': 'If ה׳ is the name of the lived relationship, the books written after the exile, when prophecy is ending, should use it less and say אלהים more.',
        'prediction': 'The late books (marked *) should show a clearly lower share of ה׳ among their sacred names than the earlier books. A late group with a share as high as the early ones counts against the claim.',
        'method': 'Every sacred name across Tanakh, by group of books. Share ה׳ is ה׳ in all its forms out of all sacred names. The last column counts ה׳ outside the fixed formulas per 100 pesukim. Which books count as late follows the plain dating by setting (after the return, or in the Persian court); קהלת and שיר השירים are grouped with אסתר only because they share its near silence.',
        'headline': (f"Late books together: ה׳ is {round(100 * late9[0] / late9[1])}% of sacred names, against {round(100 * early9[0] / early9[1])}% in the rest. "
                     f"But the late books split in two. חגי, זכריה and מלאכי stand at {rows9[4][4]}, as high as any group. "
                     f"דניאל ({rows9[10][4]}), עזרא and נחמיה ({rows9[11][4]}) and אסתר (no name at all) sit at the bottom, beside איוב."),
        'table': {'cols': ['Books', 'Pesukim', 'Sacred names', 'Names /100', 'Share ה׳', 'Free ה׳ /100'], 'rows': rows9, 'he': [0]},
        'notes': [
            'The split is by kind of book. Prophecy keeps the name to its last page; court and memoir narrative set among the nations lets it go. דברי הימים, retelling the earlier history, sits between.',
            'איוב and קהלת are low for a different reason than date: their speakers stand outside the covenant story (Claim 4).',
        ],
        'codes': {},
        'items': [],
    })

    # =========================================================================
    # CLAIM 10 (Control 1): אני and אנכי differ in register (all of Tanakh: 1,233 cases)
    # =========================================================================
    LAB10 = {
        'G': 'God speaking',
        'U': 'speaking up',
        'D': 'speaking down',
        'P': 'to a peer',
        'S': 'to oneself',
        'M': 'narrating his own story',
    }
    GR10 = [
        ('בראשית', ('Gen',)), ('שמות', ('Exod',)), ('ויקרא', ('Lev',)), ('במדבר', ('Num',)), ('דברים', ('Deut',)),
        ('נביאים ראשונים', ('Josh', 'Judg', '1Sam', '2Sam', '1Kgs', '2Kgs')),
        ('ישעיהו', ('Isa',)), ('ירמיהו', ('Jer',)), ('יחזקאל', ('Ezek',)),
        ('תרי עשר', ('Hos', 'Joel', 'Amos', 'Obad', 'Jonah', 'Mic', 'Nah', 'Hab', 'Zeph', 'Hag', 'Zech', 'Mal')),
        ('תהלים', ('Ps',)), ('איוב', ('Job',)), ('דברי הימים', ('1Chr', '2Chr')),
        ('שאר כתובים', ('Prov', 'Song', 'Ruth', 'Lam', 'Eccl', 'Esth', 'Dan', 'Ezra', 'Neh')),
    ]
    PARTS10 = [
        ('תורה', ('Gen', 'Exod', 'Lev', 'Num', 'Deut')),
        ('נביאים ראשונים', GR10[5][1]),
        ('נביאים אחרונים', GR10[6][1] + GR10[7][1] + GR10[8][1] + GR10[9][1]),
        ('כתובים', GR10[10][1] + GR10[11][1] + GR10[12][1] + GR10[13][1]),
    ]

    t13r_map = {k: cd for (k, _f), cd in zip(T13_R_ROWS, T13_R_CODES)}
    items10 = []
    bk_cnt10 = collections.defaultdict(collections.Counter)
    dir_cnt10 = collections.defaultdict(collections.Counter)
    era_cnt10 = collections.defaultdict(collections.Counter)
    hum_bk10 = collections.defaultdict(collections.Counter)

    for vi, v in enumerate(vs):
        pn = part_of(vi)
        for i, w in enumerate(v['w']):
            b = base(w['l'])
            if b not in ('589', '595'):
                continue
            form = 'אנכי' if b == '595' else 'אני'
            bk_cnt10[v['b']][form] += 1
            if vi < NL:
                k = f"{K11(vi)}#{i}"
                who, rel = T13_V1[k] if old(vi) else T13_W[k]
                note = form + ' · ' + who
                if rel != 'G':
                    hum_bk10[v['b']][form] += 1
                else:
                    era = 'pre' if (v['b'] == 'Gen' or (v['b'] == 'Exod' and v['c'] < 6)) else ('T' if vi < NT else 'N')
                    era_cnt10[era][form] += 1
            else:
                k = f"{v['b']}{v['c']}:{v['v']}#{i}"
                rel = t13r_map[k]
                note = form
            items10.append({'v': vi, 'i': i, 'n': 1, 'code': rel, 'note': note})
            dir_cnt10[(pn, rel)][form] += 1
            dir_cnt10[('all', rel)][form] += 1
    assert len(items10) == 1233, len(items10)

    def cnt10(bks):
        a = sum(bk_cnt10[b]['אני'] for b in bks)
        o = sum(bk_cnt10[b]['אנכי'] for b in bks)
        return [a, o, f'{round(100 * o / (a + o))}%' if a + o else '']

    rows10_books = [[n] + cnt10(b) for n, b in GR10] + [['All ' + n] + cnt10(b) for n, b in PARTS10]
    R10 = {r[0]: r for r in rows10_books}

    sh10 = lambda c: f"{c['אנכי']} of {c['אנכי'] + c['אני']} ({pct(c['אנכי'], c['אנכי'] + c['אני'])})" if (c['אנכי'] + c['אני']) else '-'
    rows10_dirs = [
        [LAB10[r],
         sh10(dir_cnt10[('all', r)]),
         sh10(dir_cnt10[('תורה', r)]),
         sh10(dir_cnt10[('נביאים ראשונים', r)]),
         sh10(dir_cnt10[('נביאים אחרונים', r)]),
         sh10(dir_cnt10[('כתובים', r)])]
        for r in ('U', 'P', 'D', 'S', 'M', 'G')
    ]
    books10_str = ', '.join(
        f"{BEN11[b]} {pct(hum_bk10[b]['אנכי'], sum(hum_bk10[b].values()))}"
        for b in BKL11 if sum(hum_bk10[b].values()) >= 5
    )
    late_memoir = dir_cnt10[('נביאים אחרונים', 'M')] + dir_cnt10[('כתובים', 'M')]
    late_self = dir_cnt10[('נביאים אחרונים', 'S')] + dir_cnt10[('כתובים', 'S')]
    late_peer = dir_cnt10[('נביאים אחרונים', 'P')] + dir_cnt10[('כתובים', 'P')]
    ag10, n10, kap10 = cohen_kappa(
        [t13r_map[k] for k in T13R_BLIND_SAMPLE],
        list(T13R_BLIND_CODES),
    )
    assert ag10 == 141 and n10 == 150, (ag10, n10, kap10)

    tests.append({
        'id': 'c10', 'n': 10, 'group': 'controls',
        'title': 'אני and אנכי differ in register',
        'verdict': 'The word follows the book, not the direction of speech',
        'source': 'A claim of grammarians and of source critics alike; the midrash also reads אנכי as marked',
        'claim': 'The two words for “I” are not interchangeable.',
        'prediction': 'If they differ in register, the choice should track who is speaking to whom across Tanakh.',
        'method': 'Every אני and אנכי in Tanakh (1,233 occurrences), counted by book and coded by hand for who is speaking to whom (519 in the Torah and נביאים ראשונים; 714 in נביאים אחרונים and כתובים, coded with the pronoun blanked). The direction is my judgment in each case.',
        'headline': (f"Which “I” is written depends on the book. ויקרא has אני {R10['ויקרא'][1]} times and אנכי never. דברים has אנכי in {R10['דברים'][3]}. "
                     f"יחזקאל has אני {R10['יחזקאל'][1]} times and אנכי {R10['יחזקאל'][2]}. "
                     f"By part, the share of אנכי falls: {R10['All תורה'][3]} in the Torah, {R10['All נביאים ראשונים'][3]} in נביאים ראשונים, "
                     f"{R10['All נביאים אחרונים'][3]} in נביאים אחרונים and {R10['All כתובים'][3]} in כתובים. "
                     f"Across Tanakh the direction of speech does not decide the word: in the Torah אנכי is {sh10(dir_cnt10[('תורה', 'U')])} speaking up and {sh10(dir_cnt10[('תורה', 'D')])} speaking down (Moshe addressing Israel in דברים)."),
        'tables': [
            {'title': 'By book and part of Tanakh', 'cols': ['Book or part', 'אני', 'אנכי', 'Share אנכי'], 'rows': rows10_books, 'he': [0]},
            {'title': 'Share of אנכי by direction of speech', 'cols': ['Direction', 'כל התנ״ך', 'תורה', 'נביאים ראשונים', 'נביאים אחרונים', 'כתובים'], 'rows': rows10_dirs, 'he': []},
        ],
        'notes': [
            f"Human speakers through the first eleven books, share of אנכי: {books10_str}. It falls steadily through נביאים ראשונים, which points to a change in the language over time rather than register.",
            'The two books that never or almost never say אנכי are ויקרא and יחזקאל, both priestly in subject. דברים, which is nearly all אנכי, is one speaker addressing the people. Within בראשית alone register did align with the form (Yaakov before his father says אנכי עשו בכרך; Esav says אני בנך בכרך עשו), which is why a small sample misled; across books the book decides.',
            (f"God’s own usage shifts at שמות ו׳: before שמות ו׳ He says אנכי in {sh10(era_cnt10['pre'])}, then from שמות ו׳ to the end of the Torah in {sh10(era_cnt10['T'])} (most often אני ה׳, making אנכי ה׳ אלהיך in the דברות stand out). "
             f"Across the four parts of Tanakh God says אנכי in {sh10(dir_cnt10[('תורה', 'G')])}, {sh10(dir_cnt10[('נביאים ראשונים', 'G')])}, {sh10(dir_cnt10[('נביאים אחרונים', 'G')])} and {sh10(dir_cnt10[('כתובים', 'G')])}."),
            (f"In נביאים אחרונים and כתובים, a man telling his own story (יחזקאל, דניאל, עזרא, נחמיה) says אני every time ({late_memoir['אנכי']} of {sum(late_memoir.values())}), "
             f"and a speaker talking to himself, as קהלת does, says אנכי in {late_self['אנכי']} of {sum(late_self.values())}. "
             f"אנכי survives there in dialogue between peers ({late_peer['אנכי']} of {sum(late_peer.values())}, most of them in איוב)."),
            (f"As a check, a second reader coded a stratified random sample of {n10} of the 714 occurrences in נביאים אחרונים and כתובים in shuffled order with the pronoun shown as ▢ and no book or reference. "
             f"We agreed on {ag10} ({pct(ag10, n10)}; kappa {kap10:.2f})."),
        ],
        'codes': LAB10,
        'items': items10,
    })

    # =========================================================================
    # CLAIM 11 (Control 2): אחר vs אחרי across all of Tanakh (446 unsuffixed cases)
    # =========================================================================
    LAB11 = {
        'alone': 'stands alone or before a finite verb',
        'ken': 'before כן',
        'inf': 'before an infinitive',
        'noun': 'before a noun or name (in time)',
        'spatial': 'place, not time (behind, following)',
        'other': 'set aside',
    }
    items11 = []
    t11_all = collections.defaultdict(collections.Counter)
    t11_early = collections.defaultdict(collections.Counter)
    t11_late = collections.defaultdict(collections.Counter)

    for vi, v in enumerate(vs):
        W = v['w']
        for i, w in enumerate(W):
            if base(w['l']) != '310' or w['suf']:
                continue
            tx = st(w['t'])
            lets = letters_only(tx)
            form = 'אחרי' if lets.endswith('אחרי') else 'אחר' if lets.endswith('אחר') else None
            if not form:
                continue
            nx = W[i + 1] if i + 1 < len(W) else None
            p = nx['p'] if nx is not None else ''
            if old(vi):
                k = K11(vi)
                if k in OTHER8:
                    cls = 'other'
                elif k in SPATIAL8:
                    cls = 'spatial'
                elif nx is not None and st(nx['t']) == 'כן':
                    cls = 'ken'
                elif nx is not None and re.match(r'V.c', p):
                    cls = 'inf'
                elif nx is None or p.startswith('V'):
                    cls = 'alone'
                else:
                    cls = 'noun'
                note = form + (' · ' + NOTE8[k] if k in NOTE8 else '')
            else:
                sp = ('m' in w['pre']) or lets.startswith('מ') or any(base(x['l']) in MOTION and x['p'].startswith('V') for x in W[max(0, i - 3):i])
                if nx is not None and (st(nx['t']) == 'כן' or base(nx['l']) == '3651'):
                    cls = 'ken'
                elif re.match(r'V.[ca]', p):
                    cls = 'inf'
                elif nx is None:
                    cls = 'alone'
                elif re.match(r'V.[rs]', p):
                    cls = 'spatial' if sp else 'noun'
                elif p.startswith('V'):
                    cls = 'alone'
                else:
                    cls = 'spatial' if sp else 'noun'
                note = form + (' · sorted by rule' if cls == 'spatial' or vi >= NL else '')
            items11.append({'v': vi, 'i': i, 'n': 1, 'code': cls, 'note': note})
            t11_all[cls][form] += 1
            (t11_early if vi < NL else t11_late)[cls][form] += 1
    assert len(items11) == 446, len(items11)

    ORD11 = ('alone', 'ken', 'inf', 'noun', 'spatial')
    rows11 = [
        [LAB11[c_],
         t11_all[c_]['אחר'], t11_all[c_]['אחרי'],
         t11_early[c_]['אחר'], t11_early[c_]['אחרי'],
         t11_late[c_]['אחר'], t11_late[c_]['אחרי']]
        for c_ in ORD11
    ]

    tests.append({
        'id': 'c11', 'n': 11, 'group': 'controls',
        'title': 'אחר means soon after, אחרי long after (or the reverse)',
        'verdict': 'Neither; across all of Tanakh, grammar decides the form',
        'source': 'בראשית רבה מ״ד, ה׳ (ר׳ הונא ור׳ יודן חולקים); רש״י בראשית ט״ו, א׳ כר׳ הונא',
        'claim': 'R. Huna, followed by Rashi: אחר is immediate and אחרי is distant. R. Yudan: the other way round.',
        'prediction': 'One form should go with short gaps and the other with long ones, wherever Tanakh lets us measure the gap.',
        'method': f"All {len(items11)} unsuffixed uses of אחר and אחרי in Tanakh, sorted by what follows the word. In בראשית and שמות א׳–כ׳ I separated spatial uses (“behind, following”) by hand and recorded stated time gaps; elsewhere a rule separates spatial uses (a verb of motion or pursuit just before, or מאחרי).",
        'headline': (f"Across all thirty-nine books the form follows what comes next. Standing alone or before a finite verb it is אחר in {frac(t11_all['alone']['אחר'], sum(t11_all['alone'].values()))}. "
                     f"Before כן it is אחרי in {frac(t11_all['ken']['אחרי'], sum(t11_all['ken'].values()))} (17 of 17 in נביאים אחרונים and כתובים). "
                     f"Before an infinitive it is אחרי in {frac(t11_all['inf']['אחרי'], sum(t11_all['inf'].values()))}. "
                     f"Following or pursuing in place is אחרי in {frac(t11_all['spatial']['אחרי'], sum(t11_all['spatial'].values()))}. "
                     f"Only before a noun or name do both occur freely ({t11_all['noun']['אחר']} אחר and {t11_all['noun']['אחרי']} אחרי, with אחר more common in the later books: {t11_late['noun']['אחר']} against {t11_late['noun']['אחרי']})."),
        'table': {
            'cols': ['What follows', 'כל התנ״ך: אחר', 'אחרי', 'תורה ונביאים ראשונים: אחר', 'אחרי', 'נביאים אחרונים וכתובים: אחר', 'אחרי'],
            'rows': rows11, 'he': [],
        },
        'notes': [
            'Every exception to the first three rows in all of Tanakh: before כן, three instructions with אחר כן (ויקרא י״ד, ל״ו; דברים כ״א, י״ג; שמואל א׳ י׳, ה׳). Before an infinitive, three cases with אחר: אחר התגלחו (במדבר ו׳, י״ט), אחר שלח (ירמיהו מ׳, א׳) and ואחר דברי (איוב כ״א, ג׳). Before a finite verb, all three cases with אחרי mean “after [that which] was”: אחרי נמכר (ויקרא כ״ה, מ״ח), אחרי הסבו אתו (שמואל א׳ ה׳, ט׳) and אחרי הנראה אלי (דניאל ח׳, א׳).',
            'The cleanest counterexample to both chronological opinions: the second twin is born moments later in both birth stories, once with ואחרי כן יצא אחיו (בראשית כ״ה, כ״ו) and once with ואחר יצא אחיו (בראשית ל״ח, ל׳).',
            'The phrase the midrash itself discusses, אחר or אחרי הדברים האלה, occurs six times in בראשית (four and two). Five give no chronology; the sixth, the עקדה, uses אחר right after ימים רבים. The midrash may be describing something other than clock time, such as הרהורי דברים, which is how it reads these pesukim itself.',
        ],
        'codes': LAB11,
        'items': items11,
    })

    # =========================================================================
    # CLAIM 12 (Control 3): Chazal’s arithmetic
    # =========================================================================
    V = lambda *ks: [vidx[k] for k in ks]
    steps12 = [
        {'h': 'Yaakov’s missing fourteen years (מגילה י״ז ע״א)'},
        {'t': 'Yosef stands before Pharaoh at 30. Seven years of plenty and two of famine pass before Yaakov arrives, so Yosef is 39.', 'v': V('G41:46', 'G41:53', 'G45:6')},
        {'t': 'Yaakov tells Pharaoh he is 130. So Yaakov was 91 when Yosef was born.', 'v': V('G47:9')},
        {'t': 'Yosef is born as the fourteen years for Leah and Rachel end, and six more years follow. So Yaakov reached Lavan at 77.', 'v': V('G30:25', 'G31:41')},
        {'t': 'Yishmael is 14 years older than Yitzchak (86 against 100), and Yitzchak is 60 when Yaakov is born. So Yishmael is 74 at Yaakov’s birth, and dies at 137, when Yaakov is 63.', 'v': V('G16:16', 'G21:5', 'G25:26', 'G25:17')},
        {'t': 'The step that is derash, not arithmetic: Yaakov left home in the year Yishmael died, learned from אחות נביות.', 'v': V('G28:9')},
        {'t': '77 − 63 = 14. The Gemara’s figure follows exactly, given that one step.', 'v': []},
        {'h': '430, 400 and 210 (רש״י שמות י״ב, מ׳)'},
        {'t': 'The Torah gives 430 years, and elsewhere 400.', 'v': V('E12:40', 'G15:13')},
        {'t': 'Kehat came down to Egypt. Kehat lived 133 years, Amram 137, and Moshe was 80 at the Exodus. Even with no overlap that is 350, so 430 years in Egypt is impossible on the Torah’s own numbers.', 'v': V('G46:11', 'E6:18', 'E6:20', 'E7:7')},
        {'t': 'Count the 400 from Yitzchak’s birth: 60 years to Yaakov’s birth and 130 to the descent make 190, leaving 210 in Egypt. רד״ו follows exactly.', 'v': V('G25:26', 'G47:9')},
        {'t': 'The strain: 430 − 400 puts the starting event 30 years before Yitzchak, when Avraham was 70. But Avraham leaves Haran at 75, and ברית בין הבתרים is told after that. The count needs the covenant to come before the journey in time.', 'v': V('G12:4')},
    ]

    tests.append({
        'id': 'c12', 'n': 12, 'group': 'controls',
        'title': 'Chazal’s arithmetic',
        'verdict': 'The sums are exact; each rests on one derash',
        'source': 'מגילה י״ז ע״א; סדר עולם; רש״י שמות י״ב, מ׳',
        'claim': 'Yaakov spent fourteen unrecorded years before reaching Lavan. Israel was in Egypt 210 years, and the 430 is counted from ברית בין הבתרים.',
        'prediction': 'The figures should follow from the Torah’s own numbers without adjustment.',
        'method': 'Each number is read from the pasuk that states it, and the sums are recomputed step by step. Click any reference to read it.',
        'headline': 'Both calculations come out exactly. In each, every step but one is arithmetic on stated numbers, and that one step is an interpretive premise.',
        'steps': steps12,
        'notes': ['A cross-check that also holds: Yosef is sold at 17 and is 39 when Yaakov arrives, which gives the 22 years of separation the Gemara counts.'],
        'items': [],
    })

    # =========================================================================
    # CLAIM 13 (Control 4): Midrashic echoes rest on rare language (all of Tanakh)
    # =========================================================================
    rows13 = [
        ['הכר נא', 'סוטה י׳ ע״ב; בראשית רבה פ״ה', 'בראשית ל״ז, ל״ב ↔ ל״ח, כ״ה', '2 pesukim in all of Tanakh, both here', 'Unique'],
        ['ויצעק צעקה גדלה ומרה', 'בראשית רבה ס״ז, ד׳', 'בראשית כ״ז, ל״ד ↔ אסתר ד׳, א׳', '2 pesukim in all of Tanakh, both here', 'Unique'],
        ['גדי עזים · שעיר עזים', 'בראשית רבה פ״ה, ט׳', 'בראשית כ״ז ↔ ל״ז ↔ ל״ח', '37 pesukim in Tanakh, mostly offerings; in בראשית only these three stories', 'Confined to these stories in the book'],
        ['מרמה · רמיתני', 'בראשית רבה ע׳, י״ט', 'בראשית כ״ז, ל״ה ↔ כ״ט, כ״ה', '3 pesukim in the Torah, all in Yaakov’s family (also ל״ד, י״ג)', 'Confined to these stories in the Torah'],
        ['וינס', 'בראשית רבה פ״ז, ח׳', 'בראשית ל״ט, י״ב ↔ תהלים קי״ד, ג׳', '21 pesukim in 15 chapters', 'Common word'],
        ['ראה … כי טוב', 'סוטה י״ב ע״א', 'שמות ב׳, ב׳ ↔ בראשית א׳, ד׳', '15 pesukim in 10 chapters', 'Common phrase'],
        ['תבה', 'literary echo, no midrash cited', 'נח ↔ משה', '25 pesukim, only in בראשית ו׳–ט׳ and שמות ב׳', 'Unique'],
        ['כתנת פסים', 'literary echo, no midrash cited', 'יוסף ↔ תמר בת דוד', '5 pesukim, only בראשית ל״ז and שמואל ב׳ י״ג', 'Unique'],
        ['חמר · לבנים', 'literary echo, no midrash cited', 'מגדל בבל ↔ מצרים', '2 pesukim in Tanakh (בראשית י״א, ג׳; שמות א׳, י״ד)', 'Unique'],
        ['פרו · רבו · מלאו', 'literary echo, no midrash cited', 'בריאה ונח ↔ שמות א׳, ז׳', '4 pesukim in Tanakh', 'Unique to these three moments'],
    ]

    tests.append({
        'id': 'c13', 'n': 13, 'group': 'controls',
        'title': 'Midrashic echoes rest on rare language',
        'verdict': 'Mostly holds',
        'source': 'Six links drawn by Chazal, and four more that readers have long noticed',
        'claim': 'When the midrash ties two stories together by a shared phrase, the link is in the text and not imposed on it.',
        'prediction': 'A deliberate echo should use language that is rare. If the shared phrase is common, the link rests on the reader, not the wording.',
        'method': 'For each link I counted the shared phrase across all thirty-nine books of Tanakh.',
        'headline': 'Of the six midrashic links, two use a phrase found nowhere else in Tanakh, two use language confined to those stories within their book, and two rest on common words. All four literary echoes are unique.',
        'table': {'cols': ['Shared phrase', 'Source', 'The link', 'How often it occurs', 'Result'], 'rows': rows13, 'he': [0, 1, 2]},
        'notes': [
            'The Torah-wide list for הכיר (to recognize) is its own finding: it appears in 8 pesukim of בראשית, and every one sits in a scene of disguise or deception (the blessing, the תרפים, the tunic, Tamar, Yosef and his brothers).',
            'A common word does not make a midrash wrong. It means the link is carried by the stories’ content and not by the wording alone.',
            'Citations of בראשית רבה here are from memory; I rechecked only the Rashi, Megillah and Ramban sources today.',
        ],
        'items': [],
    })

    assert [t['n'] for t in tests] == list(range(1, 14)), [t['n'] for t in tests]
    return tests
