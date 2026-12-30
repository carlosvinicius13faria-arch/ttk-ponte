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

## Evolução da homologação e hospedagem

- Workflow GitHub Actions preparado. Build remoto executado, publicação bloqueada na configuração Pages desativada (404); o acesso atual ao repositório é Write. URL prevista: https://carlosvinicius13faria-arch.github.io/ttk-ponte/.
- Teste SQL ampliado com rollback: bloqueio de modelo/prompt sem homologação, aprovações por Owner, custo reservado e reconciliado, retry de checkpoint, disputa e retomada, escopo de objeto, entrega e publicação autorizada da versão, métrica. Storage foi representado por metadado sintético, sem transferência de mídia real. Corrigida a visibilidade de referências de lote/modelo para executores.
- A homologação real continua pendente de primeiro login Owner, executor autorizado e publicação do painel. Nenhum dado de teste foi mantido no projeto.

Workspace: consulte [[Workspace-Colaborativo]] no Vault. Login por e-mail e senha de contas provisionadas; primeiro acesso dos Owners verificado pela API. O painel não oferece cadastro por link.
