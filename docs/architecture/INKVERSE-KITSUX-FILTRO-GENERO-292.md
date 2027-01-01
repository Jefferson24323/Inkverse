# INKVERSE — Kitsu X conferido, filtro por
# genero na temporada (pacote 292)

Link que o Jefferson mandou em 2027-01-01:
github.com/richtunic/Kitsu-X. Clone raso
conferido e apagado; nada subiu inteiro e
nenhum codigo foi copiado.

## O que o repositorio e, e a licenca

- Kitsu X (v1.1.1): continuacao independente
  do Aniyomi, anime e manga num app so, com
  visual proprio (capas arredondadas, progresso
  na capa, barra inferior flutuante), fontes
  por repositorio que a pessoa cadastra, sem
  conteudo embutido. Inicio com Continuar
  assistindo/lendo, Explorar com Descobrir
  (temporada, estreias e tendencias com filtro
  de genero, metadados Jikan/AniList com
  cache), Buscar, Extensoes e Migracoes;
  Recentes com Novos/Historico/Todos/Agrupados
  por obra expansivel; player mpv, downloads
  com erro copiavel, atualizacao programada
  com resumo de pulados/erros e trackers
  AniList/MyAnimeList/Kitsu/Shikimori/Bangumi.
- Licenca Apache 2.0, conferida no LICENSE
  do repositorio. Adaptar com credito; a
  fatia entrou com codigo proprio.

## O que ja existia (nao refeito)

- Fontes e lojas cadastradas pelo usuario
  nos dois lados, Navegar de anime igual ao
  manga (275), busca global igual ao manga
  com chips e estado mantido (276) e busca
  por voz (278).
- Inicio com Continuar, banner Em alta que
  gira (248) e animes da temporada do AniList
  com cache de 12 horas, tocar abrindo a busca
  nas fontes instaladas e erro com tentar de
  novo (98).
- Biblioteca dos dois lados com categorias,
  pastas, filtros e selecao em lote; historico
  unico; atualizacoes agrupadas por dia com
  erros em portugues; downloads com fila,
  pausar/retomar e motivos.
- Player MPV com play direto na maior
  qualidade e folha HQ (259), pulo com tempos
  guardados offline (279), escurecer alem do
  minimo (286), torrent (251, 272) e previa
  da legenda (280).
- Trackers dos dois lados inclusive
  MangaBaka, progresso nunca pra tras (277),
  filtro de tracker na biblioteca de animes
  (281), conta Supabase, velocidade pra
  biblioteca grande (271) e atualizacao
  propria com origem/tamanho/SHA-256.

## O que nao cabe ou esta adiado

- Marca e visual dele (paleta, logo, barra
  flutuante do jeito dele): fora; a identidade
  do INKVERSE e roxo/ciano com preto absoluto
  e os layouts escolhiveis que ja existem.
- Fonte embutida e scraping especifico: fora,
  como sempre; fonte aqui e cadastrada pelo
  usuario.
- Cor dinamica seguindo a capa: briga com a
  identidade, fora como nas outras referencias.

## O que entrou

Filtro por genero na fileira de animes da
temporada (Animes Recomendados no layout
principal), ideia do Descobrir do Kitsu X:
chips Todos + os generos presentes na lista
carregada, os mais frequentes primeiro, acima
da fileira. Tocar num genero filtra na hora,
sem rede e sem buscar de novo (os generos ja
vinham na resposta do AniList e so apareciam
no cartao); tocar de novo ou em Todos volta
a lista inteira. O numero de posicao no canto
da capa continua sendo o do ranking original,
nao o da lista filtrada. Se uma atualizacao
trouxer lista sem o genero escolhido, o
filtro volta pra Todos sozinho em vez de
mostrar fileira vazia. Nada nasce ligado:
sem tocar em chip, a fileira e a mesma de
antes.

## Fila do Kitsu X pras proximas fatias

1. Recentes agrupados por obra expansivel
   (Novos/Todos/Agrupados dele) nos dois
   lados, sem perder o agrupado por dia.
2. Tentar de novo uma fonte so na busca
   global, mantendo os resultados das outras
   (casa com a busca igual ao manga, 276).
3. Erro de download com detalhe copiavel
   pra reportar, nos dois lados.
4. Resumo da atualizacao programada com
   novidades, pulados e erros separados
   (casa com a fila do 280).
5. Descobrir com estreias e tendencias alem
   da temporada, secoes com cache proprio
   que falham sem derrubar as outras.
6. Progresso do episodio desenhado na capa
   do Continuar assistindo do Inicio.
