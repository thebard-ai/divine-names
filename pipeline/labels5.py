# Speaker labels and קודש / חול rulings for כתובים (all books except דברי הימים, which is in labels4).
#
# Narrative books (רות, דניאל, עזרא, נחמיה, איוב): narrator vs speech from the ETCBC clause tags, speaker by hand,
# one speech introduction at a time, exactly as in labels3. N = the clause is narration after all.
# The first-person memoirs of עזרא, נחמיה and דניאל count as narration; their prayers and speeches count as speech.
#
# Poetry (תהלים, משלי, שיר השירים, איכה, קהלת): one voice per unit, set by rule (see POETRY below).
#
# Classes: no prefix = Israel (A) · G = the divine voice · U: = an outsider.
# איוב and his companions are classed as outsiders (ארץ עוץ, תימן, שוח, נעמה, בוז); בבא בתרא ט״ו ע״ב records other views.

INTRO = """
Ru1:8,Ru1:11,Ru1:15,Ru1:20,Ru2:20 נעמי
Ru1:16 רות
Ru2:4,Ru2:11,Ru3:10 בעז
Ru2:4b הקוצרים
Ru4:11 העם והזקנים
Ru4:14 הנשים
Ezr1:1 U:כורש
Ezr4:2 U:צרי יהודה ובנימין
Ezr4:3 זרבבל וישוע
Ezr5:3 N
Ezr5:7 U:תתני
Ezr6:2 U:דריוש
Ezr7:11 U:ארתחשסתא
Ezr8:22,Ezr8:28,Ezr8:36,Ezr10:10 עזרא
Ezr10:2 שכניה
Ezr10:12 הקהל
Ne1:5,Ne2:20,Ne3:35,Ne4:8,Ne4:13,Ne5:9,Ne5:13,Ne5:18,Ne8:10,Ne13:5 נחמיה
Ne5:4 העם
Ne6:10 שמעיה
Ne8:9 נחמיה עזרא והלוים
Ne9:5 הלוים
Ne13:4 N
Da2:10,Da3:9 U:הכשדים
Da2:20,Da2:27,Da5:17,Da6:22,Da7:2,Da9:1 דניאל
Da2:47,Da3:14,Da3:25,Da3:26,Da3:28,Da3:31 U:נבוכדנצר
Da3:16 חנניה מישאל ועזריה
Da5:10 U:המלכה
Da5:13 U:בלשאצר
Da6:6,Da6:7,Da6:13 U:הסרכים
Da6:17,Da6:21,Da6:26 U:דריוש
Da10:1 G:המלאך
Job1:5,Job1:21,Job2:10,Job3:2,Job6:1,Job9:1,Job12:1,Job13:3,Job13:4,Job16:1,Job19:1,Job21:1,Job23:1,Job27:1,Job29:1 U:איוב
Job1:8,Job2:3,Job38:1,Job40:1,Job40:6,Job41:2 G
Job1:9 U:השטן
Job1:16 U:המבשר
Job2:9 U:אשת איוב
Job4:1,Job15:1,Job22:1 U:אליפז
Job8:1,Job18:1,Job25:1 U:בלדד
Job11:1,Job20:1 U:צופר
Job32:6,Job33:1,Job34:1,Job35:1,Job36:1 U:אליהוא
"""

# Ranges inside a labelled speech that belong to someone else, or to no one. (book code, c, v, c, v, label)
RANGES = [
    ('Ezr', 6, 3, 6, 5, 'U:כורש'),            # the memorandum of כורש, quoted inside the decree of דריוש
    ('Ne', 10, 1, 10, 40, 'A:העם באמנה'),      # the written covenant, first person plural
]

# Single pesukim. One label for every name in the pasuk, or one per name in order.
VERSES = {
    'Ezr7:27': 'A:עזרא', 'Ezr7:28': 'N',       # after the king's letter: a blessing, then the memoir
    'Ezr9:4': 'N', 'Ezr9:5': 'N',              # memoir, before the prayer opens at 9:6
    'Ne6:12': 'N', 'Ne6:14': 'A:נחמיה',
    'Ne13:7': 'N', 'Ne13:9': 'N', 'Ne13:25': 'N',
    'Da9:2': 'N', 'Da9:3': 'N', 'Da9:4': 'N,A:דניאל,A:דניאל', 'Da9:20': 'N',
    # superscriptions of psalms are the editor's voice
    'Ps7:1': 'N', 'Ps18:1': 'N', 'Ps36:1': 'N', 'Ps90:1': 'N,A:משה', 'Ps102:1': 'N',
}

