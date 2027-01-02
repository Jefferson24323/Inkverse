# Pacote 353 - Capas de anime com a fonte
# junto nas outras telas (biblioteca,
# detalhes, historico e o resto).
#
# "Proximo" dele de 2027-01-02 07:49. A
# fila do AniZen fechou no 352; esta e a
# fatia registrada desde o pacote 340:
# la a grade da fonte ganhou o modelo
# CapaFonteAnime (cliente e cabecalhos da
# fonte, cache, nova tentativa), mas as
# outras telas de anime continuaram
# passando a URL crua pro carregador de
# imagem. Fonte que protege a imagem
# devolve erro e a capa some nessas
# telas, mesmo abrindo na grade.
#
# Conferido no codigo atual: passavam URL
# crua a Biblioteca de animes (grade e
# lista), os detalhes (fundo do cabecalho,
# capa do cabecalho, relacionados,
# miniatura do episodio, capa ampliada e
# salvar/compartilhar a capa), o Historico
# de animes, o historico unificado, o
# Continuar assistindo, as Atualizacoes, o
# Calendario, os Downloads, o Migrar (aba
# e busca do destino), as listas da Play,
# o Quero assistir depois, o Sortear, o
# widget de proximos episodios e o
# Continuar do Inicio (mangas e animes,
# que nem guardava a fonte do item).
#
# Ja usavam o modelo e nao foram refeitos:
# grade e lista da fonte aberta, Feed,
# busca global de anime e busca unificada
# (340, 345, 346). Capa do AniList
# (temporada, ordem pra assistir, elenco)
# e icone de loja nao vem de fonte
# instalada, entao continuam na URL crua,
# que e o certo pra elas.
#
# Entrou: toda capa vinda de fonte passa
# pelo CapaFonteAnime com a fonte do item,
# reusando o buscador do pacote 340 sem
# mudar cache nem comportamento de quem ja
# carregava. O Continuar do Inicio ganhou
# a fonte do item (mangas e animes) e o
# mangá passa pelo modelo de capa dele,
# igual ao resto do app. Sem texto novo,
# sem migracao, sem workflow.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 352\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 352 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def trocar(caminho, ancora, novo, vezes=1):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if ancora not in texto:
        print(f"Ancora nao achada em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    if texto.count(ancora) > vezes:
        print(f"Ancora nao unica em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, novo), encoding="utf-8")


def importar(caminho, ancora, linha, antes=False):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if linha in texto:
        return
    if texto.count(ancora) != 1:
        print(f"Import ancora nao unica em {caminho}: {ancora!r}")
        sys.exit(1)
    if antes:
        texto = texto.replace(ancora, linha + "\n" + ancora)
    else:
        texto = texto.replace(ancora, ancora + "\n" + linha)
    p.write_text(texto, encoding="utf-8")


def criar(caminho, conteudo, marca):
    p = raiz / caminho
    if p.exists() and marca in p.read_text(encoding="utf-8"):
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


ANIME = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
IMP = "import eu.kanade.tachiyomi.data.coil.CapaFonteAnime"


def modelo(indent, fonte, url, bib):
    return (
        indent + "// INKVERSE pacote 353: capa com a fonte\n"
        + indent + "// junto, nao a URL crua (340).\n"
        + indent + "model = CapaFonteAnime(\n"
        + indent + "    fonteId = " + fonte + ",\n"
        + indent + "    url = " + url + ",\n"
        + indent + "    naBiblioteca = " + bib + ",\n"
        + indent + "),"
    )


# 1) Biblioteca, historico, continuar,
#    atualizacoes, calendario, downloads,
#    migrar, listas, depois e sortear:
#    o item ja guarda a fonte dele.
trocas = [
    # arquivo, ancora do import, indent,
    # modelo antigo, fonte, url, biblioteca,
    # vezes
    (
        "AnimeBiblioteca.kt",
        "import eu.kanade.tachiyomi.animesource.model.SAnime",
        " " * 20, "model = anime.capa,",
        "anime.fonteId", "anime.capa.orEmpty()",
        "true", 2,
    ),
    (
        "AnimeHistorico.kt",
        "import eu.kanade.tachiyomi.animesource.model.SEpisode",
        " " * 24, "model = capa,",
        "item.fonteId", "capa", "item.naBiblioteca", 1,
    ),
    (
        "HistoricoUnificado.kt",
        "import eu.kanade.tachiyomi.animesource.model.SAnime",
        " " * 16, "model = capa,",
        "item.fonteId", "capa", "item.naBiblioteca", 1,
    ),
    (
        "ContinuarAssistindo.kt",
        "import eu.kanade.tachiyomi.animesource.model.SEpisode",
        " " * 20, "model = capa,",
        "item.fonteId", "capa", "item.naBiblioteca", 1,
    ),
    (
        "AnimeCalendario.kt",
        "import eu.kanade.tachiyomi.animesource.model.SAnime",
        " " * 20, "model = item.capa,",
        "item.fonteId", "item.capa.orEmpty()", "true", 1,
    ),
    (
        "AnimeDownloadsScreen.kt",
        "import eu.kanade.presentation.theme.cantoCartao",
        " " * 24, "model = espaco.capa,",
        "espaco.fonteId", "espaco.capa.orEmpty()",
        "true", 1,
    ),
    (
        "AnimeDownloadsScreen.kt",
        None,
        " " * 24, "model = item.capa,",
        "item.fonteId", "item.capa.orEmpty()", "true", 1,
    ),
    (
        "AnimeMigrarTab.kt",
        "import eu.kanade.tachiyomi.animesource.model.SAnime",
        " " * 52, "model = anime.capa,",
        "anime.fonteId", "anime.capa.orEmpty()",
        "true", 1,
    ),
    (
        "AnimeMigracao.kt",
        "import eu.kanade.tachiyomi.animesource.model.SAnime",
        " " * 48, "model = capa,",
        "fonteDestino?.id ?: -1L", "capa", "false", 1,
    ),
    (
        "ListasPlay.kt",
        "import eu.kanade.presentation.theme.cantoCapa",
        " " * 20, "model = item.capa,",
        "item.fonteId", "item.capa.orEmpty()", "false", 1,
    ),
    (
        "QueroAssistirDepois.kt",
        "import eu.kanade.presentation.theme.cantoCapa",
        " " * 20, "model = item.capa,",
        "item.fonteId", "item.capa.orEmpty()",
        "item.naBiblioteca", 1,
    ),
    (
        "SortearEpisodio.kt",
        "import eu.kanade.presentation.theme.cantoCartao",
        " " * 32, "model = atual.capa,",
        "atual.fonteId", "atual.capa.orEmpty()",
        "true", 1,
    ),
]
for arquivo, imp, indent, antigo, fonte, url, bib, vezes in trocas:
    if imp is not None:
        importar(ANIME + arquivo, imp, IMP)
    trocar(
        ANIME + arquivo,
        indent + antigo,
        modelo(indent, fonte, url, bib),
        vezes,
    )

# Atualizacoes: o import entra antes do
# data.download, na ordem da casa.
importar(
    ANIME + "AnimeAtualizacoes.kt",
    "import eu.kanade.tachiyomi.data.download.model.Download",
    IMP,
    antes=True,
)
trocar(
    ANIME + "AnimeAtualizacoes.kt",
    " " * 28 + "model = item.capa,",
    modelo(
        " " * 28, "item.fonteId",
        "item.capa.orEmpty()", "true",
    ),
)

# 2) Detalhes: cabecalho, relacionados,
#    miniatura do episodio, capa ampliada
#    e salvar/compartilhar com a fonte.
DET = ANIME + "AnimeDetailsScreen.kt"
importar(
    DET,
    "import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource",
    IMP,
)
# Cabecalho recebe a fonte e a biblioteca.
trocar(
    DET,
    "private fun CabecalhoAnime(\n"
    "    anime: SAnime?,\n"
    "    nomeFonte: String,",
    "private fun CabecalhoAnime(\n"
    "    anime: SAnime?,\n"
    "    // INKVERSE pacote 353: fonte do anime\n"
    "    // pra capa baixar com o acesso dela.\n"
    "    fonteId: Long,\n"
    "    naBiblioteca: Boolean = false,\n"
    "    nomeFonte: String,",
)
trocar(
    DET,
    "                        CabecalhoAnime(\n"
    "                            anime = anime,\n",
    "                        CabecalhoAnime(\n"
    "                            anime = anime,\n"
    "                            fonteId = fonteId,\n"
    "                            naBiblioteca = naBiblioteca,\n",
)
# Fundo do cabecalho.
trocar(
    DET,
    "            AsyncImage(\n"
    "                model = capa,\n"
    "                contentDescription = null,",
    "            AsyncImage(\n"
    + modelo(
        " " * 16, "fonteId", "capa",
        "naBiblioteca && capaPersonalizada == null",
    )
    + "\n                contentDescription = null,",
)
# Capa do cabecalho (MangaCover.Book).
trocar(
    DET,
    "                data = capa,\n"
    "                contentDescription = stringResource(MR.strings.ink_capa_do_anime),",
    "                // INKVERSE pacote 353: capa com a\n"
    "                // fonte junto, nao a URL crua.\n"
    "                data = CapaFonteAnime(\n"
    "                    fonteId = fonteId,\n"
    "                    url = capa,\n"
    "                    naBiblioteca = naBiblioteca &&\n"
    "                        capaPersonalizada == null,\n"
    "                ),\n"
    "                contentDescription = stringResource(MR.strings.ink_capa_do_anime),",
)
# Relacionados: a fonte vem do grupo.
trocar(
    DET,
    "                CapaRelacionado(\n"
    "                    anime = relacionado,\n",
    "                CapaRelacionado(\n"
    "                    anime = relacionado,\n"
    "                    fonteId = fonteId,\n",
)
trocar(
    DET,
    "private fun CapaRelacionado(\n"
    "    anime: SAnime,\n"
    "    naBiblioteca: Boolean,",
    "private fun CapaRelacionado(\n"
    "    anime: SAnime,\n"
    "    fonteId: Long,\n"
    "    naBiblioteca: Boolean,",
)
trocar(
    DET,
    "            AsyncImage(\n"
    "                model = capa,\n"
    "                contentDescription = anime.title,",
    "            AsyncImage(\n"
    + modelo(" " * 16, "fonteId", "capa", "naBiblioteca")
    + "\n                contentDescription = anime.title,",
)
# Miniatura solta dos detalhes.
trocar(
    DET,
    "private fun CapaMiniatura(capa: String?, titulo: String) {",
    "private fun CapaMiniatura(\n"
    "    capa: String?,\n"
    "    titulo: String,\n"
    "    fonteId: Long,\n"
    ") {",
)
trocar(
    DET,
    "                model = capa,\n"
    "                contentDescription = titulo,",
    modelo(" " * 16, "fonteId", "capa", "false")
    + "\n                contentDescription = titulo,",
)
# Miniatura do episodio.
trocar(
    DET,
    "                                    ItemEpisodio(\n"
    "                                        episodio = episodio,\n",
    "                                    ItemEpisodio(\n"
    "                                        episodio = episodio,\n"
    "                                        fonteId = fonteId,\n",
)
trocar(
    DET,
    "private fun ItemEpisodio(\n"
    "    episodio: SEpisode,\n",
    "private fun ItemEpisodio(\n"
    "    episodio: SEpisode,\n"
    "    fonteId: Long,\n",
)
trocar(
    DET,
    " " * 24 + "model = miniatura,",
    modelo(" " * 24, "fonteId", "miniatura", "false"),
)
# Capa ampliada e salvar/compartilhar.
trocar(
    DET,
    "                DialogoCapaAnime(\n"
    "                    anime = atual,\n",
    "                DialogoCapaAnime(\n"
    "                    anime = atual,\n"
    "                    fonteId = fonteId,\n",
)
trocar(
    DET,
    "private fun DialogoCapaAnime(\n"
    "    anime: SAnime,\n",
    "private fun DialogoCapaAnime(\n"
    "    anime: SAnime,\n"
    "    fonteId: Long,\n",
)
trocar(
    DET,
    "            CapaComZoomAnime(\n"
    "                modelo = capaExibida,\n",
    "            CapaComZoomAnime(\n"
    "                // INKVERSE pacote 353: capa ampliada\n"
    "                // com a fonte junto, nao a URL crua.\n"
    "                modelo = CapaFonteAnime(\n"
    "                    fonteId = fonteId,\n"
    "                    url = capaExibida.orEmpty(),\n"
    "                    naBiblioteca =\n"
    "                        capaPersonalizada == null,\n"
    "                ),\n",
)
trocar(
    DET,
    "                                val ok = compartilharCapaAnime(\n"
    "                                    context,\n"
    "                                    anime,\n"
    "                                    capaExibida,\n"
    "                                )",
    "                                val ok = compartilharCapaAnime(\n"
    "                                    context,\n"
    "                                    anime,\n"
    "                                    fonteId,\n"
    "                                    capaExibida,\n"
    "                                )",
)
trocar(
    DET,
    "                                val ok = salvarCapaAnime(\n"
    "                                    context,\n"
    "                                    anime,\n"
    "                                    capaExibida,\n"
    "                                )",
    "                                val ok = salvarCapaAnime(\n"
    "                                    context,\n"
    "                                    anime,\n"
    "                                    fonteId,\n"
    "                                    capaExibida,\n"
    "                                )",
)
trocar(
    DET,
    "private suspend fun bitmapDaCapa(\n"
    "    context: Context,\n"
    "    capa: String?,\n"
    "): Bitmap? {",
    "private suspend fun bitmapDaCapa(\n"
    "    context: Context,\n"
    "    fonteId: Long,\n"
    "    capa: String?,\n"
    "): Bitmap? {",
)
trocar(
    DET,
    "                .data(capa)\n"
    "                .size(Size.ORIGINAL)",
    "                // INKVERSE pacote 353: baixar a capa\n"
    "                // com o acesso da fonte, nao a URL crua.\n"
    "                .data(\n"
    "                    CapaFonteAnime(\n"
    "                        fonteId = fonteId,\n"
    "                        url = capa,\n"
    "                    ),\n"
    "                )\n"
    "                .size(Size.ORIGINAL)",
)
trocar(
    DET,
    "private suspend fun salvarCapaAnime(\n"
    "    context: Context,\n"
    "    anime: SAnime,\n"
    "    capa: String?,\n"
    "): Boolean {\n"
    "    val bitmap = bitmapDaCapa(context, capa)",
    "private suspend fun salvarCapaAnime(\n"
    "    context: Context,\n"
    "    anime: SAnime,\n"
    "    fonteId: Long,\n"
    "    capa: String?,\n"
    "): Boolean {\n"
    "    val bitmap = bitmapDaCapa(context, fonteId, capa)",
)
trocar(
    DET,
    "private suspend fun compartilharCapaAnime(\n"
    "    context: Context,\n"
    "    anime: SAnime,\n"
    "    capa: String?,\n"
    "): Boolean {\n"
    "    val bitmap = bitmapDaCapa(context, capa)",
    "private suspend fun compartilharCapaAnime(\n"
    "    context: Context,\n"
    "    anime: SAnime,\n"
    "    fonteId: Long,\n"
    "    capa: String?,\n"
    "): Boolean {\n"
    "    val bitmap = bitmapDaCapa(context, fonteId, capa)",
)

# Capa ampliada aceita o modelo com a fonte.
FINOS = ANIME + "AnimeDetalhesFinos.kt"
trocar(
    FINOS,
    "fun CapaComZoomAnime(\n"
    "    modelo: String?,",
    "fun CapaComZoomAnime(\n"
    "    // INKVERSE pacote 353: modelo de imagem\n"
    "    // qualquer (capa com a fonte junto).\n"
    "    modelo: Any?,",
)

# 3) Widget de proximos episodios.
WIDGET = ANIME + "WidgetProximosEpisodios.kt"
importar(
    WIDGET,
    "import eu.kanade.tachiyomi.R",
    IMP,
)
trocar(
    WIDGET,
    "            val capa = capaBitmap(context, item.capa)",
    "            val capa = capaBitmap(\n"
    "                context,\n"
    "                item.fonteId,\n"
    "                item.capa,\n"
    "            )",
)
trocar(
    WIDGET,
    "    private suspend fun capaBitmap(\n"
    "        context: Context,\n"
    "        capa: String?,\n"
    "    ): Bitmap? {",
    "    private suspend fun capaBitmap(\n"
    "        context: Context,\n"
    "        fonteId: Long,\n"
    "        capa: String?,\n"
    "    ): Bitmap? {",
)
trocar(
    WIDGET,
    "                .data(capa)\n"
    "                .size(96, 128)",
    "                // INKVERSE pacote 353: capa do widget\n"
    "                // com a fonte junto, nao a URL crua.\n"
    "                .data(\n"
    "                    CapaFonteAnime(\n"
    "                        fonteId = fonteId,\n"
    "                        url = capa,\n"
    "                        naBiblioteca = true,\n"
    "                    ),\n"
    "                )\n"
    "                .size(96, 128)",
)

# 4) Continuar do Inicio: o item passa a
#    guardar a fonte, nos dois lados, e a
#    capa usa o modelo de cada lado.
DOMINIO = (
    "domain/src/main/java/app/inkverse/"
    "domain/progress/UnifiedProgress.kt"
)
trocar(
    DOMINIO,
    "    val thumbnailUrl: String?,\n"
    "    val position: Long,",
    "    val thumbnailUrl: String?,\n"
    "    // INKVERSE pacote 353: fonte do item,\n"
    "    // pra capa baixar com o acesso dela\n"
    "    // em vez da URL crua.\n"
    "    val sourceId: Long? = null,\n"
    "    val position: Long,",
)
IMPL = (
    "data/src/main/java/tachiyomi/data/"
    "progress/UnifiedProgressRepositoryImpl.kt"
)
trocar(
    IMPL,
    "                    thumbnailUrl = history.coverData.url,\n",
    "                    thumbnailUrl = history.coverData.url,\n"
    "                    sourceId = history.coverData.sourceId,\n",
)
trocar(
    IMPL,
    "                    thumbnailUrl = anime.thumbnailUrl,\n",
    "                    thumbnailUrl = anime.thumbnailUrl,\n"
    "                    sourceId = anime.sourceId.value,\n",
)

AJUDANTE = (
    "// INKVERSE pacote 353: capa do Continuar\n"
    "// com a fonte junto nos dois lados, nao\n"
    "// a URL crua (340). Sem fonte guardada,\n"
    "// cai na URL como antes.\n"
    "private fun modeloCapaContinuar(\n"
    "    entry: UnifiedProgressEntry,\n"
    "): Any? {\n"
    "    val url = entry.thumbnailUrl ?: return null\n"
    "    val fonteId = entry.sourceId ?: return url\n"
    "    return if (entry.mediaType ==\n"
    "        ProgressMediaType.ANIME\n"
    "    ) {\n"
    "        CapaFonteAnime(\n"
    "            fonteId = fonteId,\n"
    "            url = url,\n"
    "            naBiblioteca = true,\n"
    "        )\n"
    "    } else {\n"
    "        MangaCover(\n"
    "            mangaId = entry.mediaId.toLongOrNull()\n"
    "                ?: 0L,\n"
    "            sourceId = fonteId,\n"
    "            isMangaFavorite = true,\n"
    "            url = url,\n"
    "            lastModified = null,\n"
    "        )\n"
    "    }\n"
    "}\n"
    "\n"
)

INICIO = (
    "app/src/main/java/eu/kanade/tachiyomi/"
    "ui/inicio/InicioLayouts.kt"
)
importar(INICIO, "import eu.kanade.tachiyomi.R", IMP)
importar(
    INICIO,
    "import tachiyomi.i18n.MR",
    "import tachiyomi.domain.manga.model.MangaCover",
    antes=True,
)
trocar(
    INICIO,
    "model = entry.thumbnailUrl,",
    "model = modeloCapaContinuar(entry),",
    vezes=4,
)
trocar(
    INICIO,
    "@Composable\nprivate fun lembrarPedidoImagemBanner(",
    AJUDANTE
    + "@Composable\nprivate fun lembrarPedidoImagemBanner(",
)

SECAO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "inicio/continuefeed/SecaoContinuarUnificado.kt"
)
importar(
    SECAO,
    "import eu.kanade.presentation.theme.LocalAppLayout",
    IMP,
)
importar(
    SECAO,
    "import tachiyomi.i18n.MR",
    "import tachiyomi.domain.manga.model.MangaCover",
    antes=True,
)
trocar(
    SECAO,
    "model = entry.thumbnailUrl,",
    "model = modeloCapaContinuar(entry),",
)
trocar(
    SECAO,
    "@Composable\nprivate fun CartaoProgressoUnificado(",
    AJUDANTE
    + "@Composable\nprivate fun CartaoProgressoUnificado(",
)

# 5) Documento da fatia.
criar(
    "docs/architecture/INKVERSE-CAPAS-ANIME-FONTE-353.md",
    "# Capas de anime com a fonte junto (353)\n"
    "\n"
    "\"Proximo\" dele de 2027-01-02 07:49, depois\n"
    "da fila do AniZen fechar no 352. Fatia\n"
    "registrada desde o pacote 340: a grade da\n"
    "fonte ganhou o modelo CapaFonteAnime\n"
    "(cliente e cabecalhos da fonte, cache em\n"
    "disco, nova tentativa em falha passageira\n"
    "e endereco relativo resolvido), mas as\n"
    "outras telas de anime continuaram passando\n"
    "a URL crua pro carregador de imagem. Fonte\n"
    "que protege a imagem devolve erro e a capa\n"
    "some nessas telas, mesmo abrindo na grade.\n"
    "\n"
    "Conferido no codigo atual, passavam URL\n"
    "crua: Biblioteca de animes (grade e lista),\n"
    "detalhes (fundo e capa do cabecalho,\n"
    "relacionados, miniatura do episodio, capa\n"
    "ampliada e salvar/compartilhar a capa),\n"
    "Historico de animes, historico unificado,\n"
    "Continuar assistindo, Atualizacoes,\n"
    "Calendario, Downloads, Migrar (aba e busca\n"
    "do destino), listas da Play, Quero assistir\n"
    "depois, Sortear, widget de proximos\n"
    "episodios e o Continuar do Inicio, que nem\n"
    "guardava a fonte do item.\n"
    "\n"
    "Ja usavam o modelo e nao foram refeitos:\n"
    "grade e lista da fonte aberta, Feed, busca\n"
    "global de anime e busca unificada (340).\n"
    "Capa do AniList (temporada, ordem pra\n"
    "assistir, elenco) e icone de loja nao vem\n"
    "de fonte instalada e continuam na URL\n"
    "crua, que e o certo pra elas.\n"
    "\n"
    "Entrou: toda capa vinda de fonte passa pelo\n"
    "CapaFonteAnime com a fonte do item, reusando\n"
    "o buscador do 340 sem mudar cache nem o\n"
    "comportamento de quem ja carregava. O item\n"
    "do Continuar do Inicio ganhou a fonte\n"
    "(sourceId, sem migracao) nos dois lados: o\n"
    "anime usa o CapaFonteAnime e o manga o\n"
    "modelo de capa dele, igual ao resto do app.\n"
    "Sem texto novo, sem migracao, sem workflow.\n"
    "\n"
    "Fila registrada que ainda falta: arquivos\n"
    "MPV do usuario na pasta mpv-config com\n"
    "validacao de seguranca; Relations no menu\n"
    "dos detalhes; resto da organizacao das\n"
    "configuracoes dos dois lados em fatias;\n"
    "itens do plano 2027 e filas das\n"
    "referencias/Hikari.\n",
    "Capas de anime com a fonte junto (353)",
)

# 6) CHANGELOG e NOVIDADES.
texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 353\n" not in texto:
    changelog.write_text(
        texto.rstrip()
        + "\n\n## INKVERSE pacote 353\n"
        + "- Capas de anime com a fonte junto\n"
        + "  nas outras telas, proximo dele de\n"
        + "  2027-01-02, fatia registrada desde\n"
        + "  o 340 (grade da fonte). Biblioteca\n"
        + "  (grade e lista), detalhes (fundo e\n"
        + "  capa do cabecalho, relacionados,\n"
        + "  miniatura do episodio, capa\n"
        + "  ampliada e salvar/compartilhar),\n"
        + "  historico e historico unificado,\n"
        + "  Continuar assistindo, Atualizacoes,\n"
        + "  Calendario, Downloads, Migrar,\n"
        + "  listas da Play, Quero assistir\n"
        + "  depois, Sortear e widget passam\n"
        + "  pelo CapaFonteAnime com a fonte do\n"
        + "  item, reusando o buscador do 340.\n"
        + "  Continuar do Inicio ganhou a fonte\n"
        + "  do item nos dois lados (sourceId no\n"
        + "  UnifiedProgressEntry, sem\n"
        + "  migracao); manga usa o modelo de\n"
        + "  capa dele. Capa do AniList e icone\n"
        + "  de loja continuam na URL crua, que\n"
        + "  e o certo pra elas. Sem texto novo.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "As capas dos animes agora carregam"
if guarda not in texto:
    item = (
        "- " + guarda + " em todas as telas, "
        "não só na fonte aberta: biblioteca, "
        "detalhes, histórico, atualizações, "
        "downloads e o Continuar do Início "
        "buscam a capa do mesmo jeito, então "
        "fonte que protegia a imagem não "
        "deixa mais a capa vazia nessas "
        "telas.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace(
            "## Português\n", "## Português\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "Anime covers now load on every screen" not in texto:
    item = (
        "- Anime covers now load on every "
        "screen, not only in the open source: "
        "library, details, history, updates, "
        "downloads and the Continue row on "
        "Home fetch covers the same way, so "
        "a source that protected its images "
        "no longer leaves covers empty on "
        "those screens.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace(
            "## English\n", "## English\n\n" + item, 1
        )
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 353 aplicado.")
