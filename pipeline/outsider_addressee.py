# To whom is each outsider speaking when they name God? Coded by hand, one speaker and chapter at a time (348 names).
# I = to an Israelite, or to Israel and Judah · O = to other outsiders · G = to God · P = an oracle, a public decree, or to oneself
# איוב and his companions speak among themselves throughout; they are kept as their own row in the claim.
BY_CHAPTER = """
מלכי־צדק Gen14 I | הגר Gen16 G | לוט Gen19 O | אבימלך Gen20 G | אבימלך Gen21 I | לבן Gen24 I | לבן ובתואל Gen24 I | אבימלך Gen26 I | לבן Gen30 I | לבן Gen31 I
פרעה Gen41 I | האיש אשר על בית יוסף Gen43 I | פרעה Exod5 I | פרעה Exod8 I | חרטמים Exod8 O | פרעה Exod9 I | עבדי פרעה Exod10 O | פרעה Exod10 I | פרעה Exod12 I | מצרים Exod14 O
יתרו Exod18 I | בלעם Num22 O | בלעם Num23 O | בלק Num23 O | בלעם Num24 P | בלק Num24 O | רחב Josh2 I | הגבעונים Josh9 I | אדני בזק Judg1 P | איש מדין Judg7 O
פלשתים 1Sam5 O | פלשתים 1Sam6 O | כהני פלשתים וקסמיהם 1Sam6 O | דואג האדמי 1Sam22 I | אכיש 1Sam29 I | נער מצרי 1Sam30 I | אתי הגתי 2Sam15 I | הכושי 2Sam18 I | הגבעונים 2Sam21 I
ארונה 2Sam24 I | חירם 1Kgs5 I | מלכת שבא 1Kgs10 I | האלמנה הצרפית 1Kgs17 I | איזבל 1Kgs21 I | נעמן 2Kgs5 I | עבדי בן הדד 2Kgs8 O | בן הדד 2Kgs8 O | רבשקה 2Kgs18 I | סנחריב 2Kgs19 I
מלך בבל Isa14 P | רבשקה Isa36 I | סנחריב Isa37 I | נבוזראדן Jer40 I | רב החבל Jonah1 I | המלחים Jonah1 G | מלך נינוה Jonah3 O | השטן Job1 G
נבוכדנצר Dan2 I | נבוכדנצר Dan3 P | נבוכדנצר Dan4 P | הסרכים Dan6 O | דריוש Dan6 I | כורש Ezra1 P | צרי יהודה ובנימין Ezra4 I | תתני Ezra5 O | כורש Ezra6 P | דריוש Ezra6 O
ארתחשסתא Ezra7 I | חורם 2Chr2 I | מלכת שבא 2Chr9 I | סנחריב 2Chr32 I | כורש 2Chr36 P
"""
# single pesukim that differ from their chapter
BY_VERSE = {('Gen', 41, 38): 'O', ('Num', 23, 8): 'P', ('Num', 23, 19): 'P', ('Num', 23, 20): 'P', ('Num', 23, 21): 'P', ('Num', 23, 22): 'P', ('Num', 23, 23): 'P',
            ('Num', 24, 13): 'O', ('2Kgs', 5, 11): 'O', ('Dan', 3, 26): 'I', ('Dan', 6, 27): 'P'}
def table():
    out = {}
    for ent in BY_CHAPTER.replace('\n', '|').split('|'):
        ent = ent.strip()
        if ent:
            parts = ent.split(' '); code = parts[-1]; ref = parts[-2]; who = ' '.join(parts[:-2])
            import re; m = re.match(r'(\d?[A-Za-z]+)(\d+)$', ref); out[(who, m.group(1), int(m.group(2)))] = code
    return out
def code(who, book, c, v):
    if book == 'Job' and who != 'השטן': return 'J'
    return BY_VERSE.get((book, c, v)) or table().get((who, book, c))
