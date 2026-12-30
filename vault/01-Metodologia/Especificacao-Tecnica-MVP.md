---
title: "Especificação técnica do MVP"
tags: [metodologia, arquitetura, operacao-ia, mvp]
tipo: especificacao
camada: metodologia
atualizado: 2026-12-30
status: a-validar
fonte: grilling-com-owner-e-referencia-gaas
---

# Especificação técnica do MVP

Projeto aprovado em escopo, contratos técnicos propostos para implementação. Decisões canônicas em [[Decisoes-Operacao-Audiovisual]].

## 1. Arquitetura

- Web: painel responsivo em React/TypeScript, com autenticação e leitura da operação em tempo real, formulários de prompts e homologações humanas.
- Supabase dedicado: Postgres, Auth, Storage privado e RPCs transacionais; API/CLI versionada com o mesmo contrato para Codex e Claude Code.
- GitHub: código, migrations, CLI, Vault e padrões versionados. Agentes sincronizam a main antes de trabalhar.
- Agentes: sessões externas, iniciadas pelo operador com prompt homologado copiado do sistema. Sessões existentes podem receber o mesmo prompt. O painel não inicia sessões, envia comandos remotos ou aciona modelos.
- Hospedagem web: candidato GitHub Pages com configuração pública do Supabase e proteção via Auth/RLS; validar durante implementação.

## 2. Fontes de verdade e dados

| Entidade | Campos e relações essenciais |
|---|---|
| users / agent_sessions | identidade autenticada, papel, cliente (Codex/Claude Code), execução/sessão real quando disponível, heartbeat |
| batches / videos | ID, objetivo, prioridade, lote, responsável opcional, fase, estado; vídeo pertence a um lote |
| prompt_templates / template_versions | variáveis, instruções, critérios, versão imutável e estado de homologação |
| missions / mission_revisions | vídeo, versão do modelo, prompt preenchido imutável, escopo, aprovação, versão operacional e estado; uma missão executável por vídeo |
| leases | vídeo, missão, sessão, token de reserva monotônico, vencimento; uma reserva vigente por vídeo |
| mission_events | eventos append-only: checkpoint, erro, tentativa, handoff, validação, evidências, revisão e próximo passo |
| artifacts | chave Storage, hash, tipo, tamanho, versão, origem, missão/sessão e estado de validação |
| budgets / cost_events | mês, lote, moeda, limite, reserva de gasto, consumo confirmado, ferramenta, vídeo, tentativa e chave idempotente |
| approvals | tipo, alvo, versão/hash, decisão, autor humano, data e justificativa; histórico imutável |
| publications / metrics | vídeo e artefato aprovados, canal, link, data; snapshots de métricas e fonte |
| proposals / learning_refs | propostas de temas, lotes e padrões com evidências e decisão; referências a notas e commits no Vault |

Supabase guarda o estado operacional atual. Storage guarda arquivos de produção. Vault guarda conhecimento semântico, convenções, pesquisa e aprendizado reutilizável. Eventos e métricas do banco podem ser referenciados por ID/URL em notas, sem duplicar a fila ou confundir snapshots com estado vigente.

## 3. Fluxo e contratos

1. Agente propõe temas/lote a partir de evidências; Owner homologa.
2. Operador preenche modelo homologado e homologa o prompt da missão. O sistema registra versão e hash, gera briefing copiável com IDs, revisão, escopo, critérios e referências. O trabalho começa em Codex ou Claude Code.
3. Agente autentica, lê a missão e consulta fila elegível. Reserva apenas vídeos com prompt homologado, sem reserva vigente e compatíveis com atribuição manual.
4. O agente responsável produz o vídeo e pode delegar subtarefas a especialistas vinculados à sua reserva. Especialistas registram resultados identificados; o responsável responde pela entrega e pelo checkpoint.
5. Agente grava artefatos e checkpoints com estado, validação, parâmetros, custo, fontes e próximo passo. Na troca de sessão, relê a revisão e o último checkpoint antes de continuar.
6. Após inspeção técnica/editorial, agente entrega versão final, evidências e custos e libera a reserva. Owner aprova a versão exata para publicação. Publicação ocorre em sessão externa autorizada, com registro do resultado; revisão de arquivo invalida a aprovação.
7. Métricas e tentativas alimentam hipóteses e aprendizados. Agente documenta no Vault e propõe mudanças. Alteração de padrão obrigatório, tema ou lote depende de homologação.

Fase de vídeo: backlog → roteiro → produção → edição → revisão → publicação → análise. Estado da missão: rascunho → aguardando homologação → fila → ativa → bloqueada/aguardando revisão → concluída. Fase, estado, reserva e aprovação são independentes. Falhas recuperáveis retornam à fila com contexto preservado. Mudança de escopo congela a execução e exige nova versão de prompt homologada.

### CLI proposta

| Comando | Contrato |
|---|---|
| login / whoami | Identidade e permissões verificadas. |
| queue / read | Fila elegível, missão, briefing, revisão, eventos e artefatos. |
| claim / renew / release | Reserva exclusiva, heartbeat e devolução. |
| checkpoint / attempt | Revisão esperada, token da reserva, resumo, sessão, fontes, evidência, custo e próximo passo. |
| artifact put / get | Registro e acesso autorizado a arquivos/versionamento. |
| cost reserve / settle | Reservar gasto antes de consumir; reconciliar valor real. |
| submit / publication record | Entregar versão validada; registrar publicação autorizada. |
| propose / learning link | Proposta revisável ou referência a aprendizado documentado. |

