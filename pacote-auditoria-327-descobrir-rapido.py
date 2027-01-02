# Pacote 327 - Descobrir conteudo mostrando
# resultado conforme cada fonte responde.
# Ele mandou print do Inicio em 2027-01-01
# 21:54, secao Descobrir conteudo com
# "Mushuko" digitado, botao Buscar cinza e
# tres cartoes de espera: "Ta demorando pra
# achar".
#
# Causa: a busca consultava todas as fontes
# instaladas dos dois lados e so mostrava
# qualquer resultado depois que TODAS
# respondiam. Manga disparava todas ao mesmo
# tempo sem limite, com prazo de 60s por
# fonte; anime ia 4 por vez com prazo de
# 90s. Uma fonte lenta segurava as rapidas
# e a tela ficava so nos cartoes de espera,
# sem dizer quantas fontes ja responderam.
# O botao cinza era a busca rodando.
#
# Correcao: resultado parcial aparece assim
# que cada fonte responde, com texto e barra
# dizendo quantas de quantas responderam;
# no maximo 8 fontes ao mesmo tempo no
# total, manga e anime intercalados pra os
# dois lados aparecerem cedo; prazo de 20s
# por fonte nesta busca rapida do Inicio
# (a busca global continua achando a fonte
# lenta); teto de 30 resultados por fonte
# de manga, igual ao anime. Limite honesto:
# fonte lenta continua lenta e a rodada
# inteira pode demorar com muitas fontes;
# o que muda e nao esperar todas pra ver
# os primeiros resultados.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 326" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 326 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, ancora, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(ancora) != 1:
        print(f"Ancora nao unica em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, novo), encoding="utf-8")


HOME = "feature/home/src/main/kotlin/app/inkverse/feature/home/discovery/HomeDiscovery.kt"
VM = "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/DiscoveryViewModel.kt"
SECAO = "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/SecaoDescoberta.kt"
MANGA = "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/InstalledSourceHomeSearchProvider.kt"
ANIME = "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/InstalledAnimeSourceHomeSearchProvider.kt"

# 1) Coordenador: resultado progressivo e
#    teto de fontes ao mesmo tempo.
editar(
    HOME,
    "import kotlinx.coroutines.async\n"
    "import kotlinx.coroutines.supervisorScope\n",
    "import kotlinx.coroutines.async\n"
    "import kotlinx.coroutines.supervisorScope\n"
    "import kotlinx.coroutines.sync.Mutex\n"
    "import kotlinx.coroutines.sync.Semaphore\n"
    "import kotlinx.coroutines.sync.withLock\n"
    "import kotlinx.coroutines.sync.withPermit\n",
)

editar(
    HOME,
    '''public class HomeCatalogSearchCoordinator {
    public suspend fun search(
        query: String,
        providers: List<HomeCatalogSearchProvider>,
    ): HomeCatalogSearchResult = supervisorScope {
        val normalizedQuery = query.trim().take(HomeDiscoveryPolicy.MAX_QUERY_LENGTH)
        val requests = providers.map { provider ->
            async {
                try {
                    val items = HomeCatalogAdapter.adapt(provider.search(normalizedQuery))
                    HomeCatalogProviderResult(provider.sourceKey, items)
                } catch (exception: CancellationException) {
                    throw exception
                } catch (exception: Exception) {
                    HomeCatalogProviderResult(
                        sourceKey = provider.sourceKey,
                        items = emptyList(),
                        errorMessage = exception.message?.takeIf(String::isNotBlank) ?: "Falha ao consultar a fonte",
                    )
                }
            }
        }
        val providerResults = requests.map { it.await() }
        HomeCatalogSearchResult(
            items = HomeCatalogAdapter.merge(*providerResults.map(HomeCatalogProviderResult::items).toTypedArray()),
            providerResults = providerResults,
        )
    }
}
''',
    '''public class HomeCatalogSearchCoordinator {
    // INKVERSE pacote 327: onProgress recebe o
    // resultado parcial a cada fonte que responde,
    // pra tela mostrar sem esperar todas; no
    // maximo 8 fontes ao mesmo tempo no total,
    // em vez de disparar todas de uma vez.
    public suspend fun search(
        query: String,
        providers: List<HomeCatalogSearchProvider>,
        onProgress: (HomeCatalogSearchResult, Int) -> Unit = { _, _ -> },
    ): HomeCatalogSearchResult = supervisorScope {
        val normalizedQuery = query.trim().take(HomeDiscoveryPolicy.MAX_QUERY_LENGTH)
        val permissoes = Semaphore(MAX_FONTES_AO_MESMO_TEMPO)
        val concluidos = mutableListOf<HomeCatalogProviderResult>()
        val trava = Mutex()
        val requests = providers.map { provider ->
            async {
                val resultado = permissoes.withPermit {
                    try {
                        val items = HomeCatalogAdapter.adapt(provider.search(normalizedQuery))
                        HomeCatalogProviderResult(provider.sourceKey, items)
                    } catch (exception: CancellationException) {
                        throw exception
                    } catch (exception: Exception) {
                        HomeCatalogProviderResult(
                            sourceKey = provider.sourceKey,
                            items = emptyList(),
                            errorMessage = exception.message?.takeIf(String::isNotBlank)
                                ?: "Falha ao consultar a fonte",
                        )
                    }
                }
                trava.withLock {
                    concluidos += resultado
                    onProgress(
                        HomeCatalogSearchResult(
                            items = HomeCatalogAdapter.merge(
                                *concluidos.map(HomeCatalogProviderResult::items).toTypedArray(),
                            ),
                            providerResults = concluidos.toList(),
                        ),
                        providers.size,
                    )
                }
                resultado
            }
        }
        val providerResults = requests.map { it.await() }
        HomeCatalogSearchResult(
            items = HomeCatalogAdapter.merge(*providerResults.map(HomeCatalogProviderResult::items).toTypedArray()),
            providerResults = providerResults,
        )
    }

    private companion object {
        const val MAX_FONTES_AO_MESMO_TEMPO = 8
    }
}
''',
)

# 2) Manga: prazo de 20s nesta busca e teto
#    de 30 resultados por fonte, igual anime.
editar(
    MANGA,
    "        // INKVERSE pacote 269: prazo na fonte da\n"
    "        // descoberta; estourou, a secao segue sem\n"
    "        // esta fonte em vez de ficar carregando.\n"
    "        val pagina = withTimeoutOrNull(60_000) {\n",
    "        // INKVERSE pacote 269: prazo na fonte da\n"
    "        // descoberta; estourou, a secao segue sem\n"
    "        // esta fonte em vez de ficar carregando.\n"
    "        // Pacote 327: 20s nesta busca rapida do\n"
    "        // Inicio; a busca global segue achando a\n"
    "        // fonte lenta com o prazo maior dela.\n"
    "        val pagina = withTimeoutOrNull(20_000) {\n",
)
editar(
    MANGA,
    "        pagina.mangas.mapNotNull { manga ->\n",
    "        pagina.mangas.take(30).mapNotNull { manga ->\n",
)

# 3) Anime: prazo de 20s dentro da vaga da
#    fonte, sem contar a espera na fila.
editar(
    ANIME,
    "import kotlinx.coroutines.withContext\n",
    "import kotlinx.coroutines.withContext\n"
    "import kotlinx.coroutines.withTimeoutOrNull\n",
)
editar(
    ANIME,
    "        val pagina = chamarFonte {\n"
    "            withContext(Dispatchers.IO) {\n",
    "        // INKVERSE pacote 327: prazo de 20s nesta\n"
    "        // fonte; estourou, a descoberta segue sem\n"
    "        // ela em vez de esperar os 90s do\n"
    "        // chamarFonte. A espera na fila das 4\n"
    "        // vagas nao conta no prazo.\n"
    "        val pagina = withTimeoutOrNull(20_000) {\n"
    "            chamarFonte {\n"
    "            withContext(Dispatchers.IO) {\n",
)
editar(
    ANIME,
    "                fonte.getSearchAnime(1, query, uteis)\n"
    "            }\n"
    "        }\n"
    "        var animes",
    "                fonte.getSearchAnime(1, query, uteis)\n"
    "            }\n"
    "            }\n"
    "        } ?: return@withPermit emptyList()\n"
    "        var animes",
)

# 4) ViewModel: contagem de fontes que ja
#    responderam, manga e anime intercalados
#    e resultado parcial na tela.
editar(
    VM,
    "    val selectedGenreIds: Set<String> = emptySet(),\n"
    "    val visibleItemCount: Int = 12,\n"
    ") {\n",
    "    val selectedGenreIds: Set<String> = emptySet(),\n"
    "    val visibleItemCount: Int = 12,\n"
    "    // INKVERSE pacote 327: progresso da busca\n"
    "    // do Descobrir, fontes que ja responderam\n"
    "    // de quantas foram consultadas.\n"
    "    val fontesRespondidas: Int = 0,\n"
    "    val totalFontes: Int = 0,\n"
    ") {\n",
)
editar(
    VM,
    '''            _state.update {
                it.copy(
                    isSearching = true,
                    errorMessage = null,
                    selectedFormat = HomeCatalogFormat.ALL,
                    selectedGenreIds = emptySet(),
                    visibleItemCount = 12,
                )
            }
''',
    '''            _state.update {
                it.copy(
                    isSearching = true,
                    result = null,
                    errorMessage = null,
                    selectedFormat = HomeCatalogFormat.ALL,
                    selectedGenreIds = emptySet(),
                    visibleItemCount = 12,
                    fontesRespondidas = 0,
                    totalFontes = 0,
                )
            }
''',
)
editar(
    VM,
    '''                val providers: List<HomeCatalogSearchProvider> =
                    InstalledSourceHomeSearchProviderFactory(sourceManager).create() +
                        InstalledAnimeSourceHomeSearchProviderFactory(context).create()
                val result = coordinator.search(query, providers)
                _state.update { it.copy(isSearching = false, result = result) }
''',
    '''                val mangas = InstalledSourceHomeSearchProviderFactory(sourceManager).create()
                val animes = InstalledAnimeSourceHomeSearchProviderFactory(context).create()
                // INKVERSE pacote 327: manga e anime
                // intercalados, pros dois lados
                // aparecerem cedo; resultado parcial
                // entra na tela a cada fonte que
                // responde, sem esperar todas.
                val providers = buildList<HomeCatalogSearchProvider> {
                    val maior = maxOf(mangas.size, animes.size)
                    for (indice in 0 until maior) {
                        mangas.getOrNull(indice)?.let(::add)
                        animes.getOrNull(indice)?.let(::add)
                    }
                }
                val result = coordinator.search(query, providers) { parcial, total ->
                    _state.update {
                        it.copy(
                            result = parcial,
                            fontesRespondidas = parcial.providerResults.size,
                            totalFontes = total,
                        )
                    }
                }
                _state.update {
                    it.copy(
                        isSearching = false,
                        result = result,
                        fontesRespondidas = providers.size,
                        totalFontes = providers.size,
                    )
                }
''',
)

# 5) Tela: progresso com texto e barra,
#    cartoes de espera so ate o primeiro
#    resultado, botao dizendo Buscando.
editar(
    SECAO,
    "import androidx.compose.material3.Icon\n",
    "import androidx.compose.material3.Icon\n"
    "import androidx.compose.material3.LinearProgressIndicator\n",
)
editar(
    SECAO,
    "import tachiyomi.presentation.core.util.collectAsState\n",
    "import tachiyomi.i18n.MR\n"
    "import tachiyomi.presentation.core.i18n.stringResource\n"
    "import tachiyomi.presentation.core.util.collectAsState\n",
)
editar(
    SECAO,
    '                    ) { Text("Buscar") }\n',
    '''                    ) {
                        Text(
                            if (state.isSearching) {
                                stringResource(MR.strings.ink_descoberta_buscando)
                            } else {
                                stringResource(MR.strings.ink_buscar)
                            },
                        )
                    }
''',
)
editar(
    SECAO,
    '''        if (mostrarBusca && state.isSearching) {
            // INKVERSE pacote 217 (Etapa 1): cartoes de
            // espera no lugar da rodinha solta; com
            // "Reduzir animacoes" ligado, ficam parados.
            EsperaDescoberta()
        }
''',
    '''        if (mostrarBusca && state.isSearching) {
            // INKVERSE pacote 327: resultado aparece
            // conforme cada fonte responde; a tela diz
            // quantas ja responderam, com barra, em
            // vez de so mostrar cartoes de espera.
            Text(
                stringResource(
                    MR.strings.ink_descoberta_buscando_fontes,
                    state.fontesRespondidas,
                    state.totalFontes,
                ),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            LinearProgressIndicator(
                progress = {
                    if (state.totalFontes > 0) {
                        state.fontesRespondidas.toFloat() /
                            state.totalFontes.toFloat()
                    } else {
                        0f
                    }
                },
                modifier = Modifier.fillMaxWidth(),
            )
            if (state.result == null) {
                // INKVERSE pacote 217 (Etapa 1): cartoes
                // de espera ate o primeiro resultado;
                // com "Reduzir animacoes" ligado, ficam
                // parados.
                EsperaDescoberta()
            }
        }
''',
)
editar(
    SECAO,
    "                if (state.filteredItems.isEmpty() && result.failedSourceCount == 0) {\n",
    "                if (\n"
    "                    state.filteredItems.isEmpty() &&\n"
    "                    result.failedSourceCount == 0 &&\n"
    "                    !state.isSearching\n"
    "                ) {\n",
)

# 6) Textos novos nos tres idiomas.
for caminho, buscando, fontes in [
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        "Searching…",
        "Searching sources… %1$d of %2$d answered",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        "Buscando…",
        "Buscando nas fontes… %1$d de %2$d responderam",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        "A pesquisar…",
        "A procurar nas fontes… %1$d de %2$d responderam",
    ),
]:
    p = raiz / caminho
    linhas = p.read_text(encoding="utf-8").splitlines(keepends=True)
    ancora = next(
        (linha for linha in linhas if 'name="ink_home_secao_descoberta"' in linha),
        None,
    )
    if ancora is None:
        print(f"Ancora de texto nao achada em {caminho}")
        sys.exit(1)
    editar(
        caminho,
        ancora,
        ancora
        + '    <string name="ink_descoberta_buscando">'
        + buscando
        + "</string>\n"
        + '    <string name="ink_descoberta_buscando_fontes">'
        + fontes
        + "</string>\n",
    )

