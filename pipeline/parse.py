#!/usr/bin/env python3
"""Parse OSHB OSIS XML into a compact verse/word structure.
usage: parse.py Gen.xml Exod.xml out.json
"""
import sys, json, re
import xml.etree.ElementTree as ET

NS = '{http://www.bibletechnologies.net/2003/OSIS/namespace}'
SCOPE = None

def main_lemma(lemma, morph):
    """Return (strong number string incl. letter, pos segment, prefixes list)."""
    lsegs = lemma.split('/')
    m = morph[1:] if morph and morph[0] in 'HA' else morph  # strip language
    msegs = m.split('/')
    num, pos, pre = None, None, []
    for i, ls in enumerate(lsegs):
        ls = ls.strip()
        if re.match(r'^\d', ls):
            num = ls.replace('+', '').strip()
            pos = msegs[i] if i < len(msegs) else ''
        else:
            pre.append(ls)
    if num is None:
        # prefix-only word e.g. lemma="b" morph "HR/Sp3ms"
        num = lsegs[0]
        pos = msegs[0] if msegs else ''
    suffix = any(s.startswith('S') for s in msegs[1:])
    art = any(s in ('Td', 'Rd') for s in msegs)
    return num, pos, pre, suffix, art

def parse_book(path, book):
    root = ET.parse(path).getroot()
    verses = []
    for ch in root.iter(NS + 'chapter'):
        cnum = int(ch.get('osisID').split('.')[1])
        for v in ch.iter(NS + 'verse'):
            _, c, vn = v.get('osisID').split('.')
            words = []
            end = ''  # 'p' or 's' after verse
            def add_w(w, ketiv=None):
                num, pos, pre, suf, art = main_lemma(w.get('lemma', ''), w.get('morph', ''))
                words.append({'t': (w.text or '').replace('/', ''), 'l': num, 'p': pos,
                              'pre': pre, 'suf': suf, 'art': art, 'j': ''})
            for el in v:
                tag = el.tag.replace(NS, '')
                if tag == 'w':
                    if el.get('type') == 'x-ketiv':
                        continue
                    add_w(el)
                elif tag == 'note':
                    for rdg in el.iter(NS + 'rdg'):
                        for w in rdg.iter(NS + 'w'):
                            add_w(w)
                elif tag == 'seg':
                    t = el.get('type')
                    if t == 'x-maqqef' and words:
                        words[-1]['j'] = 'm'
                    elif t == 'x-paseq' and words:
                        words[-1]['j'] = 'q'
                    elif t == 'x-pe':
                        end = 'p'
                    elif t == 'x-samekh':
                        end = 's'
            verses.append({'b': book, 'c': int(c), 'v': int(vn), 'w': words, 'end': end})
    return verses

if __name__ == '__main__':
    d, out = sys.argv[1:3]
    vs = []
    for b in ('Gen', 'Exod', 'Lev', 'Num', 'Deut', 'Josh', 'Judg', '1Sam', '2Sam', '1Kgs', '2Kgs',
              'Isa', 'Jer', 'Ezek', 'Hos', 'Joel', 'Amos', 'Obad', 'Jonah', 'Mic', 'Nah', 'Hab', 'Zeph', 'Hag', 'Zech', 'Mal',
              'Ps', 'Prov', 'Job', 'Song', 'Ruth', 'Lam', 'Eccl', 'Esth', 'Dan', 'Ezra', 'Neh', '1Chr', '2Chr'):
        vs += parse_book(f'{d}/{b}.xml', b)
    json.dump(vs, open(out, 'w'), ensure_ascii=False)
    nw = sum(len(v['w']) for v in vs)
    print('verses', len(vs), 'words', nw)
    print('pe', sum(v['end'] == 'p' for v in vs), 'samekh', sum(v['end'] == 's' for v in vs))
