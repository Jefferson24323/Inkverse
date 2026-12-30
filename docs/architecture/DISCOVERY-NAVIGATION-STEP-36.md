# INKVERSE — Etapa 36: navegação a partir da descoberta

## Alteração

Os cartões em `SecaoDescoberta` agora podem ser acionados. O identificador estável do catálogo usa o formato `sourceId:contentUrl`; a interface extrai o ID numérico da fonte e abre `BrowseSourceRoute(sourceId, listingQuery = title)`.

## Limitação

A navegação reutiliza a rota existente de navegação da fonte. Portanto, abre a busca da fonte pelo título, não a tela individual exata do resultado. Não foi criada uma ficha de detalhes fictícia nem foi inserida uma obra na biblioteca sem passar pelo fluxo de persistência existente.

## Próximo passo

Criar uma rota de detalhe remoto que receba `sourceId` e URL do conteúdo, carregue `fetchMangaDetails`, e reutilize os fluxos existentes de persistência e adição à biblioteca.
