#!/usr/bin/env python3
"""Voice of every name in נביאים אחרונים, by rule (pass 1). Hand corrections live in labels6.
N narration · P the prophet in God's name (God's "I") · A the prophet's own voice, or Israel quoted · U outsiders quoted · G God, in a narrated scene."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIPE = os.path.join(ROOT, 'pipeline')
import json, sys
sys.path.insert(0, PIPE)
import labels6 as L6, slots
from groups import base
def resolve(vs, gs):
    al = {(o['vi'], o['i']): o for o in json.load(open(os.path.join(PIPE, 'align.json')))}
    unit = {}; u = 0
    for vi, v in enumerate(vs):
        unit[vi] = u
        if v['end'] or (vi + 1 < len(vs) and vs[vi + 1]['b'] != v['b']): u += 1
    res = {}; why = {}
    neum = {g['vi'] for g in gs if vs[g['vi']]['b'] in L6.PROPHET and slots.slot(vs, g) == 'n'}
    span = None                                    # (unit, book) of an open divine speech
    for g in gs:
        v = vs[g['vi']]; b = v['b']
        if b not in L6.PROPHET: continue
        k = (g['vi'], g['i']); o = al.get(k, {'txt': '?', 'isubj': ''}); T = o['txt']; sl = slots.slot(vs, g); who = L6.PROPHET[b]
        W = v['w']
        if span and (span != (unit[g['vi']], b)): span = None
        # the prophet speaks for himself: "and I said", "אהה": the divine speech is closed
        if any(base(w['l']) == '559' and w['p'].endswith('1cs') for w in W[:g['i']]): span = None
        narr = 'Q' not in T and T.endswith('N')
        quoted = L6.QUOTED.get(o.get('isubj') or '') if (T.startswith('N') and 'Q' in T) else None
        if quoted: r = quoted; y = 'quoted'
        elif sl in ('k', 'n', 'a'): r = 'A:' + who; y = 'formula'
        elif sl == 'd': r = ('N' if narr else 'A:' + who); y = 'formula'
        elif slots.opens_speech(vs, g): r = 'N'; y = 'opener'
        elif narr: r = 'N'; y = 'narration'
        elif sl in ('i', 'y'): r = 'P:' + who; y = 'אני ה׳'
        elif g['vi'] in neum: r = 'P:' + who; y = 'נאם'
        elif span: r = 'P:' + who; y = 'after כה אמר'
        elif g['i'] > 0 and base(W[g['i'] - 1]['l']) == '162': r = 'A:' + who; y = 'אהה'
        else: r = 'A:' + who; y = 'default'
        if sl == 'k' or slots.opens_speech(vs, g): span = (unit[g['vi']], b)
        res[k] = r; why[k] = y
    return res, why
