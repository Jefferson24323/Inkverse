#!/usr/bin/env python3
# INKVERSE pacote 295: primeira fatia do link
# github.com/Seguaz/Nekoyomi que o Jefferson
# mandou em 2027-01-01, conferido contra o
# app atual. Nekoyomi: player de anime e
# leitor de manga Android baseado no Aniyomi
# (Mihon), focado em biblioteca grande,
# migracao, organizacao e personalizacao,
# sem conteudo embutido. Licenca Apache 2.0
# (LICENSE do repositorio): adaptar com
# credito; a ideia entra com codigo proprio.
# Quase tudo ja existe: fontes e lojas
# cadastradas, player MPV, leitor, busca,
# biblioteca com categorias, migracao,
# downloads, historico, trackers,
# legendas da internet com chave dele (172),
# menu inferior personalizavel, icones do
# app e atualizacao agendada desligada.
# O que faltava e entra, destaque do
# Nekoyomi (ordenar manga por vezes lido e
# anime por vezes assistido): a Biblioteca
# de mangas ganha a ordem "Contagem de
# lidos" e a de animes ganha "Contagem de
# assistidos", usando contagens que a
# consulta ja traz, sem consulta nova e
# sem pesar na biblioteca grande dele.
# Sobre o 294, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — Nekoyomi conferido, ordenar
# por lidos e assistidos (pacote 295)

Link que o Jefferson mandou em 2027-01-01:
github.com/Seguaz/Nekoyomi. Clone raso
conferido e apagado; nada subiu inteiro e
nenhum codigo foi copiado.

## O que o repositorio e, e a licenca

- Nekoyomi: player de anime e leitor de
  manga Android baseado no Aniyomi, que
  vem do Mihon. Mantem leitor, player,
  trackers e biblioteca do ecossistema e
  soma foco em biblioteca grande:
  agrupar titulos relacionados em serie
  personalizada, migracao em massa com
  revisao, fontes preferidas/excluidas na
  migracao, legendas online pelo
  OpenSubtitles, fixar no topo, ordenar
  por vezes lido/assistido, releituras e
  reassistidas, abas e opacidade da barra
  de navegacao e fundo com capa borrada.
  Sem conteudo embutido; fontes vem de
  repositorios cadastrados.
- Licenca Apache 2.0, conferida no
  LICENSE. Adaptar com credito; a fatia
  entrou com codigo proprio.

## O que ja existia (nao refeito)

- Fontes e lojas cadastradas pelo usuario
  nos dois lados, Navegar de anime igual
  ao manga (275), busca global igual ao
  manga (276) e busca por voz (278).
- Player MPV com play direto na maior
  qualidade (259), pulo com tempos
  guardados offline (279), torrent (251,
  272), legendas da internet com chave
  dele (172) e previa da legenda (280).
- Biblioteca com categorias, pastas,
  selecao em lote, migracao, filtro de
  tracker no anime (281), historico,
  downloads, calendario, estatisticas,
  trackers dos dois lados inclusive
  MangaBaka, menu inferior
  personalizavel, icones do app,
  atualizacao agendada desligada por
  padrao e velocidade pra biblioteca
  grande (271).

## O que nao cabe ou esta adiado

- Marca e nome dele: fora.
- Fonte embutida e scraping especifico:
  fora, como sempre; fonte aqui e
  cadastrada pelo usuario.
- Fundo com capa borrada e cor seguindo
  a capa: conferir contra a identidade
  roxo/ciano e o preto absoluto antes de
  qualquer fatia.

## O que entrou

Ordenar por vezes lido e assistido,
destaque do Nekoyomi, nos dois lados:

- Biblioteca de mangas: ordem nova
  "Contagem de lidos" na folha Ordenar,
  ao lado da contagem de nao lidos. O
  tipo novo usa um valor livre da mascara
  de ordenacao da categoria, entao a
  escolha fica salva por categoria igual
  as outras ordens, e o comparador usa a
  contagem de capitulos lidos que a
  consulta da biblioteca ja traz.
