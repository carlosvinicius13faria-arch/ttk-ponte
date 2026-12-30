# Lote Karinaa 50

Objetivo aprovado pelo Owner: 50 vídeos diferentes para público com mais de 35 anos, misturando memórias dos anos 80/90 e curiosidades de casa. Karinaa é a protagonista. Para este lote, o Owner escolheu **cerca de 69 s por vídeo**, duração do Vídeo Mestre; esta instrução específica prevalece sobre a duração geral de 30–35 s do Prompt Mestre.

## Sequência de produção

Para cada ID, seguir `vault/01-Metodologia/Metodologia-de-Trabalho.md`:

1. Conferir briefing, expandir a sinopse curta para narração de cerca de 150–170 palavras e verificar fatos que precisem de fonte.
2. Definir cerca de 23 cenas, como no Vídeo Mestre, com gestos únicos da Karinaa ligados à fala. Preparar fundos e recursos originais.
3. Gerar voz pt-BR-AntonioNeural, áudio original, elementos visuais e legendas.
4. Renderizar MP4 H.264/AAC 720×1280 ou maior, 30 fps, cerca de 69 s.
5. Revisar o filme completo, som, legendas, cortes, movimento e ausência de repetição. Corrigir falhas específicas.
6. Registrar arquivo, hash, parâmetros, custo conhecido e estado no manifesto; só publicação após aprovação da versão final.

## Estado real

- `briefs.md`: 50 propostas de histórias, IDs 01–50.
- `roteiros_01_25.md` e `roteiros_26_50.md`: 50 **sinopses curtas** de 60–75 palavras. Ainda não são narrações de 69 s.
- `roteiros_finais_01_10.md`: dez narrações completas para cerca de 69 s, com 145–155 palavras cada. Os fatos domésticos ainda precisam de conferência editorial antes da publicação.
- `voice/karinaa_01` a `voice/karinaa_10`: voz pt-BR-AntonioNeural, legendas por palavra e relatórios locais. O gerador de voz usa as narrações completas.
- `manifesto.json`: um episódio em prévia incompleta de 50 s, nove com voz pronta, quarenta em briefing. **Nenhum MP4 passou pela revisão visual final.**
- O primeiro render da locadora reutilizou recortes e poses do vídeo da chuva; foi reprovado e movido para `videotik/Lote Karinaa 50/Rascunhos`. Um segundo render usa cenas completas e imagens inéditas, mas ainda é rascunho porque o enquadramento cortou gestos e o movimento da personagem não atende ao padrão.
- Uma terceira tentativa, aprovada pelo Owner como direção de movimento, usa cenas animadas com a Karinaa integrada. Os trechos disponíveis formam `videotik/Lote Karinaa 50/Rascunhos/locadora_animada_previa_50s.mp4`, com voz e legendas. São 50 s de **prévia**, não o episódio de 69 s. O serviço de animação passou a exigir assinatura Pro ao solicitar o trecho seguinte; a tentativa bloqueada não teve cobrança. Detalhes em `preview_01.md`.
- Padrão visual aprovado: `videos-mestre/cheiro-de-chuva-karinaa-v7.mp4`.

Próximo passo: completar os 19 s restantes com animação contextual da Karinaa, sincronizar as ações com a narração e revisar o episódio 01 inteiro antes de chamá-lo de final. O prazo solicitado de 14h locais em 2026-12-30 passou sem dez MP4s aprováveis; não contar roteiros, vozes ou prévias como vídeos entregues.
