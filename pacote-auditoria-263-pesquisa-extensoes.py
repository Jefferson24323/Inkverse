#!/usr/bin/env python3
# INKVERSE pacote 263: pesquisar extensoes acha.
# Relato dele de 2027-01-01: "quando pesquiso
# extensoes, nao aparece". Causa conferida no main:
# a busca comparava so com o que ja tinha passado
# pelos filtros de idioma/18+ (manga: GetExtensionsByType
# removia do catalogo antes da busca; anime: idioma,
# 18+ e loja oculta fora da lista) e comparava com
# acento e espaco exatos. Agora busca explicita
# atravessa idioma/18+/loja oculta/fonte desativada
# nos dois lados e compara sem acento, caixa nem
# espaco. Sem busca, nada muda: a lista segue como
# ele escolheu, com o aviso de escondidas do 250.
# Sobre o 262, sem desfazer pacote anterior.
# Idempotente e convergente de estado parcial.
import pathlib
import sys

DOC = """# INKVERSE — pesquisar extensoes acha (pacote 263)

Relato do Jefferson em 2027-01-01: "quando pesquiso
extensoes, nao aparece" (sem dizer o lado).

## Causa conferida no codigo

- Manga: `GetExtensionsByType` removia do catalogo
  o que o filtro de idioma e o aviso de conteudo
  18+ escondiam ANTES da busca; o predicado da tela
  so comparava com o que sobrou. Extensao fora do
  idioma ligado nunca aparecia pesquisando, e a
  contagem de escondidas nao passava pela busca.
- Anime: a lista de Extensoes filtrava idioma
  ativo, 18+ e loja oculta (catalogo dela fora da
  lista, pacote 249) antes de combinar com a busca;
  na aba Fontes, fonte desativada sumia da busca.
- Os dois lados comparavam com acento e espaco
  exatos ("manga livre" nao achava "MangaLivre").

## Correcao

- Busca explicita atravessa idioma, 18+, loja
  oculta e fonte desativada, nos dois lados, pra
  instalada e pra catalogo. Sem busca, a lista
  segue exatamente como ele escolheu, com o aviso
  de escondidas e o Mostrar do pacote 250; durante
  a busca o aviso some porque o resultado aparece.
- Comparacao sem acento, caixa nem espaco, e a
  busca tambem casa pacote, idioma, loja e fonte.
- Manga: escondidas por idioma/18+ ficam guardadas
  a parte (`hiddenAvailable`) so pra busca achar.
  Anime: catalogo de loja oculta fica guardado no
  estado (`extensoesLojaOculta`) so pra busca.
- Nenhuma protecao afrouxada: instalar continua
  igual, loja oculta continua fora da lista sem
  busca e nada e cadastrado ou ligado sozinho.
"""

CHANGELOG = """
## INKVERSE pacote 263

Pesquisar extensoes acha, relato dele de
2027-01-01. Causa: a busca so comparava com o que
ja tinha passado pelos filtros de idioma/18+
(manga removia do catalogo antes da busca; anime
tirava idioma, 18+, loja oculta e fonte desativada
da lista) e comparava com acento/espaco exatos.
Agora busca explicita atravessa idioma, 18+, loja
oculta e fonte desativada nos dois lados, pra
instalada e catalogo, comparando sem acento, caixa
nem espaco e casando pacote, idioma, loja e fonte.
Sem busca, lista e aviso de escondidas do 250
iguais. Doc novo INKVERSE-PESQUISA-EXTENSOES-263.md,
NOVIDADES anotado pt+en. Sem migracao.
"""

NOV_PT = "- Pesquisar extensões agora acha: a busca procura\n  em todas as lojas e idiomas, mesmo nas que estão\n  escondidas pelos filtros, e ignora acento e\n  espaço no nome.\n"
NOV_EN = "- Searching extensions now finds them: search\n  looks across every store and language, even the\n  ones hidden by filters, and ignores accents and\n  spaces in the name.\n"

RAIZ = pathlib.Path.cwd()
GATE = RAIZ / "docs/architecture/INKVERSE-CORRECAO-COMPILACAO-262.md"
if not GATE.exists():
    print("Pacote 262 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


def trocar(caminho, antigo, novo, marca):
    texto = ler(caminho)
    if marca in texto:
        return
    if texto.count(antigo) != 1:
        print("Ancora nao unica ou ausente em " + caminho)
        sys.exit(1)
    gravar(caminho, texto.replace(antigo, novo))


MODELO = "app/src/main/java/eu/kanade/domain/extension/model/Extensions.kt"
INTERACTOR = (
    "app/src/main/java/eu/kanade/domain/extension/interactor/"
    "GetExtensionsByType.kt"
)
VM = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/extension/"
    "ExtensionsViewModel.kt"
)
ANIME_ESTADO = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeBrowseTab.kt"
)
ANIME_EXT = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeExtensoesTab.kt"
)
ANIME_FONTES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
    "AnimeFontesTab.kt"
)

