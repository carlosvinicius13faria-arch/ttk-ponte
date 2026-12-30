---
title: "VD3 08 | O pai cavalo marinho dá à luz"
tags: [producoes, vd3]
tipo: producao
camada: producoes
atualizado: 2026-12-30
status: validado-tecnicamente
fonte: pedido-direto-do-owner
---

# VD3 08 | O pai cavalo marinho dá à luz

## Identificação e roteiro
- Tema: `cavalo_marinho_macho`. Novo vídeo; não substitui os anteriores.
- Roteiro: [scripts_b.json](../../vd3_build/scripts_b.json), 23 frases; gancho falado com linguagem informal.
- Legenda de postagem: O pai cavalo marinho dá à luz. Sério. 🐠 #ciencia #curiosidades #esseabsurdo
- Comentário fixado: Quantos filhotes você achava que nasciam?

## Cenas, prompts e ferramentas
- Prompts visuais: [image_prompts.json](../../vd3_build/image_prompts.json); sequência final em [render_batch.py](../../vd3_build/render_batch.py).
- Mídia local: `vd3_build/assets/cavalo_marinho_macho/`; imagens 3D geradas para este tema, com movimento de câmera e 13 planos.
- Narração: Edge TTS `pt-BR-AntonioNeural`, taxa +4%, pitch -2 Hz; voz ajustada para 68,5 s dentro do vídeo de 70 s.
- Trilha: arquivo local `videotik_retomada/video_novo_09_raios/trilha_impactos.wav`, em volume baixo sob a voz.
- Correção editorial: Cena de cortejo substituída para evitar anatomia incorreta.

## Arquivo final e validação
- Arquivo de entrega: `C:/Users/Bruno/Desktop/vd3/08_cavalo_marinho_macho.mp4`.
- Cópia de produção: `vd3_build/renders/08_cavalo_marinho_macho.mp4` (fora do Git).
- SHA-256: `50ccbfb1e78c725459e6bb3528a05fa024ff1f480d58f8567297e2e8da47f250`.
- Medido: 70 s; 720 × 1280; 30 fps; H.264/AAC; 13 planos e 12 cortes.
- Áudio: decodificação integral sem erro; 0 trechos mudos acima de 300 ms no limiar de -55 dB.
- Legendas: queimadas no MP4; amostragem visual de 7 quadros em `vd3_build/reviews/08_cavalo_marinho_macho.jpg`.
- Post: 75 caracteres e 3 hashtags.
- Auditoria: [qa_batch.json](../../vd3_build/qa_batch.json).
- Custo monetário das ferramentas: não informado. Publicação e métricas: pendentes de decisão do Owner.

## Fontes para os fatos
- https://oceanservice.noaa.gov/facts/seahorse.html
- https://repository.library.noaa.gov/view/noaa/456/noaa_456_DS1.pdf
