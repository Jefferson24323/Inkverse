# INKVERSE — Anikku conferido, filtro de
# tracker na Biblioteca de animes (pacote 281)

Zip que o Jefferson mandou em 2027-01-01:
anikku-master.zip, copia datada em
repo-zip/anikku-master-2027-01-01.zip.
Nenhum zip subiu inteiro e nenhum codigo
foi copiado.

## O que o zip e, e a licenca

- Anikku: player completo de anime baseado
  no Aniyomi, do mesmo mantenedor do
  Komikku (leitor de manga). Fontes de
  anime por repositorio cadastrado,
  trackers AniList/MyAnimeList/Kitsu/
  Shikimori/Bangumi/Simkl, torrent, Cast,
  Android TV e sincronizacao de biblioteca.
  Estrutura de modulos igual a familia
  Mihon/Aniyomi (app, domain, data,
  source-api, i18n proprio).
- Licenca GPLv3, conferida no LICENSE do
  zip. Corrige o registro antigo de
  Apache 2.0 (2026-12-27): codigo dele nao
  entra no INKVERSE. So comportamento e
  layout de referencia, com codigo proprio,
  igual Animiru, Project Nox e Yugen.

## O que ja existia (nao refeito)

- Player MPV completo, play direto na maior
  qualidade com folha HQ (259), pulo
  inteligente com tempos guardados (279),
  torrent (251, 272), Cast, legendas da
  internet com chave dele (172).
- Fontes e lojas cadastradas pelo usuario,
  Navegar de anime igual ao manga (275),
  busca global igual ao manga (276),
  pesquisa atravessando filtros (263),
  aviso de escondidas com Mostrar (250).
- Biblioteca com categorias, pastas, capa
  personalizada, selecao em lote, migracao
  em lote, atualizacoes agrupadas por dia
  com erros em portugues, Feed de buscas
  salvas, historico, downloads offline,
  widget de proximos episodios.
- Trackers dos dois lados, inclusive
  MangaBaka, com progresso nunca pra tras
  (277) e login do manga reaproveitado.
- Velocidade pra biblioteca grande: carimbo
  da Biblioteca de animes e lojas em
  paralelo (271).

## O que nao cabe ou esta adiado

- Android TV e Fire TV: item 53, adiado
  por ele em 2026-12-30.
- Cor do tema seguindo a capa do titulo:
  briga com a identidade roxo/ciano e o
  preto absoluto; so como opcao se ele
  pedir.
- Sincronizacao de biblioteca por Google
  Drive/SyncYomi: backup na nuvem, item 48
  adiado. A conta Supabase e o caminho.
- Marca dele, fonte embutida e scraping
  especifico: fora, como sempre.

## O que entrou

Filtro de tres estados "Com tracker
vinculado" na folha Filtrar da Biblioteca
de animes, igual aos outros filtros da
tela e ao filtro de tracking que a
biblioteca de manga ja tem: um toque so
mostra anime com vinculo em algum tracker,
outro esconde esses, outro volta ao normal.
A lista de vinculados vem das chaves de
vinculo ja guardadas no aparelho
(AnimeTrackers.chavesVinculadas), lida fora
da thread da tela junto do filtro; nada sai
do aparelho e nenhum vinculo e criado ou
apagado pelo filtro. A escolha fica salva
como as outras e "limpar filtros" tambem
zera essa.

## Fila do Anikku pras proximas fatias

1. Sugestoes da fonte nos detalhes
   (recomendados/relacionados que a propria
   fonte mostra, pra toda fonte).
2. Mesclar anime: juntar entradas/episodios
   separados numa so.
3. Categorias dinamicas e categorias
   proprias de fontes na biblioteca/Navegar.
4. Tela do que vai ser atualizado e tela de
   erros de atualizacao com migrar dali.
5. Fixar anime no topo da biblioteca e
   toque longo pra por/tirar da biblioteca
   em qualquer tela.
6. Pular faixa quebrada no download e nao
   comecar a tocar antes das faixas externas
   carregarem.
