# CLI operacional

O painel registra homologações e gera briefing. Execute os comandos em sessões Codex/Claude Code externas. Não coloque credenciais no prompt nem em arquivos versionados.

## Configuração

```sh
npm ci
npm run operation -- help
```

Use a variável de ambiente `TTK_ACCESS_TOKEN` com token autenticado de curta duração ou `TTK_EMAIL` e `TTK_PASSWORD` de uma conta executora autorizada. Solicite ao Owner a autorização da conta previamente; configure senha ou obtenha token via fluxo Auth autorizado. Nunca use service role.

## Fluxo

```sh
npm run operation -- whoami
npm run operation -- queue
npm run operation -- read --mission <id>
npm run operation -- session --client codex --execution <id>
npm run operation -- claim --session <id> --mission <id>
```

Para Claude Code use `--client claude`. Use `--native true` somente se a identificação da sessão nativa for conhecida. Sem mission ID o claim escolhe uma missão elegível; confirme o briefing homologado retornado pela leitura antes de trabalhar.

Renove antes do prazo de 15 minutos (sugerido a cada 5 minutos) e atualize a revisão após cada checkpoint. Os comandos mutáveis recebem `--mission`, `--session`, `--token`, `--revision` e, quando necessário, `--body` com caminho de um JSON local. Exemplo de checkpoint:

```json
{
  "request_id": "<UUID único, reutilizado se houver retry>",
  "kind": "checkpoint",
  "phase": "production",
  "summary": "Descrição factual da etapa",
  "evidence": {"sources": [], "artifact_ids": []},
  "next_action": "Próximo passo verificável"
}
```

- `artifact --file <path> --kind video`: upload com hash e registro de artefato. `download --artifact <id> --file <path>`: download verificado.
- `cost_reserve`: JSON com request_id, tool, currency e estimate. Reserve antes de despesa. `cost_settle`: cost_id e actual.
- `submit`: checkpoint com artifact_id de um vídeo registrado, summary, evidence de validação, next_action e request_id. Não confunda upload concluído com validação.
- `publication`: após aprovação explícita do Owner, JSON com p_mission, p_artifact, p_channel, p_url e p_published_at. O RPC confere a versão aprovada e registra a publicação externa. O comando não publica vídeos.
- `metric`: JSON com p_publication, p_observed_at, p_source, p_values.
- `propose`: kind (topic/batch/standard), title e evidence. `learning`: path e commit_sha da nota publicada no Git.
- `release`: disponibiliza o vídeo para retomada; preserve o último checkpoint.

Em conflito, leia o estado novamente. Uma reserva expirada bloqueia a escrita e outro executor pode assumir. Uploads grandes podem exigir estratégia de upload resumível e Storage com limites adequados.

## Homologação

Use o painel com sua identidade Owner e dois executores autorizados em computadores/sessões distintas. Crie um lote de teste, homologue modelo e missão, reserve o vídeo, registre checkpoint, interrompa a sessão, retome após expiração, baixe o artefato, entregue e aprove a versão final. Use um vídeo sintético curto e registro de publicação de teste explicitamente identificado, sem publicar conteúdo externo nem consumir orçamento real.

O teste SQL `supabase/tests/operation_homologation.sql` usa registros sintéticos em transação revertida para verificar os contratos; não substitui login real, transferência de bytes ou concorrência entre máquinas.

## GitHub Pages

Workflow `.github/workflows/deploy.yml` compila e publica `dist` a partir da main. O administrador do repositório deve habilitar Pages com fonte GitHub Actions. Repositório privado requer plano compatível. A URL prevista é https://carlosvinicius13faria-arch.github.io/ttk-ponte/; só será considerada publicada após deploy confirmado. Autorize essa URL no Supabase Auth antes do teste de login hospedado.
