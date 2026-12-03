# The education ledger: every "וידעו כי אני ה׳" in Tanakh, read by hand.
# who is to know:  I = Israel or Judah (any part of it) · E = מצרים or פרעה · N:name = another nation or foreign ruler · W = the nations at large, "כל בשר", anyone
# what brings the knowing:  J = judgment on the knower · R = rescue or a gift to the knower · O = what God does to someone else, seen from outside · S = a standing sign (שבת, the sanctuary) or God's character
LEDGER = """
Exod6:7 I R | Exod7:5 E J | Exod7:17 E J | Exod8:18 E J | Exod10:2 I O | Exod14:4 E J | Exod14:18 E J | Exod16:12 I R | Exod29:46 I S | Exod31:13 I S | Deut29:5 I R
1Kgs20:13 I R | 1Kgs20:28 I R
Isa45:3 N:כורש R | Isa49:23 I R | Isa49:26 W O | Isa60:16 I R | Jer9:23 W S | Jer24:7 I R
Ezek5:13 I J | Ezek6:7 I J | Ezek6:10 I J | Ezek6:13 I J | Ezek6:14 I J | Ezek7:4 I J | Ezek7:9 I J | Ezek7:27 I J | Ezek11:10 I J | Ezek11:12 I J | Ezek12:15 I J | Ezek12:16 I J
Ezek12:20 I J | Ezek13:9 I J | Ezek13:14 I J | Ezek13:21 I J | Ezek13:23 I J | Ezek14:8 I J | Ezek15:7 I J | Ezek16:62 I R | Ezek17:21 I J | Ezek17:24 W O | Ezek20:12 I S | Ezek20:20 I S
Ezek20:38 I J | Ezek20:42 I R | Ezek20:44 I R | Ezek21:10 W O | Ezek22:16 I J | Ezek22:22 I J | Ezek23:49 I J | Ezek24:24 I J | Ezek24:27 I J
Ezek25:5 N:עמון J | Ezek25:7 N:עמון J | Ezek25:11 N:מואב J | Ezek25:17 N:פלשת J | Ezek26:6 N:צר J | Ezek28:22 N:צידון J | Ezek28:23 N:צידון J | Ezek28:24 I R | Ezek28:26 I R
Ezek29:6 E J | Ezek29:9 E J | Ezek29:16 I O | Ezek29:21 I R | Ezek30:8 E J | Ezek30:19 E J | Ezek30:25 E J | Ezek30:26 E J | Ezek32:15 E J
Ezek33:29 I J | Ezek34:27 I R | Ezek34:30 I R | Ezek35:4 N:אדום J | Ezek35:9 N:אדום J | Ezek35:12 N:אדום J | Ezek35:15 N:אדום J | Ezek36:11 I R | Ezek36:23 W O | Ezek36:36 W O | Ezek36:38 I R
Ezek37:6 I R | Ezek37:13 I R | Ezek37:14 I R | Ezek37:28 W O | Ezek38:23 W O | Ezek39:6 N:גוג J | Ezek39:7 W O | Ezek39:22 I R | Ezek39:28 I R | Joel4:17 I R
"""
def ledger():
    out = {}
    for ent in LEDGER.replace('\n', '|').split('|'):
        ent = ent.strip()
        if ent:
            ref, who, trig = ent.split(' ', 2) if ent.count(' ') == 2 else (ent.split(' ')[0], ' '.join(ent.split(' ')[1:-1]), ent.split(' ')[-1])
            out[ref] = (who, trig)
    return out
