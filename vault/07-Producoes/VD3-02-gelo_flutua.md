---
title: "VD3 02 | Por que o gelo flutua?"
tags: [producoes, vd3]
tipo: producao
camada: producoes
atualizado: 2026-12-30
status: validado-tecnicamente
fonte: pedido-direto-do-owner
---

# VD3 02 | Por que o gelo flutua?

## Identificação e roteiro
- Tema: `gelo_flutua`. Novo vídeo; não substitui os anteriores.
- Roteiro: [scripts_a.json](../../vd3_build/scripts_a.json), 23 frases; gancho falado com linguagem informal.
- Legenda de postagem: Um cubo de gelo explica por que lagos não congelam do fundo pra cima. 🧊 #curiosidades #ciencia #agua
- Comentário fixado: Você já tinha pensado que o gelo protege a água de baixo?

## Cenas, prompts e ferramentas
- Prompts visuais: [image_prompts.json](../../vd3_build/image_prompts.json); sequência final em [render_batch.py](../../vd3_build/render_batch.py).
- Mídia local: `vd3_build/assets/gelo_flutua/`; imagens 3D geradas para este tema, com movimento de câmera e 13 planos.
- Narração: Edge TTS `pt-BR-AntonioNeural`, taxa +4%, pitch -2 Hz; voz ajustada para 68,5 s dentro do vídeo de 70 s.
- Trilha: arquivo local `videotik_retomada/video_novo_09_raios/trilha_impactos.wav`, em volume baixo sob a voz.

## Arquivo final e validação
- Arquivo de entrega: `C:/Users/Bruno/Desktop/vd3/02_gelo_flutua.mp4`.
- Cópia de produção: `vd3_build/renders/02_gelo_flutua.mp4` (fora do Git).
- SHA-256: `e9d5b3960154e81cb7aa2875a28ae28f29a68e290b81fa22dbfc11e0b95b0460`.
- Medido: 70 s; 720 × 1280; 30 fps; H.264/AAC; 13 planos e 12 cortes.
- Áudio: decodificação integral sem erro; 0 trechos mudos acima de 300 ms no limiar de -55 dB.
- Legendas: queimadas no MP4; amostragem visual de 7 quadros em `vd3_build/reviews/02_gelo_flutua.jpg`.
- Post: 100 caracteres e 3 hashtags.
- Auditoria: [qa_batch.json](../../vd3_build/qa_batch.json).
- Custo monetário das ferramentas: não informado. Publicação e métricas: pendentes de decisão do Owner.

## Fontes para os fatos
- https://www.usgs.gov/water-science-school/science/water-density
- https://assets.science.nasa.gov/content/dam/science/esd/eo/eokids/wp-content/uploads/sites/6/2020/03/25_Sea-Ice_508.pdf
