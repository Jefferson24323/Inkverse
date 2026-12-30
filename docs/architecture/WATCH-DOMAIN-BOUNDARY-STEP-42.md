# INKVERSE — etapa 42: fronteira de domínio do Watch

## Objetivo

Remover a dependência arquitetural invertida `:data -> :feature:watch`. Os contratos de anime e reprodução são modelos/regras de domínio e não devem pertencer a um módulo de apresentação.

## Alterações

- Movidos `WatchAnime`, `WatchEpisode`, IDs, `WatchPlaybackRequest`, `WatchPlaybackProgress` e `WatchRepository` para `:domain`, no pacote `app.inkverse.domain.watch`.
- Movidos `WatchPlaybackSnapshot` e `WatchPlaybackPolicy` para `:domain`, mantendo as regras puras de retomada e conclusão.
- Movido o teste `WatchPlaybackSessionTest` para os testes de `:domain`.
- `:feature:watch` agora depende de `:domain` para consumir os contratos.
- `:data` continua implementando `WatchRepository`, mas deixa de depender de `:feature:watch`.
- `:app` continua compondo os módulos `:data` e `:feature:watch`.

## Grafo de dependências relevante

```text
:app ───────► :feature:watch ─────► :domain
  │                                  ▲
  └─────────► :data ─────────────────┘
```

## Compatibilidade

- Não houve alteração nas tabelas SQLDelight nem nas migrações.
- Não houve alteração nos tipos/valores persistidos ou na política de progresso.
- O pacote Kotlin dos contratos mudou de `app.inkverse.feature.watch.domain` para `app.inkverse.domain.watch`; referências internas do projeto foram atualizadas.

## Validação

- Conferir referências antigas: nenhuma importação de `app.inkverse.feature.watch.domain` deve permanecer.
- Conferir que `data/build.gradle.kts` não depende de `projects.feature.watch`.
- Executar `:domain:test`, `:data:compileDebugKotlin`, `:feature:watch:compileDebugKotlin` e a compilação do APK no CI.

A compilação não é declarada como validada nesta etapa até a execução dos comandos no ambiente Gradle/Android.
