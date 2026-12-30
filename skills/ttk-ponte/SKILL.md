---
name: ttk-ponte
description: Trabalhar nos roteiros, vídeos, código e Vault do projeto TikTok TTK Ponte, usando o repositório carlosvinicius13faria-arch/ttk-ponte como fonte versionada.
---

# TTK Ponte

Use esta skill apenas para tarefas do projeto TikTok TTK Ponte. A pasta local do Bruno é `C:\Users\Bruno\Documents\ChatGPT\impll`; confirme o `origin` antes de alterar arquivos ou publicar commits. Responda em português do Brasil.

## Onde encontrar o contexto

- `AGENTS.md` contém as regras do projeto. `vault/00-Indice/HOME.md` e `vault/00-Indice/Changelog-do-Vault.md` apontam para o estado documentado.
- `vault/08-Decisoes-e-Aprendizados/Decisoes-Operacao-Audiovisual.md` registra as aprovações operacionais; `vault/01-Metodologia/Especificacao-Tecnica-MVP.md` descreve a integração planejada. Consulte-os para tarefas de operação compartilhada.
- `roteiro` preserva o plano inicial de vídeos de 30 a 35 segundos. `videotik_retomada/README.md` descreve a leva posterior de aproximadamente 69 segundos. Use os requisitos da leva pertinente à tarefa.
- `videotik_retomada/video_novo_*` contém os arquivos de cada vídeo: roteiro em `narracao.txt`, texto de postagem, fontes, storyboard, legendas, mídias e validação.
- `videotik_retomada/produzir.py`, `render_imagens.py` e `preparar_antonio.py` são a produção atual. `vd3_build/` guarda material e código de uma fase anterior.

Leia primeiro o índice e a nota diretamente ligada ao pedido; abra arquivos de vídeo e código específicos só quando necessários. Use `rtk rg`, `rtk read` e `rtk git` quando disponíveis. Prefira buscas por nome ou tema a listagens completas. Mostre ao usuário apenas os achados e decisões que mudam o trabalho.

## Produção e sincronização

- Preserve os roteiros e vídeos anteriores. Para corrigir uma produção, altere apenas a cena ou etapa afetada e valide o MP4 final antes de tratá-lo como pronto.
- Quando a operação central estiver disponível, trabalhe apenas em uma missão homologada e reservada conforme `AGENTS.md`. A especificação do MVP não confirma que a infraestrutura já existe.
- Registre novos experimentos e decisões no Vault conforme `AGENTS.md`, indicando evidência e pendências. Não deduza publicação no TikTok apenas da existência de um MP4.
- O Git local acompanha `origin/main`. Os arquivos de mídia usam Git LFS; caches, dependências e credenciais ficam fora do commit. Antes de enviar mudanças, confira `git status`, o destino remoto e o conjunto staged. Faça commit e push apenas quando o pedido autorizar sincronização ou publicação no repositório. Publicar vídeos e fazer gastos requer autorização específica.
- Depois de enviar, confirme que `main` local e `origin/main` apontam para o mesmo commit e que não restaram arquivos de trabalho pendentes. Se a conexão ou o LFS falhar, informe precisamente o que ficou apenas local.