# 7) Doc do pacote.
doc = raiz / "docs/architecture/INKVERSE-DESCOBRIR-RAPIDO-327.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Descobrir conteudo rapido (327)\n"
        "\n"
        "Print dele no Inicio, Descobrir conteudo\n"
        "com Mushuko digitado, botao Buscar cinza\n"
        "e tres cartoes de espera: ta demorando\n"
        "pra achar.\n"
        "\n"
        "Causa: a busca consultava todas as fontes\n"
        "instaladas dos dois lados e so mostrava\n"
        "resultado depois que todas respondiam.\n"
        "Manga disparava todas ao mesmo tempo sem\n"
        "limite, prazo de 60s por fonte; anime ia\n"
        "4 por vez com prazo de 90s. Fonte lenta\n"
        "segurava as rapidas e a tela nao dizia\n"
        "quantas ja tinham respondido.\n"
        "\n"
        "Correcao: resultado parcial a cada fonte\n"
        "que responde, texto e barra com quantas\n"
        "de quantas responderam, no maximo 8\n"
        "fontes ao mesmo tempo no total, manga e\n"
        "anime intercalados, prazo de 20s por\n"
        "fonte nesta busca do Inicio e teto de\n"
        "30 resultados por fonte de manga, igual\n"
        "ao anime. Cartoes de espera so ate o\n"
        "primeiro resultado e botao dizendo\n"
        "Buscando enquanto roda.\n"
        "\n"
        "Limite honesto: fonte lenta continua\n"
        "lenta e, com muitas fontes, a rodada\n"
        "inteira pode demorar; fonte que passa\n"
        "de 20s fica fora desta busca e continua\n"
        "na busca global. O que muda e ver os\n"
        "primeiros resultados sem esperar todas.\n",
        encoding="utf-8",
    )

