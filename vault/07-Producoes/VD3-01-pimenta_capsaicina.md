---
title: "VD3 01 | Por que pimenta queima sem esquentar?"
tags: [producoes, vd3]
tipo: producao
camada: producoes
atualizado: 2026-12-30
status: validado-tecnicamente
fonte: pedido-direto-do-owner
---

# VD3 01 | Por que pimenta queima sem esquentar?

## Identificação e roteiro
- Tema: `pimenta_capsaicina`. Novo vídeo; não substitui os anteriores.
- Roteiro: [scripts_a.json](../../vd3_build/scripts_a.json), 23 frases; gancho falado com linguagem informal.
- Legenda de postagem: Pimenta esquenta mesmo ou engana seu cérebro? 🌶️ #curiosidades #ciencia #pimenta
- Comentário fixado: Qual pimenta já te fez procurar leite correndo?

## Cenas, prompts e ferramentas
- Prompts visuais: [image_prompts.json](../../vd3_build/image_prompts.json); sequência final em [render_batch.py](../../vd3_build/render_batch.py).
- Mídia local: `vd3_build/assets/pimenta_capsaicina/`; imagens 3D geradas para este tema, com movimento de câmera e 13 planos.
- Narração: Edge TTS `pt-BR-AntonioNeural`, taxa +4%, pitch -2 Hz; voz ajustada para 68,5 s dentro do vídeo de 70 s.
- Trilha: arquivo local `videotik_retomada/video_novo_09_raios/trilha_impactos.wav`, em volume baixo sob a voz.

## Arquivo final e validação
- Arquivo de entrega: `C:/Users/Bruno/Desktop/vd3/01_pimenta_capsaicina.mp4`.
- Cópia de produção: `vd3_build/renders/01_pimenta_capsaicina.mp4` (fora do Git).
- SHA-256: `75a1b6b8bd5416216c4d528b0b075d8e2de540e3914a4c1fe8117df9ab62b185`.
- Medido: 70 s; 720 × 1280; 30 fps; H.264/AAC; 13 planos e 12 cortes.
- Áudio: decodificação integral sem erro; 0 trechos mudos acima de 300 ms no limiar de -55 dB.
- Legendas: queimadas no MP4; amostragem visual de 7 quadros em `vd3_build/reviews/01_pimenta_capsaicina.jpg`.
- Post: 80 caracteres e 3 hashtags.
- Auditoria: [qa_batch.json](../../vd3_build/qa_batch.json).
- Custo monetário das ferramentas: não informado. Publicação e métricas: pendentes de decisão do Owner.

## Fontes para os fatos
- https://pmc.ncbi.nlm.nih.gov/articles/PMC8643385/
- https://pubmed.ncbi.nlm.nih.gov/36510373/
- https://pmc.ncbi.nlm.nih.gov/articles/PMC6620146/