- Biblioteca de animes: ordem nova
  "Contagem de assistidos" na aba
  Ordenar, usando os episodios assistidos
  que a lista ja carrega. Toque de novo
  inverte crescente/decrescente, igual as
  outras ordens, e a escolha fica salva.

Nenhuma consulta nova, nada automatico
nasce ligado e nenhuma ordem antiga muda
de numero ou de comportamento.

## Fila do Nekoyomi pras proximas fatias

1. Serie personalizada agrupando titulos
   relacionados numa capa so, expansivel
   na biblioteca (casa com mesclar anime
   da fila do Anikku, 281).
2. Migracao em massa com revisao de cada
   correspondencia antes de comecar, com
   fontes preferidas, fontes excluidas e
   filtro de idioma dos candidatos.
3. Fixar titulo no topo da categoria,
   manga e anime (fila do Anikku, 281).
4. Contar releituras e reassistidas por
   titulo, sem apagar o progresso atual.
5. Tracker MangaUpdates com login dele e
   vinculo manual, igual aos outros.
6. Opacidade e tamanho do icone da barra
   de navegacao, e fundo com capa borrada
   conferindo a identidade antes.
7. Reducao experimental de corte de tela
   no player, desligada por padrao.
"""

CHANGELOG = """
## INKVERSE pacote 295
- Primeira fatia do link do Nekoyomi
  conferido contra o app: player de anime
  e leitor de manga baseado no Aniyomi,
  licenca Apache 2.0, adaptar com credito.
  Quase tudo ja existia. Entra o destaque
  dele de ordenar por vezes lido e
  assistido: Biblioteca de mangas ganha
  "Contagem de lidos" e a de animes ganha
  "Contagem de assistidos", com contagens
  que as consultas ja trazem.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 294" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 294 ainda nao aplicado; abortando sem escrever.")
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


# 1) Manga: tipo de ordem novo por capitulos
# lidos, valor livre da mascara atual.
SORT = (
    "domain/src/main/java/tachiyomi/domain/"
    "library/model/LibrarySortMode.kt"
)
trocar(
    SORT,
    "        data object TrackerMean : Type(0b00100000)\n"
    "        data object Random : Type(0b00111100)\n",
    "        data object TrackerMean : Type(0b00100000)\n"
    "        // INKVERSE pacote 295: ordenar por capitulos\n"
    "        // lidos, ideia do Nekoyomi (Apache 2.0).\n"
    "        data object ReadCount : Type(0b00100100)\n"
    "        data object Random : Type(0b00111100)\n",
    "data object ReadCount",
)
trocar(
    SORT,
    "                Type.TrackerMean,\n"
    "                Type.Random,\n",
    "                Type.TrackerMean,\n"
    "                Type.ReadCount,\n"
    "                Type.Random,\n",
    "Type.ReadCount,",
)
trocar(
    SORT,
    '                    "TRACKER_MEAN" -> Type.TrackerMean\n'
    '                    "RANDOM" -> Type.Random\n',
    '                    "TRACKER_MEAN" -> Type.TrackerMean\n'
    '                    "READ_COUNT" -> Type.ReadCount\n'
    '                    "RANDOM" -> Type.Random\n',
    '"READ_COUNT" -> Type.ReadCount',
)
trocar(
    SORT,
    '            Type.TrackerMean -> "TRACKER_MEAN"\n'
    '            Type.Random -> "RANDOM"\n',
    '            Type.TrackerMean -> "TRACKER_MEAN"\n'
    '            Type.ReadCount -> "READ_COUNT"\n'
    '            Type.Random -> "RANDOM"\n',
    'Type.ReadCount -> "READ_COUNT"',
)