# 8) Novidades pt+en, guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "O Descobrir conteúdo do Início agora mostra os resultados conforme cada fonte responde"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ", com barra dizendo quantas fontes já responderam, sem esperar a fonte mais lenta pra ver os primeiros resultados.\n",
        1,
    )
if "Discover content on Home now shows results as each source answers" not in texto:
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Discover content on Home now shows results as each source answers, with a bar saying how many sources have answered, without waiting for the slowest source to see the first results.\n",
        1,
    )
texto = texto.replace("resultados.\n\n\n", "resultados.\n\n")
texto = texto.replace("first results.\n\n\n", "first results.\n\n")
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 327" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 327\n"
        "- Descobrir conteudo rapido: print dele\n"
        "  no Inicio com Mushuko digitado, botao\n"
        "  Buscar cinza e cartoes de espera. A\n"
        "  busca consultava todas as fontes dos\n"
        "  dois lados e so mostrava resultado\n"
        "  depois que todas respondiam; manga sem\n"
        "  limite de simultaneas com prazo de\n"
        "  60s, anime 4 por vez com 90s. Agora o\n"
        "  resultado parcial aparece a cada fonte\n"
        "  que responde, com texto e barra de\n"
        "  quantas responderam, no maximo 8 ao\n"
        "  mesmo tempo, manga e anime\n"
        "  intercalados, prazo de 20s por fonte\n"
        "  nesta busca e teto de 30 por fonte de\n"
        "  manga igual ao anime. Fonte lenta\n"
        "  continua lenta e fica na busca global;\n"
        "  os primeiros resultados nao esperam\n"
        "  mais todas as fontes.\n",
        encoding="utf-8",
    )

print("Pacote 327 aplicado.")
