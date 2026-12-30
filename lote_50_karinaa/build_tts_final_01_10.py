from pathlib import Path
import json
import re

root = Path(__file__).parent
text = (root / 'roteiros_finais_01_10.md').read_text(encoding='utf-8')
items = []
for match in re.finditer(r'^## (\d{2}) — ([^\n]+)\n\n(.*?)(?=\n## |\Z)', text, re.M | re.S):
    n = int(match.group(1))
    narration = ' '.join(match.group(3).split())
    wc = len(re.findall(r'\b[\wÀ-ÿ]+\b', narration))
    if not 145 <= wc <= 175:
        raise SystemExit(f'{n:02}: {wc} words')
    sentences = [x.strip() for x in re.split(r'(?<=[.!?])\s+', narration) if x.strip()]
    items.append({'slug': f'karinaa_{n:02}', 'title': match.group(2),
                  'lines': [{'speech': line} for line in sentences]})
if [x['slug'] for x in items] != [f'karinaa_{i:02}' for i in range(1,11)]:
    raise SystemExit('expected final scripts 01-10')
(root/'tts_final_01_10.json').write_text(json.dumps({'items':items},ensure_ascii=False,indent=2),encoding='utf-8')
print('final tts input',len(items))
