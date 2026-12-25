import json, re
from pathlib import Path
src = Path(r'C:\Users\sy911\AccioWork\2026-09-19-09-31-14-323-991e68d4\tools\blog_articles.json')
slug = 'first-article-sample-approval-491-listings'
title = 'First-Article Samples: 491 Listings State the Step'
desc = '491 of 882 listings state that a first-article sample can be arranged before mass production; 434 also print tooling check and sample approval terms.'
body = '''<p>A first-article sample is the point where a buyer checks the exact listing before treating the product description as an order specification. In this catalogue, <strong>491 of 882 listings</strong> state that a first-article sample can be arranged before mass production, while <strong>434</strong> also print the sentence covering brand mark, colour and packaging subject to a tooling check and sample approval. The counts below are read from the same product data that builds the pages on 23 December 2026.</p>

<h2>How many listings state a first-article sample?</h2>
<p><strong>491 of 882 listings</strong> carry the exact sentence <em>A first-article sample can be arranged before mass production</em>. The sentence records that the step can be arranged; it does not state a sample price, a dispatch date or an approval result. Those terms still belong in the enquiry for the exact listing.</p>
<div class="tbl"><table class="specs"><tr><td style="background:var(--card2);color:var(--accent);font-weight:600">Category</td><td style="background:var(--card2);color:var(--t2)">Listings</td><td style="background:var(--card2);color:var(--t2)">States first-article sample</td></tr><tr><td><a href="/floor-liners/">3D TPE Floor Liners</a></td><td>604</td><td>335</td></tr><tr><td><a href="/all-weather-mats/">All-Weather Floor Mats</a></td><td>79</td><td>37</td></tr><tr><td><a href="/trunk-mats/">Trunk Mats &amp; Cargo Liners</a></td><td>158</td><td>99</td></tr><tr><td><a href="/double-layer-mats/">Double-Layer Mats</a></td><td>41</td><td>20</td></tr><tr><td>All categories</td><td>882</td><td>491</td></tr></table></div>
<p style="color:var(--t3);font-size:.78rem">The category rows sum to the 491 listings carrying the exact first-article sample sentence.</p>

<h2>What does sample approval actually appear with?</h2>
<p><strong>434 listings</strong> print the same OEM/ODM sentence: brand mark, colour and packaging are subject to a tooling check and sample approval. It is a conditional statement about those three branding items; it does not add a logo method, print area, colour reference system or packaging format. Those details must be specified separately for the selected listing.</p>
<div class="tbl"><table class="specs"><tr><td style="background:var(--card2);color:var(--accent);font-weight:600">Category</td><td style="background:var(--card2);color:var(--t2)">Listings</td><td style="background:var(--card2);color:var(--t2)">Tooling check and sample approval</td></tr><tr><td><a href="/floor-liners/">3D TPE Floor Liners</a></td><td>604</td><td>284</td></tr><tr><td><a href="/all-weather-mats/">All-Weather Floor Mats</a></td><td>79</td><td>28</td></tr><tr><td><a href="/trunk-mats/">Trunk Mats &amp; Cargo Liners</a></td><td>158</td><td>112</td></tr><tr><td><a href="/double-layer-mats/">Double-Layer Mats</a></td><td>41</td><td>10</td></tr><tr><td>All categories</td><td>882</td><td>434</td></tr></table></div>

<h2>Which listing fields should the sample be checked against?</h2>
<p>Use the fields the listing already prints: <strong>Fitment</strong> for the named make, model and any stated year or drive side; <strong>Coverage</strong> for the product-area description; <strong>Material</strong> for the compound wording; and <strong>MOQ</strong> for the printed minimum. A sample check can confirm the physical part against those rows, but a blank or unstated value is not permission to invent one.</p>
<p>The <a href="/shop-by-vehicle/">vehicle index</a> gathers the model pages behind the fitment rows, while the <a href="/products/kia-soul-floor-liners/">Kia Soul floor liner listing</a> shows how a named model, set composition and drive-side wording can appear on one product page. A buyer should send the exact model, year and drive side when the listing asks for confirmation.</p>

<h2>Does the catalogue state the sample result?</h2>
<p>No. The catalogue states whether a first-article sample can be arranged and, on 434 listings, that tooling check and sample approval apply to branding. It does not record a pass, fail or signed approval outcome. Treat the sample as a check to document with the factory, then keep the approved listing, fitment details and agreed branding terms with the purchase record.</p>

<p style="color:var(--t3);font-size:.78rem">Counts are from the product data used to build the catalogue on 23 December 2026. They describe printed listing text, not a guarantee that every sample request has already been approved.</p>'''
article = {'slug': slug, 'title': title, 'desc': desc, 'kind': 'Sourcing', 'date': '2026-12-23', 'body': body}
items = json.loads(src.read_text(encoding='utf-8'))
if any(a.get('slug') == slug for a in items):
    raise SystemExit('already exists: '+slug)
# dry-run validation before mutation
assert len(title) <= 52, len(title)
assert len(desc) <= 158 and not desc.endswith('...'), len(desc)
assert len(re.findall(r'<h1\b', body, re.I)) == 0
h2s = re.findall(r'<h2\b[^>]*>(.*?)</h2>', body, re.I|re.S)
assert 3 <= len(h2s) <= 6, len(h2s)
assert len(re.findall(r'href="/(?:floor-liners|all-weather-mats|trunk-mats|double-layer-mats|shop-by-vehicle|products/)', body)) >= 2
items.append(article)
src.write_text(json.dumps(items, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('APPENDED', slug)
print('TITLE_LEN', len(title), 'DESC_LEN', len(desc), 'H2', len(h2s), 'INTERNAL_LINKS', len(re.findall(r'href="/', body)))
print('ARTICLES', len(items))
