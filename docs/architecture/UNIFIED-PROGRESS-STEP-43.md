# INKVERSE v43 — progresso unificado

## Objetivo

Definir no domínio um formato comum para itens que podem ser retomados, sem fazer o módulo `:domain` depender dos modelos SQLDelight, Android, Compose ou de um player específico.

## Contrato

`UnifiedProgressEntry` representa uma unidade retomável de leitura ou reprodução. `ProgressMediaType` separa `MANGA` e `ANIME`. Os identificadores são strings opacas para impedir colisões entre IDs numéricos pertencentes a subsistemas diferentes.

## Política de agregação

`UnifiedProgressFeed.merge`:

1. recebe entradas de mangá e anime;
2. descarta entradas com posição zero;
3. deduplica pela chave composta de tipo, mídia e item, mantendo a atualização mais recente;
4. ordena por timestamp decrescente e usa a chave como desempate determinístico;
5. aplica o limite solicitado (20 por padrão).

A fração de progresso é limitada a `0..1`; quando o total é desconhecido ou zero, retorna `0`.

## Limite desta etapa

A v43 fornece os contratos e as regras puras de domínio, além de testes unitários. Não altera persistência, migrações, telas nem navegação. A adaptação dos repositórios de histórico de leitura e Watch e a apresentação de uma lista combinada devem ser feitas em etapas posteriores, após validar a integração com os modelos reais.
