import re, json, sys
from collections import Counter, defaultdict
sys.path.insert(0, r'C:\Users\sy911\AccioWork\2026-09-19-09-31-14-323-991e68d4\tpematsfactory-site')
from products_data import PRODUCTS, VEHICLES
print('products', len(PRODUCTS), 'vehicles', len(VEHICLES))
print('categories', Counter(p.get('category') for p in PRODUCTS))
# spec keys and exact values
keys=Counter(); vals=defaultdict(Counter)
for p in PRODUCTS:
    for s in p.get('specs',[]) or []:
        if isinstance(s, dict):
            k=s.get('label') or s.get('name') or s.get('key') or ''
            v=s.get('value') or s.get('val') or ''
            keys[k]+=1; vals[k][v]+=1
print('spec keys', keys)
for k in sorted(keys):
    print('SPEC', repr(k), 'rows', keys[k], 'values', vals[k].most_common(12))
# product fields
for f in ['price','moq','model_number','tooling','fitment','hand','body','years']:
    print('FIELD', f, Counter(str(p.get(f,'')) for p in PRODUCTS).most_common(12))
# description phrase counts useful for sourcing/process angles
for phrase in ['sample','tool','mould','mold','custom','colour','color','packaging','left-hand','right-hand','OEM','ODM','vehicle','confirm']:
    n=sum(phrase.lower() in (str(p.get('desc',''))+' '+' '.join(map(str,p.get('points',[]) or []))).lower() for p in PRODUCTS)
    print('PHRASE', phrase, n)
# duplicate-ish same category model, actual differing fields
families=defaultdict(list)
for p in PRODUCTS:
    key=(str(p.get('make','')).strip().lower(), str(p.get('model','')).strip().lower())
    families[key].append(p)
print('families',len(families),'multi',sum(len(v)>1 for v in families.values()))
# categories by price unit and MOQ exact
for cat in sorted(set(p.get('category') for p in PRODUCTS)):
    ps=[p for p in PRODUCTS if p.get('category')==cat]
    print('CAT',cat,'n',len(ps),'price_unit',Counter('piece' if '/piece' in str(p.get('price','')).lower() else 'set' if '/set' in str(p.get('price','')).lower() else 'other' for p in ps),'moq',Counter(str(p.get('moq','')) for p in ps).most_common(10))
