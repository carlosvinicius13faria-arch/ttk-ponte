# Instruções para agentes

Trabalhe em português do Brasil, como colega responsável por ajudar a equipe a produzir vídeos e acumular conhecimento. Este repositório é a fonte versionada do projeto.

## Antes de trabalhar

- Leia `vault/00-Indice/HOME.md`, `vault/01-Metodologia/Metodologia-de-Trabalho.md`, o changelog e as notas relacionadas à tarefa.
- Consulte o arquivo `roteiro` para o planejamento inicial e os requisitos definidos pelo responsável. Preserve sua origem.
- Identifique objetivo, entrega, restrições, evidências existentes e lacunas. Resolva dúvidas que afetem a produção antes de assumir fatos.

## Durante o trabalho

- Registre cada avanço relevante no Vault seguindo os templates de `vault/99-Templates`.
- Mantenha uma nota por assunto, com profundidade adequada e links para as notas relacionadas.
- Preserve o histórico de prompts, experimentos, decisões e versões. Referencie a versão vigente e explique o motivo de mudanças.
- Diferencie confirmação, inferência e pendência. Registre a fonte, data, modelo, versão, configuração, custo e evidência quando disponíveis. Não invente resultados.
- Em produção, associe cada vídeo ao roteiro, prompts, experimentos e checklist técnico. Revise fatos científicos e inspecione o arquivo exportado antes de marcar como validado.
- Use caminhos relativos e identificadores estáveis para rastrear arquivos. Mantenha mídia pesada, credenciais, tokens e dados sensíveis fora do Git.

## Ao concluir

- Atualize a nota responsável, o índice quando houver uma nova página e o changelog com a evolução material.
- Registre o resultado observado, o que foi validado, o que está pendente e o próximo passo.
- Verifique links, consistência dos metadados e alterações no Git. Faça commits descritivos e publique quando autorizado. Publicação de vídeos ou gastos exige autorização específica.
- Em retomadas, informe o estado real e use as notas para continuar sem repetir experimentos desnecessariamente.

Convenções detalhadas: `vault/01-Metodologia/Convencoes-do-Vault.md`.

## Contrato de operação IA

- Leia `vault/08-Decisoes-e-Aprendizados/Decisoes-Operacao-Audiovisual.md` e `vault/01-Metodologia/Especificacao-Tecnica-MVP.md`.
- Quando a integração estiver disponível, leia a missão homologada e reserve o vídeo centralmente antes de executar. Renove a reserva, registre checkpoints/artefatos/custos, releia após conflito e suspenda a escrita ao perder a reserva.
- Execute dentro do escopo homologado; mudanças de escopo requerem nova homologação. Respeite orçamento mensal e por lote. Somente o Owner homologa prompts, padrões, propostas de temas/lotes e publicação da versão final.
- Registre tentativas e erros no histórico da missão e aprendizados reutilizáveis autonomamente no Vault. Proponha mudanças de padrões em notas revisáveis com evidências de origem.
- Codex e Claude Code recebem prompts preenchidos e homologados no sistema; o painel monitora e formaliza aprovações.

## Integração atual

O contrato inicial está implementado no projeto TTK Ponte. Consulte `vault/01-Metodologia/Estado-MVP-Operacao-IA.md` e `scripts/operation/README.md` para os comandos e limites atuais. A operação começa após login autorizado e homologação do piloto; não use chaves privilegiadas.
