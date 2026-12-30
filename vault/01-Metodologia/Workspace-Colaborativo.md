---
title: "Workspace colaborativo"
tags: [workspace, notas, operacao-ia]
tipo: engenharia
camada: metodologia
atualizado: 2026-12-30
status: confirmado
fonte: implementacao-ttk-e-referencia-gaas
---

# Workspace colaborativo

Módulo inspirado no editor de páginas e bases do GaaS, que usa um clone MIT e sincronização por registros. A implementação TTK é própria, ligada às entidades operacionais existentes.

## Recursos

- Páginas e subpáginas, busca, arquivamento e restauração pelo Owner.
- Blocos de texto, título, lista, checklist, citação, destaque, código, separador, link e imagem.
- Bases com propriedades adicionais, status, responsável, data e página relacionada. Visões de tabela, calendário e quadro sobre os mesmos registros.
- Menções de membros ativos, vínculos com lote/vídeo/missão e histórico de alterações.
- Persistência no Supabase por RPC e revisão otimista por página, bloco e linha; leitura por RLS, sincronização Realtime.

O Workspace guarda planejamento e notas operacionais. A fila e as homologações permanecem nas entidades canônicas da Operação IA e os aprendizados reutilizáveis continuam no Vault.

## Acesso

Login por e-mail e senha. Cadastro de contas específicas por administrador; trigger impede criação de identidade fora da lista autorizada. Dois Owners provisionados e autenticação real de ambos verificada. A senha inicial foi definida fora do Git e deve ser rotacionada individualmente.

## Evidência

Teste pela API autenticada de ambos Owners: criação de página e subpágina compartilhadas, menção, base de calendário, criação/edição/exclusão de linha de teste, bloqueio de revisão desatualizada. As páginas iniciais do workspace foram mantidas; a linha sintética foi removida.

Referências: [módulo do GaaS](https://github.com/GrowthAfinz/GaaS-Framework-Afinz/tree/main/src/modules/notion), [[Especificacao-Tecnica-MVP]], [[Estado-MVP-Operacao-IA]].

Limite: primeira entrega do Workspace; não inclui paridade integral com todos os recursos do editor GaaS, colaboração de cursor em tempo real ou importação/exportação de bases externas.
