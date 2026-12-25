import sys, re
from collections import Counter
sys.path.insert(0, r'C:\Users\sy911\AccioWork\2026-09-19-09-31-14-323-991e68d4\tpematsfactory-site')
from products_data import PRODUCTS, CATEGORIES

def text(p):
    return (str(p.get('desc',''))+' '+' '.join(map(str,p.get('points',[]) or []))).lower()
phrases=['sample','first-article sample','tool','tooling','mould','custom','confirm','colour','packaging','left-hand','right-hand']
print('TOTAL',len(PRODUCTS))
for q in phrases:
    print('PHRASE',q,'TOTAL',sum(q in text(p) for p in PRODUCTS))
print('CATEGORY')
for c in CATEGORIES:
    ps=[p for p in PRODUCTS if p.get('cat')==c['id']]
    print(c['id'],len(ps),*[sum(q in text(p) for p in ps) for q in phrases])
# exact sample sentences / tooling-related sentence counts
for q in ['A first-article sample can be arranged before mass production','sample approval','tooling check','Tooling reference','confirm your model year']:
    print('EXACT',q,sum(q.lower() in text(p) for p in PRODUCTS))
# co-occurrence sample/tool and neither
for a,b in [('sample','tool'),('sample','mould'),('sample','confirm')]:
 print('CO',a,b,sum(a in text(p) and b in text(p) for p in PRODUCTS))
print('COUNTS',Counter(p.get('cat') for p in PRODUCTS))
