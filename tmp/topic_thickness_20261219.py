import sys
sys.path.insert(0, __import__('os').path.dirname(__file__) + '/..')
from collections import Counter,defaultdict
from products_data import PRODUCTS, category_name
rows=[]
for p in PRODUCTS:
    for s in (p.get('specs') or []):
        if isinstance(s,(list,tuple)) and len(s)>=2 and 'thickness' in str(s[0]).lower(): rows.append((p,str(s[1]).strip()))
print('thickness_total',len(rows))
print('values',Counter(v for p,v in rows))
by=defaultdict(Counter)
for p,v in rows: by[category_name(p['cat'])][v]+=1
for cat,c in by.items(): print('CAT',cat,'total',sum(c.values()),dict(c))
for p,v in rows:
 print(v, p['slug'], p.get('name',''), p.get('price',''), p.get('moq',''), p.get('cat'))
print('sample phrase counts')
for phrase in ['A first-article sample can be arranged before mass production','sample']:
    hits=[p for p in PRODUCTS if phrase.lower() in (' '.join(map(str,p.get('points') or []))+' '+str(p.get('desc',''))).lower()]
    print(phrase,len(hits))
