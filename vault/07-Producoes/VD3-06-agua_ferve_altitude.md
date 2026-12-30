---
title: "VD3 06 | Água fervendo na montanha"
tags: [producoes, vd3]
tipo: producao
camada: producoes
atualizado: 2026-12-30
status: validado-tecnicamente
fonte: pedido-direto-do-owner
---

# VD3 06 | Água fervendo na montanha

## Identificação e roteiro
- Tema: `agua_ferve_altitude`. Novo vídeo; não substitui os anteriores.
- Roteiro: [scripts_b.json](../../vd3_build/scripts_b.json), 23 frases; gancho falado com linguagem informal.
- Legenda de postagem: Água fervendo na montanha cozinha mais devagar? 🏔️ #ciencia #curiosidades #esseabsurdo
- Comentário fixado: Você já cozinhou em lugar alto?

## Cenas, prompts e ferramentas
- Prompts visuais: [image_prompts.json](../../vd3_build/image_prompts.json); sequência final em [render_batch.py](../../vd3_build/render_batch.py).
- Mídia local: `vd3_build/assets/agua_ferve_altitude/`; imagens 3D geradas para este tema, com movimento de câmera e 13 planos.
- Narração: Edge TTS `pt-BR-AntonioNeural`, taxa +4%, pitch -2 Hz; voz ajustada para 68,5 s dentro do vídeo de 70 s.
- Trilha: arquivo local `videotik_retomada/video_novo_09_raios/trilha_impactos.wav`, em volume baixo sob a voz.
- Correção editorial: Storyboard extra da panela de pressão para acompanhar a virada do roteiro.

## Arquivo final e validação
- Arquivo de entrega: `C:/Users/Bruno/Desktop/vd3/06_agua_ferve_altitude.mp4`.
- Cópia de produção: `vd3_build/renders/06_agua_ferve_altitude.mp4` (fora do Git).
- SHA-256: `1b7f17ede66f6b9164569371920c4d1b6ff8d30090a94159a4b07ec2fdd8b645`.
- Medido: 70 s; 720 × 1280; 30 fps; H.264/AAC; 13 planos e 12 cortes.
- Áudio: decodificação integral sem erro; 0 trechos mudos acima de 300 ms no limiar de -55 dB.
- Legendas: queimadas no MP4; amostragem visual de 7 quadros em `vd3_build/reviews/06_agua_ferve_altitude.jpg`.
- Post: 86 caracteres e 3 hashtags.
- Auditoria: [qa_batch.json](../../vd3_build/qa_batch.json).
- Custo monetário das ferramentas: não informado. Publicação e métricas: pendentes de decisão do Owner.

## Fontes para os fatos
- https://www.usgs.gov/observatories/yvo/news/how-hot-are-yellowstones-boiling-waters-some-are-hotter-others
- https://chem.libretexts.org/Bookshelves/Physical_and_Theoretical_Chemistry_Textbook_Maps/Supplemental_Modules_%28Physical_Properties_of_Matter/States_of_Matter/Phase_Transitions/Boiling
