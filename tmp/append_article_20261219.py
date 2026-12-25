import json
from pathlib import Path
path = Path(__file__).resolve().parents[2] / 'tools' / 'blog_articles.json'
data = json.loads(path.read_text(encoding='utf-8'))
slug = 'car-mat-thickness-15-listings-state-it'
assert slug not in {a['slug'] for a in data}
title = 'Car Mat Thickness: Only 15 of 882 Listings State It'
desc = ('Only 15 of 882 listings state a thickness: 3.5 mm appears eight times, 5 mm four times, '
        '3 mm twice and 2 mm once. Read the row before comparing quotes.')
body = '''<p>Thickness is easy to ask for and easy to assume. On this catalogue it is not a universal field: only <strong>15 of 882 listings state a thickness</strong>, while the other 867 do not print one. The stated values are 3.5 mm, 5 mm, 3 mm and 2 mm. Every figure below is counted from the product data that builds the pages on 19 December 2026.</p>

<h2>How many product pages state a thickness?</h2>
<p><strong>15 of 882 listings state a thickness, and 867 do not.</strong> The thickness row is therefore a field to check on the individual listing, not a value to assume for every <a href="/floor-liners/">3D TPE floor liner</a> or <a href="/trunk-mats/">cargo liner</a>. A blank row does not supply a number; ask the factory to confirm the thickness for the exact listing and sample.</p>
<div class="tbl"><table class="specs"><tr><td style="background:var(--card2);color:var(--accent);font-weight:600">Thickness as printed</td><td style="background:var(--card2);color:var(--t2)">Listings</td></tr><tr><td>3.5 mm</td><td>8</td></tr><tr><td>5 mm</td><td>4</td></tr><tr><td>3 mm</td><td>2</td></tr><tr><td>2 mm</td><td>1</td></tr><tr><td>Thickness stated</td><td>15</td></tr><tr><td>Not stated</td><td>867</td></tr><tr><td>All listings</td><td>882</td></tr></table></div>

<h2>Which thickness values appear in the catalogue?</h2>
<p>Four exact values appear. <strong>3.5 mm is the most common at eight listings</strong>, followed by <strong>5 mm at four</strong>, <strong>3 mm at two</strong> and <strong>2 mm at one</strong>. These are the strings printed in the listing data; they are not a calculated average or a replacement for a sample check.</p>

<h2>Which product categories state thickness most often?</h2>
<p>The 15 stated values are spread across three categories. <strong>3D TPE Floor Liners account for eight</strong>, <strong>Trunk Mats &amp; Cargo Liners for five</strong>, and <strong>All-Weather Floor Mats for two</strong>. No double-layer listing in the current data states a thickness.</p>
<div class="tbl"><table class="specs"><tr><td style="background:var(--card2);color:var(--accent);font-weight:600">Category</td><td style="background:var(--card2);color:var(--t2)">Listings stating thickness</td><td style="background:var(--card2);color:var(--t2)">Values shown</td></tr><tr><td><a href="/floor-liners/">3D TPE Floor Liners</a></td><td>8</td><td>3.5 mm (5), 3 mm (2), 5 mm (1)</td></tr><tr><td><a href="/trunk-mats/">Trunk Mats &amp; Cargo Liners</a></td><td>5</td><td>5 mm (2), 3.5 mm (2), 2 mm (1)</td></tr><tr><td><a href="/all-weather-mats/">All-Weather Floor Mats</a></td><td>2</td><td>5 mm (1), 3.5 mm (1)</td></tr><tr><td>Double-Layer Mats</td><td>0</td><td>None stated</td></tr><tr><td>All categories</td><td>15</td><td>Four exact values</td></tr></table></div>

<h2>Does a thickness row confirm the vehicle fit?</h2>
<p>No. The row reports a material dimension when the listing states one; the fitment row names the vehicle information separately. For example, the catalogue has a <a href="/products/changan-cs75-floor-liners-2/">Changan CS75 listing</a> that states 3.5 mm and a <a href="/products/nissan-kicks-trunk-mats/">Nissan KICKS cargo liner</a> that states 5 mm, but those thickness values do not replace the model, year or position checks on the respective pages.</p>

<h2>What should an importer request when thickness is blank?</h2>
<p>Request the thickness for the exact product and position, then ask for it to be confirmed against the sample and purchase-order wording. That is necessary here because <strong>867 listings do not print a thickness</strong>. Keep the quoted unit, MOQ and fitment details with the thickness response so the comparison stays tied to the listing you intend to buy.</p>

<p style="color:var(--t3);font-size:.78rem">Counts read from the product data on 19 December 2026. The four stated values total 15 listings; the remaining 867 listings do not state a thickness.</p>'''
item = {'slug': slug, 'title': title, 'desc': desc, 'kind': 'Sourcing', 'date': '2026-12-19', 'body': body}
data.append(item)
path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('appended', slug, 'articles', len(data), 'title_len', len(title), 'desc_len', len(desc))
