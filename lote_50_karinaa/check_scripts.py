from pathlib import Path
import re

root = Path(__file__).parent
scripts = {}
for file in (root / 'roteiros_01_25.md', root / 'roteiros_26_50.md'):
    content = file.read_text(encoding='utf-8')
    for match in re.finditer(r'^## (\d{2}) — [^\n]+\n\n(.*?)(?=\n## |\Z)', content, re.M | re.S):
        number = int(match.group(1))
        words = re.findall(r"\b[\wÀ-ÿ]+\b", match.group(2))
        if number in scripts:
            raise SystemExit(f'duplicated script {number}')
        scripts[number] = len(words)
print('scripts', len(scripts))
print('missing', sorted(set(range(1, 51)) - set(scripts)))
print('outside_60_75', [(n, w) for n, w in sorted(scripts.items()) if w < 60 or w > 75])