# 1. Manga: escondidas guardadas a parte pra busca.
trocar(
    MODELO,
    """    val hiddenByContentWarning: Int = 0,
)""",
    """    val hiddenByContentWarning: Int = 0,
    // INKVERSE pacote 263: escondidas por idioma ou
    // 18+ guardadas a parte, so pra busca explicita
    // achar. Sem busca, fora da lista como antes.
    val hiddenAvailable: List<Extension.Available> = emptyList(),
)""",
    "hiddenAvailable",
)
trocar(
    INTERACTOR,
    """            Extensions(
                updates = updates,""",
    """            // INKVERSE pacote 263: o que idioma/18+
            // escondem, no mesmo formato da lista, so
            // pra busca explicita atravessar o filtro.
            val hiddenAvailable = notInstalled
                .flatMap { ext ->
                    ext.sources.filter { fonte ->
                        ext.contentWarning !in enabledContentWarnings ||
                            fonte.lang !in enabledLanguages
                    }.map { fonte ->
                        ext.copy(
                            name = fonte.name,
                            lang = fonte.lang,
                            pkgName = "${ext.pkgName}-${fonte.id}",
                            sources = listOf(fonte),
                        )
                    }
                }

            Extensions(
                updates = updates,""",
    "hiddenAvailable",
)
trocar(
    INTERACTOR,
    """                hiddenByContentWarning = hiddenByContentWarning,
            )""",
    """                hiddenByContentWarning = hiddenByContentWarning,
                hiddenAvailable = hiddenAvailable,
            )""",
    "hiddenAvailable = hiddenAvailable",
)

