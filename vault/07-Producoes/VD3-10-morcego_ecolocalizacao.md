---
title: "VD3 10 | O morcego enxerga com som"
tags: [producoes, vd3]
tipo: producao
camada: producoes
atualizado: 2026-12-30
status: validado-tecnicamente
fonte: pedido-direto-do-owner
---

# VD3 10 | O morcego enxerga com som

## Identificação e roteiro
- Tema: `morcego_ecolocalizacao`. Novo vídeo; não substitui os anteriores.
- Roteiro: [scripts_b.json](../../vd3_build/scripts_b.json), 23 frases; gancho falado com linguagem informal.
- Legenda de postagem: Morcego não é cego e ainda tem sonar. 🦇 #ciencia #curiosidades #esseabsurdo
- Comentário fixado: Você sabia que eles enxergam?

## Cenas, prompts e ferramentas
- Prompts visuais: [image_prompts.json](../../vd3_build/image_prompts.json); sequência final em [render_batch.py](../../vd3_build/render_batch.py).
- Mídia local: `vd3_build/assets/morcego_ecolocalizacao/`; imagens 3D geradas para este tema, com movimento de câmera e 13 planos.
- Narração: Edge TTS `pt-BR-AntonioNeural`, taxa +4%, pitch -2 Hz; voz ajustada para 68,5 s dentro do vídeo de 70 s.
- Trilha: arquivo local `videotik_retomada/video_novo_09_raios/trilha_impactos.wav`, em volume baixo sob a voz.

## Arquivo final e validação
- Arquivo de entrega: `C:/Users/Bruno/Desktop/vd3/10_morcego_ecolocalizacao.mp4`.
- Cópia de produção: `vd3_build/renders/10_morcego_ecolocalizacao.mp4` (fora do Git).
- SHA-256: `558e9b6484d95e0578460c354b75ec5812fa34d7891874a9c92350d4fea5bbfd`.
- Medido: 70 s; 720 × 1280; 30 fps; H.264/AAC; 13 planos e 12 cortes.
- Áudio: decodificação integral sem erro; 0 trechos mudos acima de 300 ms no limiar de -55 dB.
- Legendas: queimadas no MP4; amostragem visual de 7 quadros em `vd3_build/reviews/10_morcego_ecolocalizacao.jpg`.
- Post: 75 caracteres e 3 hashtags.
- Auditoria: [qa_batch.json](../../vd3_build/qa_batch.json).
- Custo monetário das ferramentas: não informado. Publicação e métricas: pendentes de decisão do Owner.

## Fontes para os fatos
- https://www.nps.gov/subjects/bats/echolocation.htm
- https://www.nps.gov/articles/000/yuma-myotis.htm
