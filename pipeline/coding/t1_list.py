import os; ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PIPE = os.path.join(ROOT, 'pipeline')
import json, re, random, sys
sys.path.insert(0, PIPE); import synoptic
d = synoptic.load()
V, L, G = d['v'], d['L'], d['g']
st = lambda s: re.sub('[֑-ׇ]', '', s)
SPEECH={'אמר','דבר','צוה','קרא','ענה','נגד'}
items=[gi for gi,g in enumerate(G) if g[4]!='C' and g[9]=='s' and g[10]>=0 and L[g[10]][1] not in SPEECH]
random.seed(7); random.shuffle(items)
if __name__ == '__main__':
    json.dump(items, open(os.path.join(PIPE, 'coding', 't1_order.json'),'w'))
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for k,gi in enumerate(items[a:b], start=a):
        g=G[gi]; w=V[g[0]][4]; i,n=g[1],g[2]
        left=' '.join(st(x[0]) for x in w[max(0,i-5):i]); right=' '.join(st(x[0]) for x in w[i+n:i+n+6])
        pre=st(w[i][0]); pfx='ו' if pre.startswith('ו') and not pre.startswith('ויהוה') is False else ''
        print(k, left, '▢', right)