# איוב: a name inside the dialogue that the clause tags leave without a speaker takes the chapter's speaker.
JOB_HEADERS = {(38, 1), (40, 1), (40, 3), (40, 6), (42, 1)}      # "ויען ה׳ את איוב": narration
JOB_SPEAKER = {}
for who, chs in (('U:איוב', (3, 6, 7, 9, 10, 12, 13, 14, 16, 17, 19, 21, 23, 24, 26, 27, 28, 29, 30, 31)),
                 ('U:אליפז', (4, 5, 15, 22)), ('U:בלדד', (8, 18, 25)), ('U:צופר', (11, 20)),
                 ('U:אליהוא', (33, 34, 35, 36, 37)), ('G:ה׳', (38, 39, 40, 41))):
    for c in chs: JOB_SPEAKER[c] = who

# ---------- poetry: one voice per unit
PSALM_AUTHORS = (('לדוד', 'דוד'), ('לאסף', 'אסף'), ('קרח', 'בני קרח'), ('לשלמה', 'שלמה'), ('למשה', 'משה'), ('לאיתן', 'איתן האזרחי'))

def poetry(vs, strip):
    """Speaker of every pasuk in the poetic books: {verse index: 'A:who' or 'N'}."""
    out = {}; author = {}
    for vi, v in enumerate(vs):
        b, c, n = v['b'], v['c'], v['v']
        if b == 'Ps':
            if c not in author:
                head = [strip(w['t']) for w in v['w']]
                author[c] = next((who for mark, who in PSALM_AUTHORS if mark in head), 'המשורר')
            out[vi] = 'A:' + author[c]
        elif b == 'Prov':
            who = 'אגור' if c == 30 else 'למואל' if c == 31 else 'חכמים' if (22, 17) <= (c, n) <= (24, 34) else 'שלמה'
            out[vi] = 'A:' + who
        elif b == 'Eccl':
            out[vi] = 'N' if (c, n) >= (12, 9) else 'A:קהלת'      # the epilogue speaks of קהלת in the third person
        elif b == 'Song':
            out[vi] = 'A:הרעיה'
        elif b == 'Lam':
            out[vi] = 'A:המקונן'
    return out

