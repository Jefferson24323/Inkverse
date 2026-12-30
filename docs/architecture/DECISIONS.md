# Decisões de arquitetura — INKVERSE

## ADR-001 — SuperApp modular, migração incremental

- **Status:** aceito como direção de desenvolvimento.
- **Contexto:** o aplicativo combina leitura e anime, mas grande parte da UI e da integração está concentrada em `:app`.
- **Decisão:** manter uma única aplicação Android e separar capacidades em features `home`, `discover`, `read`, `watch` e `profile`, apoiadas por `domain`, `data` e `core`.
- **Consequências positivas:** limites mais claros, testes por feature, possibilidade de evolução independente e menor acoplamento entre leitura e reprodução.
- **Custos:** mais módulos Gradle, configuração de DI/navegação e migração gradual de recursos/manifests.
- **Restrições:** não mover código em massa; não duplicar bancos; não permitir dependências feature-to-feature; preservar contratos de extensões e backups.

## ADR-002 — `:app` é o composition root

- **Status:** aceito.
- **Decisão:** `:app` mantém `Application`, Activities de entrada, configuração global, DI raiz e montagem das rotas. Features não devem depender de `:app`.
- **Consequência:** integrações entre features passam por contratos de navegação e casos de uso.

## ADR-003 — Leitura e reprodução compartilham dashboard, não implementação

- **Status:** aceito.
- **Decisão:** a Home pode agregar `ContinueReadingItem` e `ContinueWatchingItem`, mas Read e Watch mantêm seus próprios modelos, repositórios e regras.
- **Consequência:** a experiência fica unificada sem misturar estado de capítulo com estado de episódio.

## ADR-004 — Preservar persistência durante a extração

- **Status:** aceito.
- **Decisão:** manter SQLDelight e os dados atuais como fonte de verdade durante a primeira fase. Novos contratos devem encapsular o acesso existente antes de qualquer mudança de schema.
- **Consequência:** a migração da arquitetura não força migração de dados simultânea.

## Implementação inicial dos limites de feature

A primeira etapa de extração cria `:feature:home`, `:feature:read` e `:feature:watch` como bibliotecas Android independentes. O módulo `:app` é o composition root e depende dos três módulos. Os contratos atuais são deliberadamente pequenos: definem tipos de conteúdo e rotas sem mover ainda telas, banco de dados, fontes ou player.

Regras para a evolução:
- `:feature:home` pode consumir contratos públicos de Read e Watch, mas não deve acessar seus bancos ou implementações internas.
- `:feature:read` mantém a experiência de catálogo, detalhes, biblioteca e leitor.
- `:feature:watch` mantém catálogo, detalhes e reprodução de vídeo.
- Integrações entre features devem ocorrer por contratos/eventos ou por um módulo de integração explícito; evitar dependência circular.
- `:app` conecta navegação, DI e dependências concretas. Features não devem depender de `:app`.

Esta etapa é um scaffold de arquitetura, não uma migração completa das telas existentes.
