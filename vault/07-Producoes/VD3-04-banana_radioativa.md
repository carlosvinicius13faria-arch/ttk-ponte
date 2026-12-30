---
title: "VD3 04 | Sua banana é radioativa?"
tags: [producoes, vd3]
tipo: producao
camada: producoes
atualizado: 2026-12-30
status: validado-tecnicamente
fonte: pedido-direto-do-owner
---

# VD3 04 | Sua banana é radioativa?

## Identificação e roteiro
- Tema: `banana_radioativa`. Novo vídeo; não substitui os anteriores.
- Roteiro: [scripts_a.json](../../vd3_build/scripts_a.json), 23 frases; gancho falado com linguagem informal.
- Legenda de postagem: Banana tem K-40. A dose é minúscula. Pode comer de boa. 🍌 #curiosidades #ciencia #banana
- Comentário fixado: Você sabia que outros alimentos também têm radioatividade natural?

## Cenas, prompts e ferramentas
- Prompts visuais: [image_prompts.json](../../vd3_build/image_prompts.json); sequência final em [render_batch.py](../../vd3_build/render_batch.py).
- Mídia local: `vd3_build/assets/banana_radioativa/`; imagens 3D geradas para este tema, com movimento de câmera e 13 planos.
- Narração: Edge TTS `pt-BR-AntonioNeural`, taxa +4%, pitch -2 Hz; voz ajustada para 68,5 s dentro do vídeo de 70 s.
- Trilha: arquivo local `videotik_retomada/video_novo_09_raios/trilha_impactos.wav`, em volume baixo sob a voz.
- Correção editorial: Corte da banana substituído para evitar a aparência falsa de cristais.

## Arquivo final e validação
- Arquivo de entrega: `C:/Users/Bruno/Desktop/vd3/04_banana_radioativa.mp4`.
- Cópia de produção: `vd3_build/renders/04_banana_radioativa.mp4` (fora do Git).
- SHA-256: `0135b0b3b2fd6de00d2557e1a0c0525a8270b6e64079e7f3dc800a71026d85b7`.
- Medido: 70 s; 720 × 1280; 30 fps; H.264/AAC; 13 planos e 12 cortes.
- Áudio: decodificação integral sem erro; 0 trechos mudos acima de 300 ms no limiar de -55 dB.
- Legendas: queimadas no MP4; amostragem visual de 7 quadros em `vd3_build/reviews/04_banana_radioativa.jpg`.
- Post: 88 caracteres e 3 hashtags.
- Auditoria: [qa_batch.json](../../vd3_build/qa_batch.json).
- Custo monetário das ferramentas: não informado. Publicação e métricas: pendentes de decisão do Owner.

## Fontes para os fatos
- https://www.epa.gov/radtown/natural-radioactivity-food