# 2. Manga: busca atravessa o filtro e compara sem
# acento, caixa nem espaco.
trocar(
    VM,
    "import tachiyomi.i18n.MR\n",
    "import tachiyomi.i18n.MR\nimport java.text.Normalizer\n",
    "java.text.Normalizer",
)
trocar(
    VM,
    """            .map { searchQueryPredicate(it ?: "") },""",
    """            .map { (it ?: "") to searchQueryPredicate(it ?: "") },""",
    "to searchQueryPredicate",
)
trocar(
    VM,
    """    ) { predicate, downloads, extensions ->
        val (_updates, _loaded, _available, _notLoaded) = extensions""",
    """    ) { consultaEPredicado, downloads, extensions ->
        val (consulta, predicate) = consultaEPredicado
        // INKVERSE pacote 263: buscando, o catalogo
        // inteiro entra, inclusive o escondido por
        // idioma/18+; sem busca, lista como antes.
        val buscando = consulta.isNotBlank()
        val (_updates, _loaded, _available, _notLoaded) = extensions""",
    "consultaEPredicado",
)
trocar(
    VM,
    """            val languagesWithExtensions = _available
                .filter(predicate)""",
    """            val catalogo = if (buscando) {
                (_available + extensions.hiddenAvailable)
                    .distinctBy { it.store.indexUrl + "|" + it.pkgName }
            } else {
                _available
            }
            val languagesWithExtensions = catalogo
                .filter(predicate)""",
    "extensions.hiddenAvailable",
)
trocar(
    VM,
    """        Triple(
            grupos,
            extensions.hiddenByLanguage to extensions.hiddenLanguages,
            extensions.hiddenByContentWarning,
        )""",
    """        Triple(
            grupos,
            // Buscando, o escondido aparece no resultado;
            // o aviso do pacote 250 so sem busca.
            (if (buscando) 0 else extensions.hiddenByLanguage) to
                extensions.hiddenLanguages,
            if (buscando) 0 else extensions.hiddenByContentWarning,
        )""",
    "if (buscando) 0 else extensions.hiddenByLanguage",
)
trocar(
    VM,
    """    fun searchQueryPredicate(query: String): (Extension) -> Boolean {
        val subqueries = query.split(",")
            .map { it.trim() }
            .filterNot { it.isBlank() }

        if (subqueries.isEmpty()) return { true }

        return { extension ->
            subqueries.any { subquery ->
                if (extension.name.contains(subquery, ignoreCase = true)) return@any true

                when (extension) {
                    is Extension.Loaded -> extension.sources.any { source ->
                        source.name.contains(subquery, ignoreCase = true) ||
                            (source as? HttpSource)?.getHomeUrl()?.contains(subquery, ignoreCase = true) == true ||
                            source.id == subquery.toLongOrNull()
                    }

                    is Extension.Available -> extension.sources.any {
                        it.name.contains(subquery, ignoreCase = true) ||
                            it.baseUrl.contains(subquery, ignoreCase = true) ||
                            it.id == subquery.toLongOrNull()
                    }

                    else -> false
                }
            }
        }
    }""",
    """    // INKVERSE pacote 263: sem acento nem caixa, e
    // espaco nao importa ("manga livre" acha
    // "MangaLivre"). Casa nome, pacote, idioma, loja
    // e fonte, instalada e catalogo.
    private fun normalizarBuscaExtensao(texto: String): String {
        val semAcento = Normalizer.normalize(texto, Normalizer.Form.NFD)
            .replace(Regex("\\\\p{Mn}+"), "")
        return semAcento.lowercase()
    }

    private fun combinaBuscaExtensao(
        campo: String,
        consulta: String,
    ): Boolean {
        val campoNormal = normalizarBuscaExtensao(campo)
        if (campoNormal.contains(consulta)) return true
        val campoJunto = campoNormal.replace(Regex("[^a-z0-9]"), "")
        val consultaJunta = consulta.replace(Regex("[^a-z0-9]"), "")
        return consultaJunta.isNotEmpty() &&
            campoJunto.contains(consultaJunta)
    }

    fun searchQueryPredicate(query: String): (Extension) -> Boolean {
        val subqueries = query.split(",")
            .map { normalizarBuscaExtensao(it.trim()) }
            .filterNot { it.isBlank() }

        if (subqueries.isEmpty()) return { true }

        return { extension ->
            subqueries.any { subquery ->
                if (combinaBuscaExtensao(extension.name, subquery)) {
                    return@any true
                }
                if (combinaBuscaExtensao(extension.pkgName, subquery)) {
                    return@any true
                }
                if (combinaBuscaExtensao(extension.lang.orEmpty(), subquery)) {
                    return@any true
                }
                val loja = when (extension) {
                    is Extension.Available -> extension.store
                    is Extension.Installed -> extension.store
                }
                if (loja != null &&
                    (combinaBuscaExtensao(loja.name, subquery) ||
                        combinaBuscaExtensao(loja.badgeLabel, subquery))
                ) {
                    return@any true
                }

                when (extension) {
                    is Extension.Loaded -> extension.sources.any { source ->
                        combinaBuscaExtensao(source.name, subquery) ||
                            (source as? HttpSource)?.getHomeUrl()?.let {
                                combinaBuscaExtensao(it, subquery)
                            } == true ||
                            source.id == subquery.toLongOrNull()
                    }

                    is Extension.Available -> extension.sources.any {
                        combinaBuscaExtensao(it.name, subquery) ||
                            combinaBuscaExtensao(it.baseUrl, subquery) ||
                            it.id == subquery.toLongOrNull()
                    }

                    else -> false
                }
            }
        }
    }""",
    "normalizarBuscaExtensao",
)

# 3. Anime: catalogo de loja oculta guardado no
# estado, so pra busca achar.
trocar(
    ANIME_ESTADO,
    "    var escondidasLojaOculta by mutableStateOf(0)\n",
    """    var escondidasLojaOculta by mutableStateOf(0)

    // INKVERSE pacote 263: catalogo de loja oculta
    // guardado a parte, so pra busca explicita achar.
    // Sem busca, fora da lista como no pacote 249.
    var extensoesLojaOculta by mutableStateOf<List<ExtensaoAnime>>(
        emptyList(),
    )
""",
    "extensoesLojaOculta",
)
trocar(
    ANIME_ESTADO,
    "            escondidasLojaOculta = listaOcultas\n",
    """            extensoesLojaOculta = listaOcultas
            escondidasLojaOculta = listaOcultas
""",
    "extensoesLojaOculta = listaOcultas",
)

