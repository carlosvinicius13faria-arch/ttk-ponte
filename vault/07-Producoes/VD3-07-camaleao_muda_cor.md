---
title: "VD3 07 | O camaleão não é tinta viva"
tags: [producoes, vd3]
tipo: producao
camada: producoes
atualizado: 2026-12-30
status: validado-tecnicamente
fonte: pedido-direto-do-owner
---

# VD3 07 | O camaleão não é tinta viva

## Identificação e roteiro
- Tema: `camaleao_muda_cor`. Novo vídeo; não substitui os anteriores.
- Roteiro: [scripts_b.json](../../vd3_build/scripts_b.json), 23 frases; gancho falado com linguagem informal.
- Legenda de postagem: Camaleão muda de cor por quê? 🦎 #ciencia #curiosidades #esseabsurdo
- Comentário fixado: Você achava que era só camuflagem?

## Cenas, prompts e ferramentas
- Prompts visuais: [image_prompts.json](../../vd3_build/image_prompts.json); sequência final em [render_batch.py](../../vd3_build/render_batch.py).
- Mídia local: `vd3_build/assets/camaleao_muda_cor/`; imagens 3D geradas para este tema, com movimento de câmera e 13 planos.
- Narração: Edge TTS `pt-BR-AntonioNeural`, taxa +4%, pitch -2 Hz; voz ajustada para 68,5 s dentro do vídeo de 70 s.
- Trilha: arquivo local `videotik_retomada/video_novo_09_raios/trilha_impactos.wav`, em volume baixo sob a voz.

## Arquivo final e validação
- Arquivo de entrega: `C:/Users/Bruno/Desktop/vd3/07_camaleao_muda_cor.mp4`.
- Cópia de produção: `vd3_build/renders/07_camaleao_muda_cor.mp4` (fora do Git).
- SHA-256: `403ea499c850990a145ab6b7957e6ca138f85ac7f99a30730acbbdae9a60e8d9`.
- Medido: 70 s; 720 × 1280; 30 fps; H.264/AAC; 13 planos e 12 cortes.
- Áudio: decodificação integral sem erro; 0 trechos mudos acima de 300 ms no limiar de -55 dB.
- Legendas: queimadas no MP4; amostragem visual de 7 quadros em `vd3_build/reviews/07_camaleao_muda_cor.jpg`.
- Post: 67 caracteres e 3 hashtags.
- Auditoria: [qa_batch.json](../../vd3_build/qa_batch.json).
- Custo monetário das ferramentas: não informado. Publicação e métricas: pendentes de decisão do Owner.

## Fontes para os fatos
- https://www.unige.ch/medias/en/2015/cdp150310-en
- https://www.nature.com/articles/ncomms7368
- https://nationalzoo.si.edu/animals/mellers-chameleon?qt-learn_more_about_the_animal=1
