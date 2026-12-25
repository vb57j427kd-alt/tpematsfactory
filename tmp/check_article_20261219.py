from pathlib import Path
from html.parser import HTMLParser
p=Path('blog/car-mat-thickness-15-listings-state-it/index.html')
s=p.read_text(encoding='utf-8')
class P(HTMLParser):
 def __init__(self): super().__init__(); self.h1=0; self.h2=[]; self.links=[]; self.in_article=False; self.in_post=False; self.text=[]
 def handle_starttag(self,t,a):
  d=dict(a)
  if t=='h1': self.h1+=1
  if t=='h2': self.h2.append('')
  if t=='a' and d.get('href','').startswith('/'): self.links.append(d['href'])
 def handle_data(self,d):
  if self.h2: self.h2[-1]+=d
q=P(); q.feed(s)
import re
m1=re.search(r'<title>(.*?)</title>',s,re.S); m2=re.search(r'<meta name="description" content="(.*?)"',s,re.S)
print('exists',p.exists(),'title_len',len(re.sub('<.*?>','',m1.group(1))),'desc_len',len(m2.group(1)),'h1',q.h1,'h2',q.h2,'internal_links',len(q.links),'links',q.links)
print('blog_card', 'car-mat-thickness-15-listings-state-it' in Path('blog/index.html').read_text(encoding='utf-8'))
print('llms_card', 'car-mat-thickness-15-listings-state-it' in Path('llms.txt').read_text(encoding='utf-8'))
