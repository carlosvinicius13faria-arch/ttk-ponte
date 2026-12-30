---
title: "Estado do MVP Operação IA"
tags: [operacao-ia, mvp, engenharia]
tipo: evolucao
camada: metodologia
atualizado: 2026-12-30
status: confirmado
fonte: implementacao-e-testes-ttk
---

# Estado do MVP

Primeira implementação em React/TypeScript/Vite e Supabase, conforme [[Especificacao-Tecnica-MVP]]. Referência visual: [Shadcn Dashboard](https://github.com/shadcndashboard/shadcndashboard), MIT. Interface própria com menu lateral, tema escuro, indicadores, tabelas e estados vazios reais.

## Entregue e verificado

- Projeto Supabase `uegxfbrnkvphloedyszw`: 18 tabelas com RLS, Storage privado `ttk-production`, RPCs, Realtime e migrations versionadas.
- Cadastro por e-mail confirmado e papéis Owner/executor; Owner inicial autorizado no banco para o primeiro login. O painel permite autorizar/revogar executores.
- Reserva exclusiva de 15 minutos, token monotônico, renovação, checkpoints, revisão e expiração automática. SQL de teste sintético com rollback confirmou disputa sequencial, recuperação após expiração, rejeição do token antigo e limites de custo mensal/lote. Acesso anônimo e homologação por executor bloqueados em teste.
- CLI em `scripts/operation`; painel com lotes, vídeos, missões, prompts, entregas, custos, histórico, performance e links ao Vault. Build TypeScript/Vite aprovado; login renderizado em navegador local.

## Pendente da homologação funcional

- Primeiro login real do Owner e autorização de executores. Teste ponta a ponta com duas máquinas, upload/download real, confirmação de Storage/RLS pela API autenticada e publicação registrada. Nenhum lote ou missão de produção foi criado.
- Hospedagem web e URL de redirect Auth definitivas. A prévia é local em http://localhost:3000; GitHub Pages ainda não está disponível/configurado.
- Evoluir preenchimento de variáveis/versionamento de modelos, idempotência de todas as mutações, delegação formal a especialistas, recuperação financeira, upload resumível de mídia grande e testes simultâneos reais. A primeira CLI trabalha com JSON e IDs; execução e publicação permanecem externas.
- Definir limites financeiros e moeda com o Owner antes do primeiro lote. Não houve gastos de geração.

Relacionado: [[Decisoes-Operacao-Audiovisual]].
