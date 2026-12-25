import sys
sys.path.insert(0, r'C:\Users\sy911\AccioWork\2026-09-19-09-31-14-323-991e68d4\tpematsfactory-site')
from products_data import PRODUCTS, CATEGORIES

def text(p): return (str(p.get('desc',''))+' '+' '.join(map(str,p.get('points',[]) or []))).lower()
qs=['a first-article sample can be arranged before mass production','sample approval','tooling check','oem and odm orders can carry your brand mark, colour and packaging, subject to a tooling check and sample approval.']
for c in CATEGORIES:
 ps=[p for p in PRODUCTS if p.get('cat')==c['id']]
 print(c['id'],len(ps),*[sum(q in text(p) for p in ps) for q in qs])
for q in qs: print('TOTAL',q,sum(q in text(p) for p in PRODUCTS))
