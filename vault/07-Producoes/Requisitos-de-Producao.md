---
title: "Requisitos de produção"
tags: [producoes]
tipo: referencia
camada: producoes
atualizado: 2026-12-30
status: confirmado
fonte: arquivo-roteiro
---

# Requisitos de produção

Requisitos documentados no [prompt mestre](../../roteiro). A confirmação se refere à existência dos requisitos.

| Critério | Parâmetro |
|---|---|
| Duração | 30 a 35 s |
| Narração | 60 a 75 palavras; frases de 4 a 8 palavras |
| Gancho | Primeiros 1,5 s |
| Cenas | 14 a 16, cerca de 2 s; pelo menos 12 trocas verificadas |
| Vídeo | MP4 H.264, 9:16, 30 fps, mínimo 720 × 1280, preferencialmente 1080 × 1920 |
| Áudio | AAC, narração e trilha audíveis; impactos nas trocas |
| Legendas | Queimadas, sincronizadas, legíveis e revisadas |
| Publicação | Legenda até 100 caracteres e 3 hashtags |

## Padrão visual acrescentado pelo Owner

- Karinaa, personagem original aprovada no teste de “cheiro de chuva”, é a protagonista dos próximos vídeos. Usar [[Karinaa-Identidade-Visual]] e `karinaa_referencia.webp` para manter rosto e roupa consistentes; colocá-la em movimento e em ações que expliquem o contexto, com gestos, olhar e boca sincronizada quando estiver apresentando. Não usar só retrato parado ou a mesma pose repetida.
- Cada aparição da Karinaa deve ter gesto e movimento próprios, sem reciclar pose, alternar imagens estáticas em ciclo ou cortar rápido demais para fingir animação. Manter ação contínua e legível ao longo da fala; revisar o vídeo inteiro para encontrar repetição perceptível.
- Planejar gesto, olhar e deslocamento para o fato narrado em cada cena. A personagem e o ambiente precisam mostrar o mesmo objeto, processo ou reação que a voz descreve.
- Dar à Karinaa a maior parte do tempo de tela e presença na maioria das cenas. Reservar cenas sem a personagem para demonstrações que precisem do quadro completo.
- Integrar personagem e ambiente: movimento de câmera conjunto, contato com o chão ou objetos, sombra, luz e oclusão coerentes; evitar aparência de recorte colado ou flutuando. Fazer as transições entre cenas sustentarem a continuidade do vídeo.
- Instanciar ativos, materiais e componentes para manter consistência entre cenas.
- Aplicar materiais PBR com textura e iluminação coerentes, mesmo quando a direção de arte for estilizada.
- Incluir reflexo planar quando houver superfície reflexiva pertinente à ação.
- Usar brilho emissivo e luz volumétrica com fonte e função visuais claras.
- Fazer correção de cor no MP4 final e revisar a legibilidade em tela de celular.
- Remover setas, círculos e formas soltas sem função narrativa; não deixar molduras cobrirem o assunto.
- Em vídeos 2D, aplicar equivalentes visuais em camadas sem trocar a direção de arte por modelagem 3D.

Inspecionar movimento, deformações, repetição, loop ou pergunta final, fatos científicos e integridade do áudio. Usar ferramenta de análise do arquivo exportado para validar resolução, duração, codec, fps e áudio; revisar visualmente cenas e sincronismo. Corrigir apenas os pontos com falha quando possível.

Registrar evidência por vídeo usando [[Template-Producao]].
