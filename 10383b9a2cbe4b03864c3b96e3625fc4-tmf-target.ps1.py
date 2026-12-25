import datetime, json, re, subprocess
from products_data import VEHICLES, PRODUCTS
run=datetime.date(2026,12,24)
ordinal=(run-datetime.date(2026,1,1)).days
one=[]
for v in VEHICLES:
    ps=v.get('products') or []
    if len(ps)==1:
        one.append(v)
one.sort(key=lambda v:v.get('slug',''))
start=ordinal*3 % len(one)
sel=[one[(start+i)%len(one)] for i in range(3)]
print('ordinal', ordinal, 'single_total', len(one), 'start', start)
for v in sel:
    print('\nVEHICLE', v.get('slug'), v.get('make'), v.get('model'), 'products', len(v.get('products') or []))
    ids=v.get('products') or []
    for p in ids:
        if isinstance(p,dict): print('PDICT',p)
        else:
            pp=next((x for x in PRODUCTS if x.get('id')==p or x.get('slug')==p), None)
            print('PRODUCT', pp)
# existing GEO keys and history mentions
gen=open('generate.py',encoding='utf-8').read()
keys=re.findall(r'^    "([^"]+)": \{', gen[gen.find('VEHICLE_GEO ='):gen.find('def geo_lead')], re.M)
print('\nGEO_KEYS', len(keys), keys)
log=subprocess.run(['git','log','--all','--oneline','-G','VEHICLE_GEO','--','generate.py'],capture_output=True,text=True)
print('\nGITLOG\n'+log.stdout)
