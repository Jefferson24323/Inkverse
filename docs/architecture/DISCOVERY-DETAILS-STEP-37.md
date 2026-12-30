# INKVERSE — etapa 37: detalhes individuais na descoberta

## Entrega

A descoberta passa a navegar para `DiscoveryMangaDetailsRoute(sourceId, mangaUrl, title)`. A tela resolve a fonte instalada através do `SourceManager`, consulta `fetchMangaDetails` e tenta carregar `fetchChapterList` em IO.

## Dados exibidos

- Capa e título;
- Autor e artista, quando fornecidos;
- Status e gêneros;
- Sinopse (ou aviso quando ausente);
- Lista de capítulos e quantidade retornada.

## Comportamento de falha

Fonte ausente/incompatível e falhas de consulta são exibidas como erro na tela. Falha ao buscar capítulos mantém os detalhes e mostra lista vazia.

## Limitações conhecidas

A obra ainda não é inserida na base local, não aparece na biblioteca e os capítulos ainda não navegam para o leitor. A ação de adicionar à biblioteca fica para a integração seguinte com `NetworkToLocalManga` e o fluxo já existente de leitura. A compilação precisa ser confirmada em ambiente com a distribuição Gradle disponível.
