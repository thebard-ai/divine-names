import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIPE = os.path.join(ROOT, 'pipeline')
import json, re, sys, collections
sys.path.insert(0, PIPE); import synoptic
d=synoptic.load(); V,G,L=d['v'],d['g'],d['L']
st=lambda s: re.sub('[֑-ׇ]','',s)
B='GELND'
which=sys.argv[1]
rows=collections.OrderedDict()
n=0
for g in G:
    vi,i,nn,cat,s,k,nt,sc,sw,r,vb,hd,f,q,*_=g
    if not q: continue
    v=V[vi]; W=v[4]
    last=st(W[i+nn-1][0]); prev=st(W[i-1][0]) if i>0 else ''
    if which=='N' and sc!='N': continue
    if which=='G' and sc!='G': continue
    if which=='A' and sc!='A': continue
    if which in ('G','A'):
        if prev in ('אני','אנכי'): continue
        if re.search(r'(יך|יכם|ינו)$', last) and cat in ('YHVH_ELOHEI','ELOHIM'): continue
    if len(sys.argv)>2 and B[v[0]] not in sys.argv[2]: continue
    n+=1
    snip=' '.join(st(x[0]) for x in W[max(0,i-2):i])+' ['+' '.join(st(x[0]) for x in W[i:i+nn])+'] '+' '.join(st(x[0]) for x in W[i+nn:i+nn+2])
    rows.setdefault(f"{B[v[0]]}{v[1]}",[]).append(f"{v[2]} {snip.strip()}")
print(n)
for k,vv in rows.items(): print(k+': '+' · '.join(vv))
