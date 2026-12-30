# TTK Ponte

Projeto de produção de vídeos curtos com IA. O planejamento inicial e o prompt mestre estão em [roteiro](roteiro). O conhecimento operacional e a evolução do projeto estão no [Vault](vault/00-Indice/HOME.md).

Abra a pasta `vault` como cofre no Obsidian. Para trabalhar com agentes de IA, consulte [AGENTS.md](AGENTS.md).

## Operação IA

Instale e abra o painel:

```sh
npm ci
npm run dev
```

Acesse http://localhost:3000. O painel usa o projeto Supabase TTK Ponte. A conta Owner precisa confirmar o primeiro acesso por e-mail. O Owner autoriza executores na tela Operação IA. A autorização é vinculada ao e-mail confirmado; cada sessão de agente utiliza sua própria identidade.

Comandos de integração: [CLI operacional](scripts/operation/README.md). Migrations aplicadas e pendências: [Estado do MVP](vault/01-Metodologia/Estado-MVP-Operacao-IA.md).