# 2) Manga: comparador pela contagem que a
# consulta da biblioteca ja traz.
VIEWMODEL = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "library/LibraryViewModel.kt"
)
trocar(
    VIEWMODEL,
    "                LibrarySort.Type.TrackerMean -> {\n",
    "                LibrarySort.Type.ReadCount -> {\n"
    "                    manga1.libraryManga.readCount\n"
    "                        .compareTo(manga2.libraryManga.readCount)\n"
    "                }\n"
    "                LibrarySort.Type.TrackerMean -> {\n",
    "libraryManga.readCount",
)

# 3) Manga: opcao na folha Ordenar.
DIALOGO = (
    "app/src/main/java/eu/kanade/presentation/"
    "library/LibrarySettingsDialog.kt"
)
trocar(
    DIALOGO,
    "            MR.strings.action_sort_unread_count"
    " to LibrarySort.Type.UnreadCount,\n",
    "            MR.strings.action_sort_unread_count"
    " to LibrarySort.Type.UnreadCount,\n"
    "            MR.strings.action_sort_read_count"
    " to LibrarySort.Type.ReadCount,\n",
    "action_sort_read_count",
)

# 4) Anime: ordem nova por episodios
# assistidos, numero novo no fim pra nao
# mudar o significado das ordens salvas.
BIBLIOTECA_ANIME = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeBiblioteca.kt"
)
trocar(
    BIBLIOTECA_ANIME,
    "                6 -> lista.shuffled(Random(sementeAleatoria))\n",
    "                6 -> lista.shuffled(Random(sementeAleatoria))\n"
    "                7 -> lista.sortedBy { it.assistidos }\n",
    "7 -> lista.sortedBy { it.assistidos }",
)
trocar(
    BIBLIOTECA_ANIME,
    "                        stringResource(MR.strings.ink_aleatorio),\n",
    "                        stringResource(MR.strings.ink_aleatorio),\n"
    "                        stringResource(\n"
    "                            MR.strings.ink_contagem_de_assistidos,\n"
    "                        ),\n",
    "ink_contagem_de_assistidos",
)

# 5) Textos novos nos tres idiomas.
for idioma, lidos, assistidos in [
    ("base", "Read count", "Watched count"),
    ("pt-rBR", "Contagem de lidos", "Contagem de assistidos"),
    ("pt", "Contagem de lidos", "Contagem de assistidos"),
]:
    caminho = (
        "i18n/src/commonMain/moko-resources/"
        + idioma
        + "/strings.xml"
    )
    texto = ler(caminho)
    for ancora in [
        'name="action_sort_unread_count"',
        'name="ink_contagem_de_nao_vistos"',
    ]:
        if texto.count(ancora) != 1:
            print("Ancora nao unica em " + caminho + ": " + ancora)
            sys.exit(1)
    linhas = texto.splitlines(keepends=True)
    saida = []
    for linha in linhas:
        saida.append(linha)
        if 'name="action_sort_unread_count"' in linha:
            if 'name="action_sort_read_count"' not in texto:
                saida.append(
                    '    <string name="action_sort_read_count">'
                    + lidos
                    + "</string>\n"
                )
        if 'name="ink_contagem_de_nao_vistos"' in linha:
            if 'name="ink_contagem_de_assistidos"' not in texto:
                saida.append(
                    '    <string name="ink_contagem_de_assistidos">'
                    + assistidos
                    + "</string>\n"
                )
    gravar(caminho, "".join(saida))

# 6) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-NEKOYOMI-ORDENAR-LIDOS-295.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 295" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "ordenar a biblioteca por quantos" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- Agora da pra ordenar a biblioteca por quantos\n"
        "  capitulos voce ja leu e, na de animes, por quantos\n"
        "  episodios ja assistiu, na folha Ordenar.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- You can now sort the library by how many chapters\n"
        "  you have read and, in the anime library, by how\n"
        "  many episodes you have watched, in the Sort sheet.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 295 aplicado.")
