from pathlib import Path
import re

path = Path(__file__).parent / 'roteiros_finais_01_10.md'
text = path.read_text(encoding='utf-8')
scripts = [(int(n), len(body.split())) for n, body in re.findall(r'^## (\d{2}) —[^\n]*\n\n(.*?)(?=\n## |\Z)', text, re.M | re.S)]
print('scripts', len(scripts))
print('word_counts', scripts)
print('outside_145_175', [(n, w) for n, w in scripts if w < 145 or w > 175])
