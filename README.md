# TTK Ponte

Projeto de produção de vídeos curtos com IA. O planejamento inicial e o prompt mestre estão em [roteiro](roteiro). O conhecimento operacional e a evolução do projeto estão no [Vault](vault/00-Indice/HOME.md).

Abra a pasta `vault` como cofre no Obsidian. Para trabalhar com agentes de IA, consulte [AGENTS.md](AGENTS.md).

## Operação IA

Instale e abra o painel:

```sh
npm ci
npm run dev
```

Acesse http://localhost:3000. O painel usa o projeto Supabase TTK Ponte. O login utiliza e-mail e senha de conta previamente autorizada. O Owner pode autorizar executores na tela Operação IA; o administrador provisiona as identidades e as senhas. Cada sessão utiliza sua própria identidade.

Comandos de integração: [CLI operacional](scripts/operation/README.md). Migrations aplicadas e pendências: [Estado do MVP](vault/01-Metodologia/Estado-MVP-Operacao-IA.md).
