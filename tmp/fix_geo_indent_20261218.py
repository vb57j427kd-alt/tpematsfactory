from pathlib import Path
p=Path('../generate.py')
s=p.read_text(encoding='utf-8')
old='     },\n     # 2026-12-18 GEO batch:'
assert s.count(old)==1
s=s.replace(old, '     # 2026-12-18 GEO batch:', 1)
start=s.index('     # 2026-12-18 GEO batch:')
end=s.index('\n\n  }\n\n\ndef geo_lead', start)
block=s[start:end]
block='\n'.join((line[1:] if line.startswith(' ') else line) for line in block.split('\n'))
s=s[:start]+block+s[end:]
p.write_text(s, encoding='utf-8', newline='')
print('fixed geo dict closure and indentation')
