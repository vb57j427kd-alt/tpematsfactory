import sys
sys.path.insert(0, __import__('os').path.dirname(__file__) + '/..')
from collections import Counter
from products_data import PRODUCTS, VEHICLES, category_name
print('products',len(PRODUCTS),'vehicles',len(VEHICLES))
for key in ['thickness','sample','tooling','brand','coverage','material','fitment']:
    vals=[]
    for p in PRODUCTS:
        for s in (p.get('specs') or []):
            if isinstance(s,(list,tuple)) and len(s)>=2 and key.lower() in str(s[0]).lower(): vals.append(str(s[1]).strip())
    print('\nKEY',key,'rows',len(vals),'distinct',len(Counter(vals)))
    for v,n in Counter(vals).most_common(12): print(n,repr(v))
print('\nCATEGORIES')
for cat,n in Counter(p['cat'] for p in PRODUCTS).most_common(): print(category_name(cat),n)
print('\nPOINT PHRASES')
for pat in ['thick','thickness','sample','confirm','position','seat','clip','non-slip','anti-slip','waterproof']:
    hits=[p for p in PRODUCTS if pat.lower() in (' '.join(map(str,p.get('points') or []))+' '+str(p.get('desc',''))).lower()]
    print(pat,len(hits))
