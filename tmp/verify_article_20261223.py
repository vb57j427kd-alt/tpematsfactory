import re, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
page=root/'blog'/'first-article-sample-approval-491-listings'/'index.html'
blog=root/'blog'/'index.html'
llms=root/'llms.txt'
if not page.exists():
    print('PAGE_MISSING'); raise SystemExit(2)
h=page.read_text(encoding='utf-8')
print('PAGE_EXISTS',1)
print('H1',len(re.findall(r'<h1\\b',h,re.I)))
print('H2',len(re.findall(r'<h2\\b',h,re.I)))
print('TITLE_LEN',len(re.search(r'<title>(.*?)</title>',h,re.I|re.S).group(1).replace('&amp;','&')))
print('DESC_LEN',len(re.search(r'<meta name="description" content="([^"]*)"',h,re.I).group(1)))
print('INTERNAL_LINKS',len(re.findall(r'href="/',h)))
print('BLOG_CARD',int('first-article-sample-approval-491-listings' in blog.read_text(encoding='utf-8')))
print('LLMS_ENTRY',int('first-article-sample-approval-491-listings' in llms.read_text(encoding='utf-8')))