Saídas estruturadas, recibos com IDs/revisão; conflitos exigem releitura. O agente não tem comandos de homologação. Requisições mutáveis usam chave idempotente com hash do conteúdo.

### Concorrência e arquivos

- claim usa transação, lock do vídeo e relógio do banco; restrição única, validação de elegibilidade e incremento do token de reserva. Seleção automática pode usar FOR UPDATE SKIP LOCKED.
- Renovação e escrita exigem sessão proprietária, token vigente, autorização e revisão atual. Expirada a reserva, o próximo agente recebe novo token; o anterior perde acesso de escrita. Recuperação automática por consulta/transação da fila, sem depender de limpeza manual.
- Storage privado: objetos versionados por lote/vídeo/missão/sessão/artefato; checksum e manifesto. Upload temporário acessível a sessão autorizada; RPC confirma e vincula o arquivo só com reserva válida. Arquivo órfão fica fora dos checkpoints e entra em reconciliação. Uma sessão vencida nunca substitui o arquivo canônico.
- Um checkpoint confirmado referencia apenas artefatos persistidos e contém instrução de retomada. Transferir responsabilidade não apaga eventos, tentativas ou consumo.

### Finanças e segurança

- Limites mensal e por lote verificados juntos, com reserva atômica do custo estimado antes da chamada faturável. Se saldo insuficiente, bloquear novas despesas. Reconciliar custo real, liberar saldo não usado e sinalizar extrapolação mesmo em falhas. Gastos incertos ficam pendentes até confirmação; definimos moeda e conversão com o Owner antes do piloto.
- Auth com usuários aprovados, papéis Owner/executor, escopo por missão; RLS e RPCs revalidam identidade, reserva, revisão e aprovação. Credenciais de serviço ficam no backend. Agentes não recebem service role, não aprovam seus próprios prompts/entregas nem alteram orçamento.
- Aprovação humana tem autoria e versão. Revogação, conflito de revisão, falta de orçamento ou perda de reserva deve bloquear a operação correspondente.
- Git: aprendizados novos podem ser registrados diretamente em notas próprias com referências a missão e evidência; sincronizar e reconciliar conflitos. Alterações em padrão vigente exigem homologação vinculada antes da incorporação. Arquivos pesados ficam no Storage.

## 4. Painel

| Área | Visualização e ações humanas |
|---|---|
| Visão geral | Produção por fase, lotes, gastos mensal/lote, bloqueios e aprovações pendentes. |
| Lotes e fila | Vídeos, prioridade, prazos, disponibilidade, atribuição manual via registro de missão homologada. |
| Operação IA | Sessão, responsável, reserva/heartbeat, checkpoints, tentativas e artefatos. |
| Prompts e missões | Versões, preenchimento, visualização, homologação e cópia do briefing. |
| Entregas | Preview privado, checklist, evidências, aprovação ou retorno para revisão. |
| Performance/Vault | Resultados por vídeo, propostas, aprendizados vinculados e navegação ao Vault. |

Painel acompanha dados persistidos com atualização por Realtime e releitura. Aprovações e alterações governadas são registros no banco; instrução de execução é sempre o prompt homologado.

## 5. Implementação e aceite

| Entrega | Aceite mínimo |
|---|---|
| 1. Base | Projeto Supabase dedicado, migrations versionadas, Auth/RLS e Storage privado; acesso externo sem identidade/escopo é negado. |
| 2. Operação | RPC/CLI para fila, reservas, checkpoints, custos e artefatos; dois agentes concorrentes recebem reservas diferentes; retry não duplica; token vencido falha; reativação retoma último checkpoint. |
| 3. Painel | Lotes, agentes, progresso, orçamento, prompts e entregas exibidos com dados reais; homologação bloqueia execução fora da versão/escopo. |
| 4. Produção | Agentes em máquinas distintas retomam o mesmo vídeo e baixam artefatos anteriores; validação segue [[Requisitos-de-Producao]]; publicação sem aprovação da versão é bloqueada no contrato. |
| 5. Aprendizado | Histórico de falhas completo, métricas com fonte e nota versionada recuperável no Vault; proposta de novo padrão fica pendente até homologação. |

Antes da implementação: selecionar projeto/ambiente Supabase e URL web, definir identidade dos operadores, TTL/heartbeat, limites e moeda, acessos às ferramentas de geração e forma de integração com a plataforma de publicação. Valores serão configuráveis; nenhum resultado ou infraestrutura está confirmado ainda.

## Referências de inspiração

- GaaS: contrato [Operação IA](https://github.com/GrowthAfinz/GaaS-Framework-Afinz/blob/main/scripts/ai-operations/README.md) (briefing copiável, revisão, checkpoint, handoff, decisões humanas).
- Vault GaaS: Roteamento de Memória, Loop de Aprendizado Growth e MCP GaaS Operação IA V1 (fontes de verdade, separação semântica/episódica, idempotência, autorização e retomada). O TTK adapta os padrões ao domínio audiovisual e à fila distribuída; a especificação MCP do GaaS consultada é uma proposta.
