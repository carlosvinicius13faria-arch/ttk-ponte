---
title: "VD3 05 | Como a dioneia captura insetos?"
tags: [producoes, vd3]
tipo: producao
camada: producoes
atualizado: 2026-12-30
status: validado-tecnicamente
fonte: pedido-direto-do-owner
---

# VD3 05 | Como a dioneia captura insetos?

## Identificação e roteiro
- Tema: `dioneia`. Novo vídeo; não substitui os anteriores.
- Roteiro: [scripts_a.json](../../vd3_build/scripts_a.json), 23 frases; gancho falado com linguagem informal.
- Legenda de postagem: Dioneia caça com folhas e sensores. 🌱 #curiosidades #ciencia #plantacarnivora
- Comentário fixado: Você teria coragem de deixar uma mosca pousar nela?

## Cenas, prompts e ferramentas
- Prompts visuais: [image_prompts.json](../../vd3_build/image_prompts.json); sequência final em [render_batch.py](../../vd3_build/render_batch.py).
- Mídia local: `vd3_build/assets/dioneia/`; imagens 3D geradas para este tema, com movimento de câmera e 13 planos.
- Narração: Edge TTS `pt-BR-AntonioNeural`, taxa +4%, pitch -2 Hz; voz ajustada para 68,5 s dentro do vídeo de 70 s.
- Trilha: arquivo local `videotik_retomada/video_novo_09_raios/trilha_impactos.wav`, em volume baixo sob a voz.

## Arquivo final e validação
- Arquivo de entrega: `C:/Users/Bruno/Desktop/vd3/05_dioneia.mp4`.
- Cópia de produção: `vd3_build/renders/05_dioneia.mp4` (fora do Git).
- SHA-256: `4225e2448e9c7ebf6c8b8640d97e0714e5845475be11cd10f2dabc7717dc0aba`.
- Medido: 70 s; 720 × 1280; 30 fps; H.264/AAC; 13 planos e 12 cortes.
- Áudio: decodificação integral sem erro; 0 trechos mudos acima de 300 ms no limiar de -55 dB.
- Legendas: queimadas no MP4; amostragem visual de 7 quadros em `vd3_build/reviews/05_dioneia.jpg`.
- Post: 77 caracteres e 3 hashtags.
- Auditoria: [qa_batch.json](../../vd3_build/qa_batch.json).
- Custo monetário das ferramentas: não informado. Publicação e métricas: pendentes de decisão do Owner.

## Fontes para os fatos
- https://www.botanicgardens.org/blog/hungry-hungry-houseplants
- https://www.kew.org/plants/venus-flytrap
- https://www.fws.gov/species/venus-fly-trap-dionaea-muscipula
- https://ib.berkeley.edu/labs/martin/papers/Davis2019AmNat.pdf
