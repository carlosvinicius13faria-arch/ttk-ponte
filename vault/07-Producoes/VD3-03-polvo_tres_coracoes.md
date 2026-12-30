---
title: "VD3 03 | Por que o polvo tem três corações?"
tags: [producoes, vd3]
tipo: producao
camada: producoes
atualizado: 2026-12-30
status: validado-tecnicamente
fonte: pedido-direto-do-owner
---

# VD3 03 | Por que o polvo tem três corações?

## Identificação e roteiro
- Tema: `polvo_tres_coracoes`. Novo vídeo; não substitui os anteriores.
- Roteiro: [scripts_a.json](../../vd3_build/scripts_a.json), 23 frases; gancho falado com linguagem informal.
- Legenda de postagem: Três corações, sangue azul e um polvo trabalhando sem parar. 🐙 #curiosidades #ciencia #polvo
- Comentário fixado: Qual detalhe do polvo te surpreendeu mais?

## Cenas, prompts e ferramentas
- Prompts visuais: [image_prompts.json](../../vd3_build/image_prompts.json); sequência final em [render_batch.py](../../vd3_build/render_batch.py).
- Mídia local: `vd3_build/assets/polvo_tres_coracoes/`; imagens 3D geradas para este tema, com movimento de câmera e 13 planos.
- Narração: Edge TTS `pt-BR-AntonioNeural`, taxa +4%, pitch -2 Hz; voz ajustada para 68,5 s dentro do vídeo de 70 s.
- Trilha: arquivo local `videotik_retomada/video_novo_09_raios/trilha_impactos.wav`, em volume baixo sob a voz.

## Arquivo final e validação
- Arquivo de entrega: `C:/Users/Bruno/Desktop/vd3/03_polvo_tres_coracoes.mp4`.
- Cópia de produção: `vd3_build/renders/03_polvo_tres_coracoes.mp4` (fora do Git).
- SHA-256: `0dd4b0ff92deadad5156f2172da341f9d3e881c39339a2d8e5131490814569b1`.
- Medido: 70 s; 720 × 1280; 30 fps; H.264/AAC; 13 planos e 12 cortes.
- Áudio: decodificação integral sem erro; 0 trechos mudos acima de 300 ms no limiar de -55 dB.
- Legendas: queimadas no MP4; amostragem visual de 7 quadros em `vd3_build/reviews/03_polvo_tres_coracoes.jpg`.
- Post: 92 caracteres e 3 hashtags.
- Auditoria: [qa_batch.json](../../vd3_build/qa_batch.json).
- Custo monetário das ferramentas: não informado. Publicação e métricas: pendentes de decisão do Owner.

## Fontes para os fatos
- https://ocean.si.edu/ocean-life/invertebrates/octopuses-squids-and-relatives
- https://insider.si.edu/2016/03/ghost-octopod-shows-little-know-deep-sea-life/
- https://gab.wallawalla.edu/~kirt.onthank/can-octopuses-breathe-air.html
