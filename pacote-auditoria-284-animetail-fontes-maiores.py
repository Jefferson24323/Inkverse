#!/usr/bin/env python3
# INKVERSE pacote 284: primeira fatia do link
# do Animetail que o Jefferson mandou em
# 2027-01-01, conferido contra o app atual.
# Animetail: player e leitor completo baseado
# no Mihon/Aniyomi, com feed multimidia no
# Inicio (filmes, series, anime e manga com
# tendencias TMDB/AniList), notas dos
# trackers nos cartoes, Cast, Discord Rich
# Presence, torrent e fontes por repositorio
# cadastrado, sem conteudo embutido. Licenca
# Apache 2.0 conferida no LICENSE do
# repositorio: adaptar com credito, como ja
# estava registrado desde 2026-12-27.
# Quase tudo ja existe: player MPV, fontes e
# lojas cadastradas, buscas, biblioteca,
# historico, downloads, torrent, Cast,
# trackers dos dois lados (inclusive
# MangaUpdates), calendario, estatisticas,
# widget, conta e atualizacao propria.
# Android TV esta adiado por ele (item 53) e
# cor dinamica do sistema briga com a
# identidade roxo/ciano e o preto absoluto.
# O que faltava e entra, ideia do changelog
# atual dele (atualizar primeiro as fontes
# com mais itens) e paridade com o manga,
# cuja atualizacao ja ordena assim: na
# atualizacao da Biblioteca de animes, as
# fontes com mais animes da pagina comecam
# primeiro. Com 3 fontes ao mesmo tempo, a
# maior nao fica pro fim segurando a rodada
# inteira na biblioteca de ~94 mil animes.
# Sobre o 283, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — Animetail conferido, fontes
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
"""

CHANGELOG = """
## INKVERSE pacote 284
- Primeira fatia do link do Animetail
  conferido contra o app: player e leitor
  baseado no Mihon/Aniyomi, licenca
  Apache 2.0, adaptar com credito. Quase
  tudo ja existia; TV e cor dinamica seguem
  fora/adiados. Entra a ideia do changelog
  atual dele, que e tambem paridade com o
  manga: na atualizacao da Biblioteca de
  animes, as fontes com mais animes da
  pagina comecam primeiro, pra maior nao
  segurar a rodada inteira no fim.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 283" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 283 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


def trocar(caminho, antigo, novo, guarda):
    texto = ler(caminho)
    if guarda in texto:
        return
    if texto.count(antigo) != 1:
        print("Ancora nao unica em " + caminho + ": " + antigo[:60])
        sys.exit(1)
    gravar(caminho, texto.replace(antigo, novo, 1))


ATUALIZACOES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeAtualizacoes.kt"
)

# 1) Atualizacao de animes: fontes da pagina da
# maior pra menor, igual ao manga. A guarda e a
# linha de ordenacao, que nenhuma outra edicao
# deste pacote escreve.
trocar(
    ATUALIZACOES,
    "                coroutineScope {\n"
    "                    devidos.groupBy { it.fonteId }.entries.map { entrada ->\n",
    "                coroutineScope {\n"
    "                    // INKVERSE pacote 284: fontes com\n"
    "                    // mais animes primeiro, igual a\n"
    "                    // atualizacao do manga. Com 3 fontes\n"
    "                    // ao mesmo tempo, a maior comeca logo\n"
    "                    // e nao fica pro fim segurando a\n"
    "                    // rodada inteira sozinha.\n"
    "                    devidos.groupBy { it.fonteId }.entries\n"
    "                        .sortedByDescending { it.value.size }\n"
    "                        .map { entrada ->\n",
    ".sortedByDescending { it.value.size }",
)

# 2) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-ANIMETAIL-FONTES-MAIORES-284.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 284" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "fontes com mais animes comecam primeiro" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- Atualizar a Biblioteca de animes ficou\n"
        "  mais esperto: as fontes com mais animes comecam primeiro,\n"
        "  entao a rodada nao fica esperando uma\n"
        "  fonte grande so no final.\n",
        1,
    )
if "sources with more anime" not in texto:
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Updating the Anime Library got\n"
        "  smarter: sources with more anime\n"
        "  start first, so the round does not\n"
        "  wait on one big source at the end.\n",
        1,
    )
gravar("NOVIDADES.md", texto)

print("Pacote 284 aplicado.")
