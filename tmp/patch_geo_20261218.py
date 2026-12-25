from pathlib import Path
p=Path('../generate.py')
s=p.read_text(encoding='utf-8')
marker=' }\n\n\ndef geo_lead(v, prods):'
assert marker in s, repr(s[s.index('def geo_lead')-30:s.index('def geo_lead')+20])
addition='''     },
     # 2026-12-18 GEO batch: ordinal 351, single-listing pages sorted by slug,
     # start = (351 * 3) % 296 = 165. Facts are read from each page's listing.
     "kia-sonet": {
         "definition": (
             "The Kia Sonet page carries one 3D TPE floor-liner listing in the 3D TPE "
             "Floor Liners category: it is quoted at $13-20/set with a one-set minimum, "
             "and the listing says both left- and right-hand drive versions can be tooled."),
         "qa": ("Does the Kia Sonet page state a model year?",
                "No. The catalogue says to confirm the model year, and the page records no "
                "year range, body type or drive side for the Kia Sonet. Its single listing "
                "is $13-20/set with a minimum order of 1 set, so send the exact year and "
                "drive side for mould confirmation before ordering."),
     },
     "kia-soul": {
         "definition": (
             "The Kia Soul page carries one 3D TPE floor-liner listing in the 3D TPE Floor "
             "Liners category: it is a 4-piece set priced at $22-30/set with a one-set "
             "minimum, and the page records LHD in its fitment fields."),
         "qa": ("How many pieces are in the Kia Soul set?",
                "Four pieces. The listing states a 4-piece set and the page records LHD in "
                "the Drive side field. It does not state a model year, so confirm the year "
                "before the mould is approved."),
     },
     "kia-sportage-2017-2022": {
         "definition": (
             "The Kia Sportage 2017-2022 page carries one TPE cargo liner listing in the "
             "Trunk Mats & Cargo Liners category: it is quoted at $21-23/set with a "
             "one-set minimum and its coverage row reads cargo-area coverage, raised lip."),
         "qa": ("Does this page cover the footwells or the cargo area?",
                "The cargo area. The single listing is a trunk mat / cargo liner with the "
                "coverage row 'Cargo-area coverage, raised lip'; no footwell liner is listed "
                "on this page. The catalogue records 2017-2022 for the entry, matching the "
                "page's year field."),
     },

  }\n\n\ndef geo_lead(v, prods):'''
s=s.replace(marker, addition, 1)
p.write_text(s, encoding='utf-8', newline='')
print('patched geo entries: 3')
