"""Claims tested: assemble the eight tests into data for the page."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIPE = os.path.join(ROOT, 'pipeline')
import json, re, collections, sys
sys.path.insert(0, PIPE)
T1 = json.load(open(os.path.join(PIPE, 't1_keys.json')))
T13 = json.load(open(os.path.join(PIPE, 't13_keys.json')))
st = lambda s: re.sub('[֑-ׇ]', '', s)
CAT_FAM={'YHVH':'Y','ELOHIM':'E','YHVH_ELOHIM':'YE','YHVH_ELOHEI':'YX','EL':'L','EL_SHADDAI':'LS','EL_ELYON':'LE','EL_OLAM':'LO','EL_ROI':'LR','SHADDAI':'LS','ADONAI':'A','ADONAI_YHVH':'AY','YAH':'O','EHYEH':'O','EPITHET':'O'}
def fam(g):
    if g['s']=='C': return 'C'
    if g['cat']=='ELOHIM' and g['f'] in ('c','x'): return 'EX'
    return CAT_FAM[g['cat']]
def heb(n):
    o=['','א','ב','ג','ד','ה','ו','ז','ח','ט']; t=['','י','כ','ל','מ','נ','ס','ע','פ','צ']
    if n==15: return 'טו'
    if n==16: return 'טז'
    s=''
    if n>=100: s+='ק'; n-=100
    return s+t[n//10]+o[n%10]
pct=lambda a,b: f'{round(100*a/b)}%' if b else '—'

def make_tests(vs, gs, vidx):
    BKL={'Gen':'G','Exod':'E','Lev':'L','Num':'N','Deut':'D'}
    K=lambda vi: f"{BKL[vs[vi]['b']]}{vs[vi]['c']}:{vs[vi]['v']}"
    old=lambda vi: vs[vi]['b']=='Gen' or (vs[vi]['b']=='Exod' and vs[vi]['c']<=20)
    tests=[]
    order=[gi for gi,g in enumerate(gs) if f"{K(g['vi'])}#{g['i']}" in T1]
    assert len(order)==247, len(order)
    T1c={gi:T1[f"{K(gs[gi]['vi'])}#{gs[gi]['i']}"] for gi in order}
    # ------------------------------------------------------------ T1
    LAB1={'H':'helps','D':'harms','B':'saves one side by striking the other','J':'judges','N':'neither','X':'not an act (set aside)'}
    def tally(filt):
        t=collections.defaultdict(collections.Counter)
        for gi in order:
            g=gs[gi]; f=fam(g); f='Yall' if f in('Y','YX','YE','AY') else f
            if filt(g) and T1c[gi]!='X': t[f][T1c[gi]]+=1
        return t
    rows=[]
    for label,filt in (('All voices',lambda g:True),('Narrator only',lambda g:g['sc']=='N'),('בראשית only',lambda g:vs[g['vi']]['b']=='Gen'),('שמות א׳–כ׳ only',lambda g:vs[g['vi']]['b']!='Gen')):
        t=tally(filt)
        for f,name in (('Yall','ה׳ (all forms)'),('E','אלהים')):
            c=t[f]; n=sum(c.values())
            rows.append([label,name,n,f"{c['H']} ({pct(c['H'],n)})",f"{c['D']} ({pct(c['D'],n)})",c['B'],c['J'],f"{c['N']} ({pct(c['N'],n)})"])
    tests.append({'id':'t1','n':1,'title':'ה׳ is רחמים, אלהים is דין','verdict':'Fails as usually stated',
      'source':'ספרי דברים כ״ו; רש״י בראשית א׳, א׳; שמות רבה ג׳, ו׳',
      'claim':'Where the Torah says ה׳ it speaks of mercy, and where it says אלהים it speaks of judgment.',
      'prediction':'If the names sort acts this way, אלהים should be the subject of the harming acts and ה׳ of the helping ones.',
      'method':'Every clause where a sacred name is the subject of a verb other than a verb of speech: 247 clauses. I coded each with the name blanked out and the order shuffled, by what the act does to its object. I know these pesukim, so the blanking is only partial. Seven turned out not to be acts and were set aside.',
      'headline':'אלהים harms in 2 of its 94 acts (2%). ה׳ harms in 34 of 139 (24%), and in 30% of the narrator’s uses. The gap holds in בראשית alone: 19% against 2%. אלהים helps more often than ה׳ does (60% against 45%).',
      'table':{'cols':['Scope','Name','Acts','Helps','Harms','Saves by striking','Judges','Neither'],'rows':rows,'he':[1]},
      'notes':['What God says is not coded, only what He does. Many decrees are speech (the curses of גן עדן, the announcement of the flood), so this is half the picture.','The two harming acts of אלהים: the overthrow of the cities (י״ט, כ״ט) and the brothers’ cry מה זאת עשה אלהים לנו (מ״ב, כ״ח).','The claim can survive in a different sense: דין as fixed order, not punishment. On that reading the result agrees with it. What fails is the plain version, that אלהים is the name that strikes.'],
      'codes':LAB1,'items':[{'g':gi,'code':T1c[gi]} for gi in order]})
    # ------------------------------------------------------------ T2
    LAB2={'D':'strikes','H':'helps','S':'speaks'}
    T2={'G13:14':('S','a promise'),'G18:17':('S','deliberates over סדום'),'G19:24':('D',''),'G21:1':('H',''),'G24:1':('H',''),'G24:35':('H',''),'G24:56':('H',''),'E9:23':('D',''),'E10:13':('D',''),'E12:29':('D',''),'E12:36':('H',''),'E13:21':('H','')}
    items=[]
    for gi,g in enumerate(gs):
        if old(g['vi']) and g['s']!='C' and fam(g) in ('Y','YX','YE','AY') and st(vs[g['vi']]['w'][g['i']]['t']).startswith('ויהוה'):
            k=K(g['vi']); assert k in T2, k
            items.append({'g':gi,'code':T2[k][0],'note':T2[k][1]})
    assert len(items)==12
    c=collections.Counter(i['code'] for i in items)
    tests.append({'id':'t2','n':2,'title':'“וה׳” means הוא ובית דינו','verdict':'Not a rule; a real pattern of another kind',
      'source':'רש״י בראשית י״ט, כ״ד ושמות י״ב, כ״ט, על פי ר׳ אליעזר בבראשית רבה נ״א',
      'claim':'Wherever the Torah writes וה׳ with a vav, it means He and His court: a verdict reached in judgment.',
      'prediction':'If the vav marks a judicial verdict, the וה׳ clauses should be acts of judgment, at a clearly higher rate than ה׳ clauses in general.',
      'method':'All 12 places in scope where the name appears as וה׳, each coded by what follows.',
      'headline':f"Of 12, {c['D']} strike, {c['H']} help, and {c['S']} are speech, one of which is the deliberation over סדום. So 5 of 12 are judicial at most. Among acts that is 4 of 10, against 24% for ה׳ in general: higher, but on ten cases that proves nothing.",
      'table':{'cols':['What follows וה׳','Count'],'rows':[['Strikes (סדום, ברד, ארבה, בכורות)',c['D']],['Helps (שרה, אברהם ×3, חן העם, עמוד הענן)',c['H']],['Speaks (י״ג, י״ד; י״ח, י״ז)',c['S']]],'he':[]},
      'notes':['Rashi himself invokes the rule only twice in scope, at סדום and at מכת בכורות. Both are strikes.','What all 12 do share is syntax: the name comes first and the verb is in the past, and each one answers something a person has just done. Moshe stretches out his staff, וה׳ נתן קולות; Lot parts, וה׳ אמר אל אברם. The vav pairs ה׳ with a second actor. That reading is mine, not Rashi’s.'],
      'codes':LAB2,'items':items})
    # ------------------------------------------------------------ T3
    LAB3={'heard':'had heard the name from Israel or a messenger','witnessed':'had witnessed His acts','revelation':'had a dream or vision','none':'no contact in the text'}
    EXP={'G14:19':'none','G14:20':'none','G16:13':'revelation','G19:14':'heard','G19:18':'heard','G20:4':'revelation','G21:22':'revelation','G21:23':'revelation','G23:6':'none','G24:31':'heard','G24:50':'heard','G24:51':'heard','G26:28':'witnessed','G26:29':'witnessed','G30:27':'heard','G31:29':'revelation','G31:49':'heard','G31:50':'heard','G31:53':'heard','G41:38':'heard','G41:39':'heard','G43:23':'heard','E5:2':'heard','E5:8':'heard','E5:17':'heard','E8:15':'witnessed','E18:10':'heard','E18:11':'heard','E18:19':'heard','E18:21':'heard','E18:23':'heard'}
    items=[]; by=collections.defaultdict(lambda: collections.Counter())
    for gi,g in enumerate(gs):
        if old(g['vi']) and g['s']!='C' and g['sc']=='U':
            k=K(g['vi']); e=EXP.get(k) or ('witnessed' if k[0]=='E' else None); assert e, k
            y=fam(g) in ('Y','YX','YE','AY')
            items.append({'g':gi,'code':e,'note':'says ה׳' if y else ''})
            by[g['sw']]['y' if y else 'o']+=1; by[g['sw']]['e:'+e]+=1
    ny=sum(1 for i in items if i['note']); nnone=[i for i in items if i['code']=='none']
    rows=[[sw,c['y'],c['o'],', '.join(k[2:] for k in c if k.startswith('e:'))] for sw,c in sorted(by.items(), key=lambda x:-(x[1]['y']+x[1]['o']))]
    tests.append({'id':'t3','n':3,'title':'אלהים is reached by reason, ה׳ by prophecy and testimony','verdict':'Holds, though the test is easy to pass',
      'source':'כוזרי, מאמר רביעי (from memory, not rechecked today)',
      'claim':'אלהים is a general term that any thinking person arrives at. ה׳ is a proper name, known only through direct experience or reliable report.',
      'prediction':'No outsider should say ה׳ before hearing it from Israel or a divine messenger, or witnessing His acts. Outsiders with no such contact should say אלהים or אל.',
      'method':f'All {len(items)} places where someone outside the covenant line says a sacred name. For each I recorded what contact the text shows before that moment.',
      'headline':f'Outsiders say ה׳ {ny} times, and all {ny} follow hearing the name or seeing His acts. The {len(nnone)} uses by people with no contact in the text (מלכי־צדק, בני חת) are אל עליון and אלהים.',
      'table':{'cols':['Speaker','Says ה׳','Says another name','Contact before speaking'],'rows':rows,'he':[0]},
      'notes':['The חרטמים are the sharp case: they witness the plagues and still say אצבע אלהים. Seeing leads them to an inference, which is the Kuzari’s point about אלהים.','יתרו says ה׳ twice when he hears what happened, then אלהים five times when he gives Moshe practical advice.','Why the test is weak: nearly every outsider who speaks has already met an Av, so contact is rarely absent. Outsiders mostly echo the name that was said to them. Pharaoh of Yosef hears only אלהים and says only אלהים.'],
      'codes':LAB3,'items':items})
    # ------------------------------------------------------------ T5
    SH={'G17:1':('הקב״ה אל אברם','פרו ורבו · זרע · ארץ · ברית','yes','yes'),'G28:3':('יצחק אל יעקב','פרו ורבו · זרע · ארץ','yes','yes'),'G35:11':('הקב״ה אל יעקב','פרו ורבו · זרע · ארץ · מלכים','yes','yes'),'G43:14':('יעקב אל בניו','רחמים לפני האיש','no','yes'),'G48:3':('יעקב אל יוסף','פרו ורבו · זרע · ארץ','yes','yes'),'G49:25':('יעקב אל יוסף','ברכות שדים ורחם','no','yes'),'E6:3':('הקב״ה אל משה','ארץ · ברית','yes','yes')}
    items=[]; rows=[]
    for gi,g in enumerate(gs):
        if old(g['vi']) and g['cat'] in ('EL_SHADDAI','SHADDAI'):
            k=K(g['vi']); s=SH[k]; items.append({'g':gi,'code':'promise' if s[2]=='yes' else 'no promise','note':''})
            rows.append([f"{'בראשית' if k[0]=='G' else 'שמות'} {heb(vs[g['vi']]['c'])}, {heb(vs[g['vi']]['v'])}",s[0],s[1],s[2],s[3]])
    tests.append({'id':'t5','n':5,'title':'אל שדי: Rashi against Ramban','verdict':'Undecided on seven cases',
      'source':'רש״י ורמב״ן שמות ו׳, ג׳; רמב״ן בראשית י״ז, א׳',
      'claim':'Rashi: אל שדי is the name under which promises were made and not yet kept. Ramban: it is the name of hidden miracles, providence that works inside nature.',
      'prediction':'Rashi: every use should sit beside an unfulfilled promise. Ramban: no use should involve an open break in nature.',
      'method':'All seven uses in scope, with the content words found in each speech and a yes or no for each reading.',
      'headline':'Rashi’s reading fits 5 of 7. Ramban’s fits 7 of 7, but it would be hard for any pasuk to fail it. The two that Rashi’s reading misses are a prayer for a ruler’s mercy and the blessing of breast and womb, which is exactly Ramban’s territory.',
      'table':{'cols':['Where','Who to whom','What the speech holds','A promise? (Rashi)','Within nature? (Ramban)'],'rows':rows,'he':[0,1,2]},
      'notes':['What the data adds that neither reading predicts: fertility stands beside the name in 5 of the 6 uses in בראשית, the narrator never says the name, and every human use is a father speaking to a son.','In all of Tanakh, אל שדי occurs once more (יחזקאל י׳, ה׳). שדי alone occurs 48 times, 31 of them in איוב.'],
      'codes':{'promise':'beside a promise','no promise':'no promise in the speech'},'items':items})
    # ------------------------------------------------------------ T8
    SPATIAL={'G24:61','G32:20','G35:5','G37:17','G44:4','E3:1','E11:5','E14:8'}; OTHER={'G22:13','G16:13'}
    NOTE8={'G11:10':'two years, stated','G9:28':'350 years, beginning at once','G24:55':'a year or ten months first, stated','G24:67':'about three years by the Torah’s numbers','E7:25':'seven days, stated','G25:26':'moments: the second twin','G38:30':'moments: the second twin','G22:1':'the pasuk before says ימים רבים','G13:14':'the same scene','G15:1':'no chronology given','G39:7':'no chronology given','G40:1':'no chronology given','G22:20':'no chronology given','G48:1':'no chronology given'}
    LAB8={'alone':'stands alone, “afterwards”','ken':'before כן','inf':'before an infinitive','noun':'before a noun','spatial':'place, not time (behind, following)','other':'set aside'}
    items=[]; t=collections.defaultdict(collections.Counter); tw=collections.defaultdict(collections.Counter)
    for vi,v in enumerate(vs):
        W=v['w']
        for i,w in enumerate(W):
            if w['l'].split(' ')[0]=='310' and not w['suf']:
                tx=st(w['t']); form='אחרי' if tx.endswith('אחרי') else 'אחר'; k=K(vi)
                nx=W[i+1] if i+1<len(W) else None
                if nx is not None and st(nx['t'])=='כן': tw['ken'][form]+=1
                elif nx is not None and re.match(r'V.c',nx['p']): tw['inf'][form]+=1
                if not old(vi): continue
                if k in OTHER and (k!='G22:13' or True): cls='other'
                elif k in SPATIAL: cls='spatial'
                elif nx is not None and st(nx['t'])=='כן': cls='ken'
                elif nx is not None and re.match(r'V.c',nx['p']): cls='inf'
                elif nx is None or nx['p'].startswith('V'): cls='alone'
                else: cls='noun'
                t[cls][form]+=1
                items.append({'v':vi,'i':i,'n':1,'code':cls,'note':(form+(' · '+NOTE8[k] if k in NOTE8 else ''))})
    rows=[[LAB8[c],t[c]['אחר'],t[c]['אחרי']] for c in ('alone','ken','inf','noun','spatial')]
    tests.append({'id':'t8','n':8,'title':'אחר means soon after, אחרי long after (or the reverse)','verdict':'Neither; grammar decides the form',
      'source':'בראשית רבה מ״ד, ה׳ (ר׳ הונא ור׳ יודן חולקים); רש״י בראשית ט״ו, א׳ כר׳ הונא',
      'claim':'R. Huna, followed by Rashi: אחר is immediate and אחרי is distant. R. Yudan: the other way round.',
      'prediction':'One form should go with short gaps and the other with long ones, wherever the Torah lets us measure the gap.',
      'method':f'All {len(items)} unsuffixed uses in scope, sorted by what follows the word, with the gap noted wherever the text states one.',
      'headline':f"The form follows the grammar. Standing alone it is always אחר ({t['alone']['אחר']} of {t['alone']['אחר']+t['alone']['אחרי']}). Before כן it is always אחרי ({t['ken']['אחרי']} of {t['ken']['אחרי']+t['ken']['אחר']}). Before an infinitive it is always אחרי ({t['inf']['אחרי']} of {t['inf']['אחרי']+t['inf']['אחר']}). Only before a noun are both found.",
      'table':{'cols':['What follows','אחר','אחרי'],'rows':rows,'he':[]},
      'notes':[f"Checked on the whole Torah, the pattern stays strong but is no longer absolute: before כן it is אחרי {tw['ken']['אחרי']} times of {tw['ken']['אחרי']+tw['ken']['אחר']}, and before an infinitive אחרי {tw['inf']['אחרי']} of {tw['inf']['אחרי']+tw['inf']['אחר']}.",'The cleanest counterexample to both opinions: the second twin is born moments later in both stories, once with ואחרי כן יצא אחיו (כ״ה, כ״ו) and once with ואחר יצא אחיו (ל״ח, ל׳).','The phrase the midrash is about, אחר or אחרי הדברים האלה, occurs six times in scope (four and two). The Torah gives no chronology for five of them. The sixth, the עקדה, uses אחר right after the words ימים רבים.','So in scope the claim cannot be confirmed in either direction as plain chronology. The midrash may be describing something else, such as הרהורי דברים, which is how it reads these pesukim itself.'],
      'codes':LAB8,'items':items})
    # ------------------------------------------------------------ T13
    LAB13={'G':'God speaking','U':'speaking up','D':'speaking down','P':'to a peer','S':'to oneself'}
    items=[]; t=collections.defaultdict(collections.Counter); sec=collections.defaultdict(collections.Counter); k=0; bkc=collections.defaultdict(collections.Counter)
    for vi,v in enumerate(vs):
        for i,w in enumerate(v['w']):
            b=w['l'].split(' ')[0]
            if b in ('589','595'):
                form='אנכי' if b=='595' else 'אני'; bkc[v['b']][form]+=1
                if not old(vi): continue
                who,rel=T13[f"{K(vi)}#{i}"]; k+=1
                t[rel][form]+=1
                if rel=='G': sec['Ex 6–20' if (v['b']!='Gen' and v['c']>=6) else 'earlier'][form]+=1
                items.append({'v':vi,'i':i,'n':1,'code':rel,'note':form+' · '+who})
    assert k==144
    rows=[[LAB13[r],t[r]['אנכי'],t[r]['אני'],pct(t[r]['אנכי'],t[r]['אנכי']+t[r]['אני'])] for r in ('U','P','S','D','G')]
    rows.append(['God, before שמות ו׳',sec['earlier']['אנכי'],sec['earlier']['אני'],pct(sec['earlier']['אנכי'],sum(sec['earlier'].values()))])
    rows.append(['God, שמות ו׳–כ׳',sec['Ex 6–20']['אנכי'],sec['Ex 6–20']['אני'],pct(sec['Ex 6–20']['אנכי'],sum(sec['Ex 6–20'].values()))])
    up=t['U']['אנכי']+t['P']['אנכי']; upn=up+t['U']['אני']+t['P']['אני']
    tests.append({'id':'t13','n':13,'title':'אני and אנכי differ in register','verdict':'Holds',
      'source':'A claim of grammarians and of source critics alike; the midrash also reads אנכי as marked',
      'claim':'The two words for “I” are not interchangeable.',
      'prediction':'If they differ in register, the choice should track who is speaking to whom.',
      'method':'All 144 uses in scope. For each I recorded the speaker and whether they speak up (to God, a father, a ruler, a master), down, or to a peer. The direction is my judgment in each case.',
      'headline':f"Speaking up or to a peer, people say אנכי {up} times of {upn} ({pct(up,upn)}). Speaking down, they say אני {t['D']['אני']} times of {t['D']['אני']+t['D']['אנכי']} ({pct(t['D']['אני'],t['D']['אני']+t['D']['אנכי'])}). God’s own usage shifts: mostly אנכי before שמות ו׳, then אני in {pct(sec['Ex 6–20']['אני'],sum(sec['Ex 6–20'].values()))} of cases after it.",
      'table':{'cols':['Direction','אנכי','אני','Share אנכי'],'rows':rows,'he':[]},
      'notes':['Raw counts for the whole Torah, not yet coded by speaker (אנכי then אני): '+'; '.join(f"{n} {bkc[b]['אנכי']} and {bkc[b]['אני']}" for b,n in (('Gen','בראשית'),('Exod','שמות'),('Lev','ויקרא'),('Num','במדבר'),('Deut','דברים')))+'.','אני is the pronoun of the one who stands above: Pharaoh (אני פרעה), Yosef as ruler (אני יוסף), a father to his sons, and God from שמות ו׳ on (אני ה׳, 14 times).','The best-known pair fits: Yaakov before his father says אנכי עשו בכרך; Esav says אני בנך בכרך עשו.','The exception that stands out is the דברות: אנכי ה׳ אלהיך, where everything since שמות ו׳ would lead you to expect אני.'],
      'codes':LAB13,'items':items})
    # ------------------------------------------------------------ T18
    def V(*ks): return [vidx[k] for k in ks]
    steps=[
     {'h':'Yaakov’s missing fourteen years (מגילה י״ז ע״א)'},
     {'t':'Yosef stands before Pharaoh at 30. Seven years of plenty and two of famine pass before Yaakov arrives, so Yosef is 39.','v':V('G41:46','G41:53','G45:6')},
     {'t':'Yaakov tells Pharaoh he is 130. So Yaakov was 91 when Yosef was born.','v':V('G47:9')},
     {'t':'Yosef is born as the fourteen years for Leah and Rachel end, and six more years follow. So Yaakov reached Lavan at 77.','v':V('G30:25','G31:41')},
     {'t':'Yishmael is 14 years older than Yitzchak (86 against 100), and Yitzchak is 60 when Yaakov is born. So Yishmael is 74 at Yaakov’s birth, and dies at 137, when Yaakov is 63.','v':V('G16:16','G21:5','G25:26','G25:17')},
     {'t':'The step that is derash, not arithmetic: Yaakov left home in the year Yishmael died, learned from אחות נביות.','v':V('G28:9')},
     {'t':'77 − 63 = 14. The Gemara’s figure follows exactly, given that one step.','v':[]},
     {'h':'430, 400 and 210 (רש״י שמות י״ב, מ׳)'},
     {'t':'The Torah gives 430 years, and elsewhere 400.','v':V('E12:40','G15:13')},
     {'t':'Kehat came down to Egypt. Kehat lived 133 years, Amram 137, and Moshe was 80 at the Exodus. Even with no overlap that is 350, so 430 years in Egypt is impossible on the Torah’s own numbers.','v':V('G46:11','E6:18','E6:20','E7:7')},
     {'t':'Count the 400 from Yitzchak’s birth: 60 years to Yaakov’s birth and 130 to the descent make 190, leaving 210 in Egypt. רד״ו follows exactly.','v':V('G25:26','G47:9')},
     {'t':'The strain: 430 − 400 puts the starting event 30 years before Yitzchak, when Avraham was 70. But Avraham leaves Haran at 75, and ברית בין הבתרים is told after that. The count needs the covenant to come before the journey in time.','v':V('G12:4')},
    ]
    tests.append({'id':'t18','n':18,'title':'Chazal’s arithmetic','verdict':'The sums are exact; each rests on one derash',
      'source':'מגילה י״ז ע״א; סדר עולם; רש״י שמות י״ב, מ׳',
      'claim':'Yaakov spent fourteen unrecorded years before reaching Lavan. Israel was in Egypt 210 years, and the 430 is counted from ברית בין הבתרים.',
      'prediction':'The figures should follow from the Torah’s own numbers without adjustment.',
      'method':'Each number is read from the pasuk that states it, and the sums are recomputed step by step. Click any reference to read it.',
      'headline':'Both calculations come out exactly. In each, every step but one is arithmetic on stated numbers, and that one step is an interpretive premise.',
      'steps':steps,'notes':['A cross-check that also holds: Yosef is sold at 17 and is 39 when Yaakov arrives, which gives the 22 years of separation the Gemara counts.'],'items':[]})
    # ------------------------------------------------------------ T19
    rows=[
     ['הכר נא','סוטה י׳ ע״ב; בראשית רבה פ״ה','בראשית ל״ז, ל״ב ↔ ל״ח, כ״ה','2 pesukim in all of Tanakh, both here','Unique'],
     ['ויצעק צעקה גדלה ומרה','בראשית רבה ס״ז, ד׳','בראשית כ״ז, ל״ד ↔ אסתר ד׳, א׳','2 pesukim in all of Tanakh, both here','Unique'],
     ['גדי עזים · שעיר עזים','בראשית רבה פ״ה, ט׳','בראשית כ״ז ↔ ל״ז ↔ ל״ח','37 pesukim in Tanakh, mostly offerings; in בראשית only these three stories','Confined to these stories in the book'],
     ['מרמה · רמיתני','בראשית רבה ע׳, י״ט','בראשית כ״ז, ל״ה ↔ כ״ט, כ״ה','3 pesukim in the Torah, all in Yaakov’s family (also ל״ד, י״ג)','Confined to these stories in the Torah'],
     ['וינס','בראשית רבה פ״ז, ח׳','בראשית ל״ט, י״ב ↔ תהלים קי״ד, ג׳','21 pesukim in 15 chapters','Common word'],
     ['ראה … כי טוב','סוטה י״ב ע״א','שמות ב׳, ב׳ ↔ בראשית א׳, ד׳','15 pesukim in 10 chapters','Common phrase'],
     ['תבה','literary echo, no midrash cited','נח ↔ משה','25 pesukim, only in בראשית ו׳–ט׳ and שמות ב׳','Unique'],
     ['כתנת פסים','literary echo, no midrash cited','יוסף ↔ תמר בת דוד','5 pesukim, only בראשית ל״ז and שמואל ב׳ י״ג','Unique'],
     ['חמר · לבנים','literary echo, no midrash cited','מגדל בבל ↔ מצרים','2 pesukim in Tanakh (בראשית י״א, ג׳; שמות א׳, י״ד)','Unique'],
     ['פרו · רבו · מלאו','literary echo, no midrash cited','בריאה ונח ↔ שמות א׳, ז׳','4 pesukim in Tanakh','Unique to these three moments'],
    ]
    tests.append({'id':'t19','n':19,'title':'Midrashic echoes rest on rare language','verdict':'Mostly holds',
      'source':'Six links drawn by Chazal, and four more that readers have long noticed',
      'claim':'When the midrash ties two stories together by a shared phrase, the link is in the text and not imposed on it.',
      'prediction':'A deliberate echo should use language that is rare. If the shared phrase is common, the link rests on the reader, not the wording.',
      'method':'For each link I counted the shared phrase across all of Tanakh, using the same tagged text extended to every book. This is the first test run on the wider text.',
      'headline':'Of the six midrashic links, two use a phrase found nowhere else in Tanakh, two use language confined to those stories within their book, and two rest on common words. All four literary echoes are unique.',
      'table':{'cols':['Shared phrase','Source','The link','How often it occurs','Result'],'rows':rows,'he':[0,1,2]},
      'notes':['The Torah-wide list for הכיר (to recognize) is its own finding: it appears in 8 pesukim of בראשית, and every one sits in a scene of disguise or deception (the blessing, the תרפים, the tunic, Tamar, Yosef and his brothers).','A common word does not make a midrash wrong. It means the link is carried by the stories’ content and not by the wording alone.','Citations of בראשית רבה here are from memory; I rechecked only the Rashi, Megillah and Ramban sources today.'],
      'items':[]})
    return tests
