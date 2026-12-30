---
title: "Decisões da operação audiovisual"
tags: [evolucao, operacao-ia, governanca]
tipo: decisao
camada: evolucao
atualizado: 2026-12-30
status: confirmado
fonte: grilling-com-owner
---

# Decisões da operação audiovisual

Decisões aprovadas pelo Owner no grilling do TTK Ponte. A implementação será detalhada em [[Especificacao-Tecnica-MVP]].

| Tema | Decisão |
|---|---|
| Fonte central | Repositório GitHub, Vault e contratos operacionais compartilhados entre agentes. |
| Unidade | Lotes de vídeos simultâneos; cada vídeo tem ID, estado e responsável. |
| Agentes | Modelo híbrido, um agente responsável pelo vídeo completo, com especialistas quando necessário. |
| Fila | Autônoma, com possibilidade de atribuição manual; reserva exclusiva e centralizada. |
| Retomada | Sessões independentes em computadores distintos; reserva expira e outro agente retoma do último checkpoint. |
| Infraestrutura | Supabase Database para operação e Storage para artefatos compartilhados. |
| Sistema web | Monitoramento da operação, formalização e homologação de prompts; nenhuma execução disparada diretamente pelo painel. |
| Instruções | Modelos reutilizáveis e prompts preenchidos são homologados pelo Owner antes da missão. Mudança de escopo exige nova homologação. |
| Produção | Agentes produzem, corrigem e validam autonomamente no escopo aprovado. |
| Publicação | Aprovação explícita do Owner para a versão final do vídeo. |
| Finanças | Visão e controle de orçamento mensal e por lote; consumo discriminado por vídeo, ferramenta e tentativa. |
| Memória | Erros e tentativas no histórico da missão; agentes registram aprendizados reutilizáveis autonomamente no Vault. |
| Evolução | Novos padrões, temas e lotes podem ser propostos por agentes e precisam de homologação humana. |
| MVP | Lotes, vídeos, prompts/missões, fila/reservas, checkpoints, Storage, monitoramento de agentes/custos, revisão/aprovação e Vault. |

O controle de despesas é independente da homologação de escopo. Ampliar limites financeiros requer autorização do Owner. A publicação também depende da aprovação da versão exata revisada.

## Ciclo

Proposta → homologação → fila → produção → validação → aprovação de publicação → publicação → métricas → aprendizado → nova proposta.
