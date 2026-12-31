# INKVERSE Play + Extensions — pacote 226

Primeira fatia da Etapa 5 revisada, na ordem do
documento: auditar, compatibilidade primeiro, depois
Play e pesquisa por categoria. Conta/sincronizacao por
ultimo (decisao do Jefferson em 2026-12-31), entao
listas e acompanhamento seguem locais e nada de sync e
simulado.

## Auditoria (resumo)

Extensoes de leitura e de anime existentes ficam como
estao: API de anime em `:source-api`, loader com a
feature `tachiyomi.animeextension`, repositorios que o
usuario cadastra, player MPV, downloads, biblioteca,
historico e backup do lado anime. O Play nao cria
sistema paralelo nem fonte embutida: compatibilidade
generica com extensoes que o usuario instala, como ja e
no anime, e reproducao so por meios autorizados, sem
contornar DRM, paywall, login ou restricao geografica.

## O que o 226 fez

- `WatchContentType.DRAMA`: filmes, series, animes e
  doramas distinguidos no contrato, sem renumerar nem
  remover os tipos atuais.
- `PlayCapability` e `PlaySourceCapabilities` em
  `:feature:watch`: contrato por capacidade (catalogo,
  busca, detalhes, episodios, reproducao,
  acompanhamento), sem interface monolitica. A fonte
  declara o que suporta e quem chama valida com
  `supports(tipo, capacidade)` antes de chamar metodo
  especifico.
- `LEGACY_ANIME`: a extensao de anime atual declarada
  como ANIME com catalogo/busca/detalhes/episodios/
  reproducao — compatibilidade retroativa explicita,
  sem presumir filme/serie/dorama.
- Testes de compatibilidade e de capacidade declarada.

## Fila da Etapa 5

1. Central de extensoes mostrando capacidades e
   categorias de cada fonte instalada/disponivel.
2. Pesquisa unificada por categoria, so fontes
   habilitadas compativeis, concorrencia limitada,
   timeout/cancelamento e fonte identificada no
   resultado (reusando busca global/unificada atual).
3. Catalogo e detalhes do Play por tipo, reusando
   biblioteca, historico, downloads e player do anime.
4. Listas e acompanhamento locais por tipo (quero
   assistir, assistindo, pausado, concluido, abandonado;
   filme: quero assistir/assistido).
