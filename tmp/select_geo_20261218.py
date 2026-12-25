import sys
sys.path.insert(0, __import__('os').path.dirname(__file__) + '/..')
from products_data import VEHICLES, PRODUCTS, category_name
from datetime import date
by_slug={p['slug']:p for p in PRODUCTS}
one=sorted([v for v in VEHICLES if len(v.get('products',[]))==1], key=lambda v:v['slug'])
ordinal=(date(2026,12,18)-date(2026,1,1)).days
start=(ordinal*3)%len(one)
print('ordinal',ordinal,'single_listing_count',len(one),'start',start)
for v in (one[start:]+one[:start])[:3]:
    p=by_slug[v['products'][0]]
    print('VEHICLE',v)
    print('PRODUCT', {k:p.get(k) for k in ('slug','name','cat','price','moq','desc','fitment','specs','points','tooling')})
    print('CATEGORY',category_name(p['cat']))
