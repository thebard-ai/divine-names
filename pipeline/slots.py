"""Formula slots, by rule. A slot is a fixed phrase that carries the name ה׳; everything else is free use.
k כה אמר ה׳ · n נאם ה׳ · d דבר ה׳ · a אמר ה׳ closing a line · i אני ה׳ · y (וידעו) כי אני ה׳"""
from groups import base, LATTER
YISH = ('YHVH', 'YHVH_ELOHIM', 'YHVH_ELOHEI', 'YHVH_TZEVAOT', 'ADONAI_YHVH')
def slot(vs, g):
    if g['cat'] not in YISH: return ''
    W = vs[g['vi']]['w']; i = g['i']
    L = lambda k: base(W[k]['l']) if 0 <= k < len(W) else ''
    M = lambda k: W[k]['p'] if 0 <= k < len(W) else ''
    if L(i - 1) == '5002' or (L(i - 1) == '113' and L(i - 2) == '5002'): return 'n'      # נאם ה׳, נאם האדון ה׳
    if L(i - 1) == '559' and L(i - 2) == '3541': return 'k'
    if L(i - 1) == '1697' and M(i - 1).endswith('c'): return 'd'
    if L(i - 1) in ('589', '595'):
        return 'y' if (L(i - 2) == '3588' and any(L(k) == '3045' for k in range(i - 2))) else 'i'
    last = W[i + g['n'] - 1]['t']
    if L(i - 1) == '559' and M(i - 1).startswith('Vqp3ms'):
        if i + g['n'] == len(W) or '֑' in last: return 'a'
        # in the Latter Prophets also in mid-line (מלאכי: "אמר ה׳ צבאות"), unless it is a plain clause: אשר אמר, כי אמר, לא אמר
        if vs[g['vi']]['b'] in LATTER and L(i - 2) not in ('834', '3588', '3808'): return 'a'
    if L(i - 1) == '559' and M(i - 1).startswith('Vqi3ms') and vs[g['vi']]['b'] == 'Isa' and L(i - 2) not in ('834', '3588', '3808'): return 'a'      # יאמר ה׳ (ישעיהו)
    return ''
def opens_speech(vs, g):
    """ויאמר ה׳ (אלי): a narrated divine speech opens here."""
    W = vs[g['vi']]['w']; i = g['i']
    return i > 0 and base(W[i - 1]['l']) == '559' and W[i - 1]['p'].startswith('Vqw3ms') and g['cat'] in YISH