# 4. Anime: busca atravessa idioma, 18+ e loja
# oculta, sem acento, caixa nem espaco.
trocar(
    ANIME_EXT,
    "import tachiyomi.presentation.core.i18n.stringResource\n",
    """import tachiyomi.presentation.core.i18n.stringResource
import java.text.Normalizer
""",
    "java.text.Normalizer",
)
trocar(
    ANIME_EXT,
    """    fun combinaBusca(extensao: ExtensaoAnime): Boolean {
        val consultas = estado.busca.orEmpty()
            .split(",")
            .map { it.trim() }
            .filter { it.isNotBlank() }
        if (consultas.isEmpty()) return true
        val carregadas = estado.fontesCarregadas.filter {
            it.pacote == extensao.pacote
        }
        return consultas.any { consulta ->
            extensao.nome.contains(consulta, ignoreCase = true) ||
                extensao.pacote.contains(consulta, ignoreCase = true) ||
                extensao.repositorio.contains(
                    consulta,
                    ignoreCase = true,
                ) ||
                extensao.seloRepositorio.contains(
                    consulta,
                    ignoreCase = true,
                ) ||
                rotuloIdioma(extensao.idioma).contains(
                    consulta,
                    ignoreCase = true,
                ) ||
                extensao.siteUrl?.contains(
                    consulta,
                    ignoreCase = true,
                ) == true ||
                extensao.fontesDoCatalogo.any { fonte ->
                    fonte.nome.contains(consulta, ignoreCase = true) ||
                        fonte.id == consulta.toLongOrNull()
                } ||
                carregadas.any { fonte ->
                    fonte.nome.contains(consulta, ignoreCase = true) ||
                        fonte.id == consulta.toLongOrNull()
                }
        }
    }""",
    """    // INKVERSE pacote 263: sem acento, caixa nem
    // espaco, igual ao lado manga.
    fun combinaBusca(extensao: ExtensaoAnime): Boolean {
        val consultas = estado.busca.orEmpty()
            .split(",")
            .map { normalizarBuscaAnime(it.trim()) }
            .filter { it.isNotBlank() }
        if (consultas.isEmpty()) return true
        val carregadas = estado.fontesCarregadas.filter {
            it.pacote == extensao.pacote
        }
        return consultas.any { consulta ->
            combinaCampoBuscaAnime(extensao.nome, consulta) ||
                combinaCampoBuscaAnime(extensao.pacote, consulta) ||
                combinaCampoBuscaAnime(extensao.repositorio, consulta) ||
                combinaCampoBuscaAnime(
                    extensao.seloRepositorio,
                    consulta,
                ) ||
                combinaCampoBuscaAnime(
                    rotuloIdioma(extensao.idioma),
                    consulta,
                ) ||
                extensao.siteUrl?.let {
                    combinaCampoBuscaAnime(it, consulta)
                } == true ||
                extensao.fontesDoCatalogo.any { fonte ->
                    combinaCampoBuscaAnime(fonte.nome, consulta) ||
                        fonte.id == consulta.toLongOrNull()
                } ||
                carregadas.any { fonte ->
                    combinaCampoBuscaAnime(fonte.nome, consulta) ||
                        fonte.id == consulta.toLongOrNull()
                }
        }
    }""",
    "combinaCampoBuscaAnime(extensao.nome",
)
trocar(
    ANIME_EXT,
    """    val instaladasVisiveis = (""",
    """    // INKVERSE pacote 263: buscando, idioma, 18+ e
    // loja oculta nao escondem o resultado.
    val buscando = !estado.busca.isNullOrBlank()
    val instaladasVisiveis = (""",
    "val buscando = !estado.busca.isNullOrBlank()",
)
trocar(
    ANIME_EXT,
    """        ).filter { extensao ->
        (estado.mostrarAdultas || !extensao.adulta) &&
            combinaBusca(extensao)
    }.sortedBy { it.nome.lowercase() }""",
    """        ).filter { extensao ->
        (buscando || estado.mostrarAdultas || !extensao.adulta) &&
            combinaBusca(extensao)
    }.sortedBy { it.nome.lowercase() }""",
    "buscando || estado.mostrarAdultas",
)
trocar(
    ANIME_EXT,
    """    val demais = estado.extensoes.filter { extensao ->
        extensao.pacote !in estado.instaladas &&
            (estado.mostrarAdultas || !extensao.adulta) &&
            extensao.idioma in estado.idiomasAtivos &&
            combinaBusca(extensao)
    }""",
    """    val demais = (if (buscando) {
        (estado.extensoes + estado.extensoesLojaOculta)
            .distinctBy { it.repositorio + "|" + it.pacote }
    } else {
        estado.extensoes
    }).filter { extensao ->
        extensao.pacote !in estado.instaladas &&
            (buscando || estado.mostrarAdultas || !extensao.adulta) &&
            (buscando || extensao.idioma in estado.idiomasAtivos) &&
            combinaBusca(extensao)
    }""",
    "estado.extensoesLojaOculta",
)
trocar(
    ANIME_EXT,
    "    val escondidasIdioma = estado.extensoes.count { extensao ->\n",
    "    val escondidasIdioma = if (buscando) {\n        0\n    } else {\n        estado.extensoes.count { extensao ->\n",
    "val escondidasIdioma = if (buscando)",
)
# Fecha o else do escondidasIdioma: o bloco termina
# no fechamento da contagem, antes do escondidas18.
trocar(
    ANIME_EXT,
    """            combinaBusca(extensao)
    }
    val escondidas18 = if (estado.mostrarAdultas) {""",
    """                combinaBusca(extensao)
            }
    }
    val escondidas18 = if (buscando || estado.mostrarAdultas) {""",
    "val escondidas18 = if (buscando",
)
trocar(
    ANIME_EXT,
    """                        if (estado.escondidasLojaOculta > 0 ||
                            escondidasIdioma > 0 ||
                            escondidas18 > 0
                        ) {""",
    """                        if ((!buscando &&
                                estado.escondidasLojaOculta > 0) ||
                            escondidasIdioma > 0 ||
                            escondidas18 > 0
                        ) {""",
    "!buscando &&",
)
trocar(
    ANIME_EXT,
    """                                    if (estado.escondidasLojaOculta > 0) {""",
    """                                    if (!buscando &&
                                        estado.escondidasLojaOculta > 0
                                    ) {""",
    "estado.escondidasLojaOculta > 0\n                                    ) {",
)
# Ajudantes de comparacao, no mesmo pacote das telas
# de anime pra aba Fontes reusar.
trocar(
    ANIME_EXT,
    """@Composable
internal fun ItemExtensaoAnime(""",
    """// INKVERSE pacote 263: comparacao de busca sem
// acento, caixa nem espaco, reusada nas telas de
// extensoes e fontes de anime.
internal fun normalizarBuscaAnime(texto: String): String {
    val semAcento = Normalizer.normalize(texto, Normalizer.Form.NFD)
        .replace(Regex("\\\\p{Mn}+"), "")
    return semAcento.lowercase()
}

internal fun combinaCampoBuscaAnime(
    campo: String,
    consultaNormalizada: String,
): Boolean {
    val campoNormal = normalizarBuscaAnime(campo)
    if (campoNormal.contains(consultaNormalizada)) return true
    val campoJunto = campoNormal.replace(Regex("[^a-z0-9]"), "")
    val consultaJunta =
        consultaNormalizada.replace(Regex("[^a-z0-9]"), "")
    return consultaJunta.isNotEmpty() &&
        campoJunto.contains(consultaJunta)
}

@Composable
internal fun ItemExtensaoAnime(""",
    "fun normalizarBuscaAnime",
)

