from pathlib import Path
import json
import re

root = Path(__file__).parent
briefs = (root / 'briefs.md').read_text(encoding='utf-8')
titles = {}
for line in briefs.splitlines():
    match = re.match(r'^\| (\d{2}) \| ([^|]+) \|', line)
    if match:
        titles[int(match.group(1))] = match.group(2).strip()
videos = []
for number in range(1, 51):
    if number not in titles:
        raise SystemExit(f'missing brief {number}')
    videos.append({
        'id': f'karinaa-{number:02}',
        'title': titles[number],
        'phase': 'previsualizacao_incompleta' if number == 1 else ('voz_pronta' if number <= 10 else 'briefing'),
        'synopsis': f'roteiros_{"01_25" if number <= 25 else "26_50"}.md#{number:02}',
        'narration': 'roteiros_finais_01_10.md' if number <= 10 else None,
        'visual': None,
        'voice': f'voice/karinaa_{number:02}/voz_mix.wav' if number <= 10 else None,
        'render': None,
        'preview': 'Rascunhos/locadora_animada_previa_50s.mp4' if number == 1 else None,
        'validation': None,
        'visual_gate': 'pendente: cenas ineditas, personagem integrada, acao animada ligada a narracao',
        'publication': 'nao_autorizada',
    })
(root / 'manifesto.json').write_text(json.dumps({'batch':'karinaa-50','videos':videos},ensure_ascii=False,indent=2),encoding='utf-8')
print('manifested',len(videos))
