# INKVERSE v45 — central de continuidade

## Objetivo

Apresentar, em uma única fileira da Home, os conteúdos de mangá e anime que podem ser retomados, sem substituir as fontes de persistência existentes.

## Fluxo

1. `UnifiedProgressRepositoryImpl` reúne o histórico de leitura (`HistoryRepository`) e o progresso de reprodução (`WatchRepository`).
2. `UnifiedProgressViewModel` consulta o repositório e expõe itens, carregamento e erro via `StateFlow`.
3. `SecaoContinuarUnificado` renderiza cartões ordenados pelo timestamp do feed.
4. Mangás abrem o capítulo salvo via `ReaderActivity.newIntent`.
5. Animes são correlacionados pelo ID do episódio com `AnimeBanco.continuarAssistindo` e usam `retomarEpisodioSalvo`, preservando a descoberta do vídeo e a posição de reprodução já existentes.

## Comportamento e limites

- A Home atualiza o feed quando volta ao primeiro plano.
- O limite de consulta é 30 itens; a origem de anime é novamente carregada com limite 50 para localizar o registro completo do episódio a retomar.
- O indicador de progresso só aparece quando o total é conhecido. Para páginas de mangá, o histórico atual não fornece o total de páginas, então o cartão não inventa percentual.
- No modo anônimo, itens de anime são ocultados, acompanhando o comportamento existente da seção de continuidade de anime.
- O cartão de anime depende de a fonte ainda estar disponível e de a fonte retornar um servidor de vídeo válido; erros são apresentados na seção.
- Esta etapa não cria uma nova tabela nem altera as migrações: utiliza os repositórios e tabelas já existentes.

## Validação necessária

Executar `:app:compileReleaseKotlin` e os testes de `:domain:test` no CI. Depois, testar em dispositivo: abrir um capítulo de mangá a partir da Home; retomar um episódio com posição salva; retornar à Home e confirmar a atualização e a ordenação dos cartões.