# 5. Anime Fontes: buscando, fonte desativada e
# so-18+ nao escondem; comparacao sem acento.
trocar(
    ANIME_FONTES,
    """    val visiveis = fontes.filter { fonte ->
        fonte.chaveFixada !in estado.fontesDesativadas &&
            (!estado.soAdultasFontes || fonte.adulta) &&
            (
                estado.buscaFontes.isNullOrBlank() ||
                    fonte.nome.contains(estado.buscaFontes.orEmpty(), ignoreCase = true)
                )
    }""",
    """    // INKVERSE pacote 263: buscando pelo nome, fonte
    // desativada e so-18+ nao escondem o resultado;
    // comparacao sem acento, caixa nem espaco.
    val consultaFontes =
        normalizarBuscaAnime(estado.buscaFontes.orEmpty().trim())
    val visiveis = fontes.filter { fonte ->
        (
            consultaFontes.isNotEmpty() ||
                fonte.chaveFixada !in estado.fontesDesativadas
            ) &&
            (
                consultaFontes.isNotEmpty() ||
                    !estado.soAdultasFontes || fonte.adulta
                ) &&
            (
                consultaFontes.isEmpty() ||
                    combinaCampoBuscaAnime(fonte.nome, consultaFontes) ||
                    combinaCampoBuscaAnime(fonte.pacote, consultaFontes)
                )
    }""",
    "consultaFontes",
)

# 6. Doc, CHANGELOG e NOVIDADES com guarda, sem
# ancorar no topo mutavel (licao da correcao 253).
gravar("docs/architecture/INKVERSE-PESQUISA-EXTENSOES-263.md", DOC)
if "## INKVERSE pacote 263" not in ler("CHANGELOG.md"):
    gravar("CHANGELOG.md", ler("CHANGELOG.md").rstrip() + "\n" + CHANGELOG)
novidades = ler("NOVIDADES.md")
if "Pesquisar extensões agora acha" not in novidades:
    novidades = novidades.replace(
        "## Português\n", "## Português\n\n" + NOV_PT, 1,
    )
if "Searching extensions now finds them" not in novidades:
    novidades = novidades.replace(
        "## English\n", "## English\n\n" + NOV_EN, 1,
    )
gravar("NOVIDADES.md", novidades)

print("Pacote 263 aplicado.")
