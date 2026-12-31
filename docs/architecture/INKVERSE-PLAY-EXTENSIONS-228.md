# INKVERSE Play + Extensions — pacote 228

Terceira fatia da Etapa 5, na fila do pacote 227:
pesquisa unificada por categoria. Conta/sincronizacao
por ultimo (decisao do Jefferson em 2026-12-31).

## O que o 228 fez

- Chips de categoria na busca global de anime
  (Todos, Filme, Serie, Anime, Dorama), reusando a
  tela e o motor de busca existentes: concorrencia
  limitada a 4 fontes, timeout por fonte,
  cancelamento, 18+ pela preferencia de sempre,
  ocultar na biblioteca e grupo identificado pela
  fonte, agora com o tipo no cabecalho do grupo.
- So entra fonte instalada e habilitada que declara
  o tipo escolhido e a capacidade SEARCH no contrato
  do pacote 226 (`PlaySourceCapabilities.supports`).
  A extensao de anime atual declara `LEGACY_ANIME`:
  entra em Anime e em Todos, e nunca em Filme, Serie
  ou Dorama por presuncao.
- Categoria sem fonte compativel nao inventa
  resultado nem tela falsa: mostra aviso de que
  nenhuma fonte habilitada suporta a categoria ainda.
  Filme, serie e dorama aparecem na pesquisa quando
  uma fonte instalada declarar o tipo no contrato.
- Nenhuma extensao existente substituida, nenhuma
  fonte embutida, nenhum scraping, nenhum dado
  tocado. Texto novo nos tres idiomas.

## Fila da Etapa 5

1. Catalogo e detalhes do Play por tipo, reusando
   biblioteca, historico, downloads e player do
   anime.
2. Listas e acompanhamento locais por tipo (quero
   assistir, assistindo, pausado, concluido,
   abandonado; filme: quero assistir/assistido).
