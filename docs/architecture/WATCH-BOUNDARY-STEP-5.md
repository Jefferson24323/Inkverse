# INKVERSE Watch — etapa 5: fronteira de domínio

## Objetivo

Definir contratos independentes para a experiência de anime sem mover, duplicar ou substituir prematuramente a implementação legada de catálogo, banco e player.

## O que já existe na base auditada

- Fontes de anime em `source-api/.../animesource`.
- Telas e fluxos de catálogo/biblioteca em `app/.../ui/browse/anime`.
- Player em `app/.../ui/player`.
- Persistência de anime, episódios e histórico em `data/.../anime.sq`.
- Tabelas separadas para categorias, pastas, assistir depois e notas.

## Contratos adicionados

`feature/watch/.../domain/WatchDomain.kt` define IDs opacos, resumos de anime, episódios, pedido de reprodução, progresso e `WatchRepository`.

O módulo `feature:watch` não recebe dependência direta de `app`, `data` ou `source-api`. A camada de integração deverá implementar `WatchRepository` usando os repositórios/queries existentes e adaptar `WatchPlaybackRequest` para a entrada real do player.

## Regras de integração

1. Não criar um segundo banco de anime. Reutilizar as tabelas `anime`, `anime_episode` e `anime_history` existentes.
2. Não duplicar fontes/extensões. O catálogo deve consumir o mecanismo de fontes já existente.
3. Não reimplementar o player nesta etapa. O adaptador deve encaminhar a reprodução para `PlayerActivity`/fluxo atual após confirmar sua API real.
4. Progresso deve ser persistido pela camada de dados, com IDs de episódio existentes.
5. A feature não deve importar classes `eu.kanade.tachiyomi` diretamente.

## Limites desta etapa

Esta entrega estabelece contratos de domínio; não migra telas, player, downloads nem consultas SQL. Também não declara compilação ou testes executados. A integração concreta é a próxima tarefa e precisa ser validada com Gradle/Android SDK.
