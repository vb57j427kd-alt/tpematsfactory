from pathlib import Path
s=Path('../generate.py').read_text(encoding='utf-8')
pos=s.index('     # 2026-12-18 GEO batch:')
print(repr(s[pos-80:pos+30]))
print(repr(s[s.index('def geo_lead')-30:s.index('def geo_lead')+20]))
