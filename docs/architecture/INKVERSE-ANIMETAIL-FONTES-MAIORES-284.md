# INKVERSE — Animetail conferido, fontes
# maiores primeiro na atualizacao (pacote 284)

Link que o Jefferson mandou em 2027-01-01:
github.com/Animetailapp/Animetail, clone
raso conferido em 2027-01-01 (commit do
dia: Cast do audio separado do video).
Nada subiu inteiro e nenhum codigo foi
copiado; a fatia e comportamento, com
codigo proprio.

## O que o repositorio e, e a licenca

- Animetail: player e leitor completo
  baseado no Mihon/Aniyomi. Feed
  multimidia no Inicio com filmes, series,
  anime e manga, carrossel principal com
  tendencias TMDB/AniList, notas reais dos
  trackers (MAL/AniList/TMDB) nos cartoes,
  Cast, Discord Rich Presence pra manga e
  anime, torrent, temas e fontes por
  repositorio cadastrado, sem conteudo
  embutido.
- Licenca Apache 2.0, conferida no
  LICENSE e no README do repositorio,
  como ja estava registrado desde
  2026-12-27: adaptar com credito.
- Changelog atual dele traz, entre outras
  coisas: formato de hora configuravel,
  atualizar primeiro as fontes com mais
  itens, backup mais rapido e com menos
  memoria, tracker Comick e confirmacao
  ao tirar da biblioteca.

## O que ja existia (nao refeito)

- Player MPV completo, play direto na
  maior qualidade com folha HQ (259),
  pulo inteligente com tempos guardados
  (279), torrent (251, 272), Cast,
  legendas da internet com chave dele
  (172) e previa da legenda (280).
- Fontes e lojas cadastradas pelo usuario,
  Navegar de anime igual ao manga (275),
  busca global igual ao manga (276), busca
  por voz (278), pesquisa atravessando
  filtros (263), aviso de escondidas com
  Mostrar (250).
- Biblioteca com categorias, pastas, capa
  personalizada, selecao em lote, filtro
  de tracker (281), atualizacoes agrupadas
  por dia com erros em portugues, Feed de
  buscas salvas, historico, downloads
  offline, widget de proximos episodios,
  calendario e estatisticas.
- Trackers dos dois lados, inclusive
  MangaUpdates e MangaBaka, com progresso
  nunca pra tras (277).
- Inicio com banner Em alta girando (248),
  recomendacoes pelo que ele le/assiste
  (187) e Continuar lendo e assistindo.
- Confirmacao ao tirar manga da biblioteca
  ja existe nos detalhes do manga, e a
  atualizacao do manga ja ordena as fontes
  da maior pra menor.
- Velocidade pra biblioteca grande:
  carimbo da Biblioteca de animes e lojas
  em paralelo (271).

## O que nao cabe ou esta adiado

- Android TV: item 53, adiado por ele em
  2026-12-30.
- Cor dinamica do sistema (monet) e cor
  seguindo a capa: briga com a identidade
  roxo/ciano e o preto absoluto; so como
  opcao se ele pedir.
- Marca dele, fonte embutida e scraping
  especifico: fora, como sempre.

## O que entrou

Na atualizacao da Biblioteca de animes,
as fontes de cada pagina agora comecam
da maior pra menor, igual a atualizacao
do manga e a ideia do changelog atual do
Animetail. Antes a ordem era a de
aparecimento na pagina do banco. Como so
3 fontes verificam ao mesmo tempo (um
anime por vez dentro da fonte, pra nao
martelar o site), a fonte com mais
animes comecando logo evita que ela fique
pro fim e segure a rodada inteira
sozinha, o que pesa na biblioteca dele
de ~94 mil animes. Nada muda no que e
verificado, no limite da rodada
automatica, no intervalo por obra nem
nos erros: so a ordem de comeco das
fontes dentro da pagina.

## Fila do Animetail pras proximas fatias

1. Feed multimidia no Inicio com
   tendencias e notas dos trackers nos
   cartoes, sem chave embutida (chave dele
   so no aparelho, se precisar).
2. Cast do audio separado do video, e o
   mesmo pra DLNA.
3. Agrupar a biblioteca por tags/generos
   e editar informacoes da obra.
4. Economia de dados nas imagens das
   paginas, desligada por padrao.
5. Formato de hora configuravel e backup
   com menos memoria pra biblioteca
   grande.
6. Tracker Comick com vinculo manual
   (Hikka e Discord Rich Presence ja
   estao nas filas do Animiru/Zangetsu).