# ---------- קודש / חול. (pasuk, word as written [#which one], status, kind, note)
ST = [
    ('Ru1:15', 'אלהיה', 'C', 'gods', 'אלהי מואב'),
    ('Ezr1:7', 'אלהיו', 'C', 'gods', 'בית אלהיו של נבוכדנצר'),
    ('Ne5:5', 'לאל', 'C', 'sense', 'אל במובן כוח: ואין לאל ידנו'),
    ('Ne9:18', 'אלהיך', 'C', 'gods', 'העגל'),
    ('Pr3:27', 'לאל', 'C', 'sense', 'אל במובן כוח: בהיות לאל ידך'),
    ('So8:6', 'יה', 'Q', 'dispute', 'שלהבתיה: נחלקו אם תיבה אחת או שתים, ואם יש בה שם'),
    # איוב
    ('Job1:6', 'האלהים', 'Q', 'dispute', 'בני האלהים: מלאכים'),
    ('Job2:1', 'האלהים', 'Q', 'dispute', 'בני האלהים: מלאכים'),
    ('Job38:7', 'אלהים', 'Q', 'dispute', 'בני אלהים: מלאכים'),
    ('Job12:6', 'אלוה', 'Q', 'dispute', 'לאשר הביא אלוה בידו: י״מ עבודה זרה שבידו'),
    ('Job41:17', 'אלים', 'C', 'sense', 'אלים: גבורים'),
    # תהלים
    ('Ps8:6', 'מאלהים', 'Q', 'dispute', 'ותחסרהו מעט מאלהים. תרגום ורש״י: מלאכים'),
    ('Ps29:1', 'אלים', 'C', 'sense', 'בני אלים: בני אילי הארץ; תרגום: כתי מלאכיא'),
    ('Ps89:7', 'אלים', 'C', 'sense', 'בבני אלים'),
    ('Ps44:21', 'לאל', 'C', 'gods', 'אל זר'),
    ('Ps81:10', 'אל', 'C', 'gods', 'אל זר'),
    ('Ps81:10', 'לאל', 'C', 'gods', 'אל נכר'),
    ('Ps82:1', 'אלהים#2', 'C', 'human', 'בקרב אלהים ישפט: דיינים'),
    ('Ps82:6', 'אלהים', 'C', 'human', 'אני אמרתי אלהים אתם'),
    ('Ps86:8', 'באלהים', 'C', 'gods', ''),
    ('Ps95:3', 'אלהים', 'C', 'gods', 'על כל אלהים'),
    ('Ps96:4', 'אלהים', 'C', 'gods', 'על כל אלהים'),
    ('Ps96:5', 'אלהי', 'C', 'gods', 'אלהי העמים אלילים'),
    ('Ps97:7', 'אלהים', 'C', 'gods', 'השתחוו לו כל אלהים'),
    ('Ps97:9', 'אלהים', 'C', 'gods', 'על כל אלהים'),
    ('Ps135:5', 'אלהים', 'C', 'gods', 'מכל אלהים'),
    ('Ps136:2', 'האלהים', 'Q', 'dispute', 'אלהי האלהים: האלהים כאן כל בעלי כוח'),
    ('Ps138:1', 'אלהים', 'Q', 'dispute', 'נגד אלהים אזמרך: דיינים, מלאכים או אלילים'),
    # דניאל
    ('Da1:2', 'אלהיו', 'C', 'gods', 'אלהי נבוכדנצר'),
    ('Da2:11', 'אלהין', 'C', 'gods', ''),
    ('Da2:47', 'אלהין', 'C', 'gods', 'אלה אלהין'),
    ('Da3:12', 'לאלהך', 'C', 'gods', ''),
    ('Da3:14', 'לאלהי', 'C', 'gods', ''),
    ('Da3:15', 'אלה', 'C', 'gods', 'ומן הוא אלה די ישיזבנכון: כל אלוה שהוא'),
    ('Da3:18', 'לאלהך', 'C', 'gods', ''),
    ('Da3:25', 'אלהין', 'Q', 'dispute', 'בר אלהין: מלאך'),
    ('Da3:28', 'אלה', 'C', 'gods', 'לכל אלה'),
    ('Da3:29', 'אלה', 'C', 'gods', 'אלה אחרן'),
    ('Da4:5', 'אלהי', 'C', 'gods', 'שם אלהו של נבוכדנצר'),
    ('Da4:5', 'אלהין', 'Q', 'dispute', 'רוח אלהין קדישין, בפי נבוכדנצר'),
    ('Da4:6', 'אלהין', 'Q', 'dispute', 'רוח אלהין קדישין, בפי נבוכדנצר'),
    ('Da4:15', 'אלהין', 'Q', 'dispute', 'רוח אלהין קדישין, בפי נבוכדנצר'),
    ('Da5:4', 'לאלהי', 'C', 'gods', 'אלהי דהבא וכספא'),
    ('Da5:11', 'אלהין', 'Q', 'dispute', 'רוח אלהין קדישין; חכמת אלהין, בפי המלכה'),
    ('Da5:14', 'אלהין', 'Q', 'dispute', 'רוח אלהין, בפי בלשאצר'),
    ('Da5:23', 'ולאלהי', 'C', 'gods', 'אלהי כספא ודהבא'),
    ('Da6:8', 'אלה', 'C', 'gods', 'מן כל אלה ואנש'),
    ('Da6:13', 'אלה', 'C', 'gods', 'מן כל אלה ואנש'),
    ('Da11:8', 'אלהיהם', 'C', 'gods', ''),
    ('Da11:36', 'אל#1', 'C', 'gods', 'על כל אל'),
    ('Da11:36', 'אלים', 'C', 'gods', 'אל אלים'),
    ('Da11:37', 'אלהי', 'C', 'gods', 'אלהי אבתיו של המלך'),
    ('Da11:37', 'אלוה', 'C', 'gods', ''),
    ('Da11:38', 'ולאלה', 'C', 'gods', 'אלה מעזים'),
    ('Da11:38', 'ולאלוה', 'C', 'gods', ''),
    ('Da11:39', 'אלוה', 'C', 'gods', 'אלוה נכר'),
]
