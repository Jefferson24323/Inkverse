#!/usr/bin/env python3
# INKVERSE pacote 265: pagina toda oculta carrega a
# proxima sozinha. Print dele de 2027-01-01 na MissAV
# (Popular): "Todos os titulos daqui ja estao na sua
# biblioteca e estao ocultos pela sua configuracao."
# com Mostrar/Carregar mais, e ele: "Era pra mostra
# as que nao coloquei na biblioteca".
# Causa: com "Ocultar titulos que ja estao na
# biblioteca" ligado, a tela da fonte de anime parava
# no aviso quando a pagina inteira estava salva, em
# vez de buscar as proximas paginas ate achar titulo
# fora da biblioteca. O mesmo beco existia na busca
# global, no Feed e na busca unica de anime (uma
# pagina por fonte, fileira vazia) e na fonte de
# manga (filtro depois da pagina do Paging, tela
# vazia). Correcao: pagina toda oculta carrega a
# proxima automaticamente, com teto de 10 paginas
# seguidas e respeitando o fim da lista da fonte; o
# aviso com Mostrar/Carregar mais so aparece se
# mesmo assim nao achar nada ou bater no teto. A
# opcao dele nao e desligada nem o padrao muda.
# Sobre o 264, sem desfazer pacote anterior.
# Idempotente e convergente de parcial.
import pathlib
import sys

DOC = """# INKVERSE — pagina oculta carrega a proxima (pacote 265)

Pedido do Jefferson em 2027-01-01, com print da
fonte MissAV aberta no Popular mostrando "Todos os
titulos daqui ja estao na sua biblioteca e estao
ocultos pela sua configuracao." com os botoes
Mostrar e Carregar mais: "Era pra mostra as que
nao coloquei na biblioteca".

## Causa

- Com "Ocultar titulos que ja estao na biblioteca"
  ligado (pacote 192), a tela da fonte de anime
  filtrava a pagina carregada e, se ela inteira
  estava salva, parava no aviso do pacote 258
  esperando toque em Carregar mais, em vez de
  buscar as paginas seguintes ate achar titulo
  fora da biblioteca.
- O mesmo beco existia onde a busca pega uma
  pagina por fonte: busca global, Feed e busca
  unica de anime mostravam a fileira vazia com o
  aviso, e a busca unica de manga idem.
- Na fonte de manga, o filtro rodava depois da
  pagina do Paging: pagina inteira favorita virava
  tela vazia de "nenhum resultado".

## Correcao

- Fonte de anime (Popular, Recentes e busca):
  pagina toda oculta carrega a proxima sozinha,
  mostrando "Procurando titulos fora da sua
  biblioteca...", com teto de 10 paginas seguidas
  por listagem e respeitando o fim da lista e erro
  de paginacao. O aviso com Mostrar/Carregar mais
  so aparece se nao achar nada ou bater no teto;
  Carregar mais na mao zera o teto e procura outro
  tanto. Mostrar continua valendo so na listagem.
- Busca global, Feed e busca unica de anime:
  ajudante unico `buscarAnimesAteVisivel` busca
  paginas seguintes enquanto tudo estiver salvo,
  mesmo teto de 10, e a fileira mostra primeiro
  os que nao estao na biblioteca. Com a opcao
  desligada, e uma pagina so, igual a antes.
- Busca unica de manga: mesmo laco, pelo
  favorito ja calculado de cada obra.
- Fonte de manga: o ocultar entrou no
  `BaseSourcePagingSource`, que busca paginas
  seguintes dentro do mesmo carregamento enquanto
  a pagina inteira for favorita, teto de 10
  paginas por carregamento; o filtro ao vivo da
  tela continua. Pagina vazia com a proxima ainda
  carregando mostra a tela de espera, nao a vazia.
- A opcao dele nao e desligada, o padrao nao muda
  e nenhuma protecao e afrouxada. Sem migracao,
  nada apagado. Texto novo nos tres idiomas.
"""

CHANGELOG = """
## INKVERSE pacote 265

Pagina toda oculta carrega a proxima sozinha,
pedido dele de 2027-01-01 com print da MissAV
("Era pra mostra as que nao coloquei na
biblioteca"). Fonte de anime (Popular, Recentes e
busca) busca paginas seguintes enquanto tudo
estiver salvo, teto de 10 paginas seguidas, aviso
com Mostrar/Carregar mais so se nao achar nada ou
bater no teto. Busca global, Feed e busca unica
de anime pelo ajudante buscarAnimesAteVisivel,
mesmo teto; busca unica de manga com o mesmo
laco. Fonte de manga: ocultar dentro do
BaseSourcePagingSource buscando paginas seguintes
no mesmo carregamento, teto de 10, e espera em
vez de tela vazia enquanto a proxima carrega.
Opcao e padrao intactos. Doc novo
INKVERSE-OCULTOS-CARREGA-PROXIMA-265.md,
NOVIDADES anotado pt+en, texto novo nos tres
idiomas. Sem migracao.
"""

NOV_PT = "- Com \"Ocultar títulos que já estão na\n  biblioteca\" ligado, a fonte não para mais no\n  aviso quando a página inteira já está salva:\n  ela carrega as próximas páginas sozinha até\n  mostrar os títulos que você ainda não colocou\n  na biblioteca.\n"
NOV_EN = "- With \"Hide titles already in your library\"\n  on, a source no longer stops at the notice\n  when the whole page is already saved: it loads\n  the next pages by itself until it shows the\n  titles you have not added to your library yet.\n"

RAIZ = pathlib.Path.cwd()
GATE = RAIZ / "docs/architecture/INKVERSE-MIGRAR-TELA-CHEIA-264.md"
if not GATE.exists():
    print("Pacote 264 ainda nao aplicado; abortando sem escrever.")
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


ANIME = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"
SELO = ANIME + "AnimeSeloBiblioteca.kt"
FONTE_ANIME = ANIME + "AnimeSourceScreen.kt"
GLOBAL_ANIME = ANIME + "AnimeBuscaGlobal.kt"
FEED_ANIME = ANIME + "AnimeFeed.kt"
UNIFICADA = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/BuscaUnificada.kt"

# 1. Ajudante unico: busca paginas seguintes enquanto
# tudo estiver na biblioteca, com teto.
trocar(
    SELO,
    "import androidx.compose.foundation.layout.padding\n",
    "import android.content.Context\n"
    "import androidx.compose.foundation.layout.padding\n",
    "import android.content.Context\n",
)
trocar(
    SELO,
    "import eu.kanade.tachiyomi.animesource.model.SAnime\n",
    "import eu.kanade.tachiyomi.animesource.model.AnimesPage\n"
    "import eu.kanade.tachiyomi.animesource.model.SAnime\n",
    "import eu.kanade.tachiyomi.animesource.model.AnimesPage\n",
)
trocar(
    SELO,
    """    val ocultar by preferencia.changes()
        .collectAsState(initial = preferencia.get())
    return ocultar
}
""",
    """    val ocultar by preferencia.changes()
        .collectAsState(initial = preferencia.get())
    return ocultar
}

// INKVERSE pacote 265: teto de paginas seguidas que
// o app busca sozinho atras de titulo fora da
// biblioteca, pra nao girar pra sempre numa fonte
// que so tem titulo ja salvo.
const val MAX_PAGINAS_OCULTAS_AUTOMATICAS = 10

// Leitura fora de composable, pra quem busca pagina
// decidir se continua procurando.
fun ocultarNaBibliotecaAnimeAgora(context: Context): Boolean {
    return context.applicationContext.appGraph
        .sourcePreferences.hideInLibraryItems.get()
}

// INKVERSE pacote 265: com ocultar ligado, pagina
// toda ja salva nao para a busca: carrega as
// proximas paginas ate achar titulo fora da
// biblioteca, bater no teto ou a fonte acabar.
// Devolve os de fora primeiro, pra fileira mostrar
// o que ele ainda nao colocou na biblioteca. Com
// ocultar desligado, e a primeira pagina so.
suspend fun buscarAnimesAteVisivel(
    context: Context,
    fonteId: Long,
    limite: Int,
    buscarPagina: suspend (Int) -> AnimesPage,
): List<SAnime> {
    val ocultar = ocultarNaBibliotecaAnimeAgora(context)
    val acumulados = mutableListOf<SAnime>()
    var pagina = 1
    while (true) {
        val resultado = buscarPagina(pagina)
        acumulados += sanitizarAnimes(resultado.animes)
        val unicos = acumulados.distinctBy { it.url }
        if (!ocultar) return unicos.take(limite)
        val naBiblioteca = try {
            AnimeBanco.urlsNaBiblioteca(
                context,
                fonteId,
                unicos.map { it.url },
            )
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            emptySet()
        }
        val visiveis = unicos.filter { it.url !in naBiblioteca }
        if (visiveis.isNotEmpty() || !resultado.hasNextPage ||
            pagina >= MAX_PAGINAS_OCULTAS_AUTOMATICAS
        ) {
            val ocultos = unicos.filter { it.url in naBiblioteca }
            return (visiveis + ocultos).take(limite)
        }
        pagina++
    }
}
""",
    "buscarAnimesAteVisivel",
)

# 2. Fonte de anime: pagina toda oculta carrega a
# proxima sozinha, com teto por listagem.
trocar(
    FONTE_ANIME,
    """    var mostrarOcultosBiblioteca by remember {
        mutableStateOf(false)
    }
""",
    """    var mostrarOcultosBiblioteca by remember {
        mutableStateOf(false)
    }
    // INKVERSE pacote 265: paginas seguidas que a
    // tela ja buscou sozinha atras de titulo fora
    // da biblioteca nesta listagem; zera em
    // listagem nova e no Carregar mais na mao.
    var paginasAutomaticasOcultas by remember {
        mutableStateOf(0)
    }
""",
    "paginasAutomaticasOcultas by remember",
)
trocar(
    FONTE_ANIME,
    "            mostrarOcultosBiblioteca = false\n",
    "            mostrarOcultosBiblioteca = false\n"
    "            paginasAutomaticasOcultas = 0\n",
    "paginasAutomaticasOcultas = 0\n",
)
trocar(
    FONTE_ANIME,
    "    // Paginação ao chegar perto do fim da grade.\n",
    """    // INKVERSE pacote 265: pagina inteira ja na
    // biblioteca nao para no aviso; carrega a
    // proxima sozinho ate achar titulo de fora,
    // bater no teto, a fonte acabar ou dar erro de
    // paginacao. O aviso com Mostrar/Carregar mais
    // so aparece depois disso.
    LaunchedEffect(
        animesVisiveis.isEmpty(),
        animes.isEmpty(),
        temProxima,
        carregando,
        carregandoMais,
        pagina,
        erroPaginacao,
        ocultarNaBiblioteca,
        mostrarOcultosBiblioteca,
        paginasAutomaticasOcultas,
    ) {
        if (ocultarNaBiblioteca && !mostrarOcultosBiblioteca &&
            animes.isNotEmpty() && animesVisiveis.isEmpty() &&
            temProxima && !carregando && !carregandoMais &&
            erroPaginacao == null &&
            paginasAutomaticasOcultas <
            MAX_PAGINAS_OCULTAS_AUTOMATICAS
        ) {
            paginasAutomaticasOcultas++
            carregarPagina(proxima = true)
        }
    }

    // Paginação ao chegar perto do fim da grade.
""",
    "INKVERSE pacote 265: pagina inteira ja na",
)
trocar(
    FONTE_ANIME,
    """                    Text(
                        text = stringResource(
                            MR.strings.ink_todos_ocultos_na_biblioteca,
                        ),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Spacer(Modifier.height(16.dp))
""",
    """                    if (carregandoMais) {
                        CircularProgressIndicator()
                        Spacer(Modifier.height(16.dp))
                    }
                    Text(
                        text = stringResource(
                            if (carregandoMais) {
                                MR.strings
                                    .ink_procurando_fora_biblioteca
                            } else {
                                MR.strings
                                    .ink_todos_ocultos_na_biblioteca
                            },
                        ),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Spacer(Modifier.height(16.dp))
""",
    "ink_procurando_fora_biblioteca",
)
trocar(
    FONTE_ANIME,
    """                        Button(
                            onClick = { carregarPagina(proxima = true) },
                            enabled = !carregandoMais,
                        ) {
                            Text(stringResource(MR.strings.ink_carregar_mais))
                        }
""",
    """                        Button(
                            onClick = {
                                // Na mao procura outro
                                // tanto: zera o teto das
                                // paginas automaticas.
                                paginasAutomaticasOcultas = 0
                                carregarPagina(proxima = true)
                            },
                            enabled = !carregandoMais,
                        ) {
                            Text(stringResource(MR.strings.ink_carregar_mais))
                        }
""",
    "Na mao procura outro",
)

# 3. Busca global de anime: fileira nao para vazia.
trocar(
    GLOBAL_ANIME,
    """                                    val pagina = chamarFonte {
                                        withContext(Dispatchers.IO) {
                                            val fonte = carregada.fonte
                                            val filtros = try {
                                                fonte.getFilterList()
                                            } catch (e: Throwable) {
                                                AnimeFilterList()
                                            }
                                            // Com texto, filtro so de
                                            // cabecalho/separador sai,
                                            // igual a tela da fonte.
                                            val uteis = AnimeFilterList(
                                                filtros.filter {
                                                    it !is AnimeFilter.Header &&
                                                        it !is AnimeFilter.Separator
                                                },
                                            )
                                            fonte.getSearchAnime(
                                                1,
                                                texto,
                                                uteis,
                                            )
                                        }
                                    }
                                    ResultadoBuscaGlobal(
                                        fonte = carregada,
                                        animes = sanitizarAnimes(
                                            pagina.animes,
                                        ).take(RESULTADOS_POR_FONTE),
                                        carregando = false,
                                    )
""",
    """                                    val filtros = try {
                                        chamarFonte {
                                            withContext(Dispatchers.IO) {
                                                carregada.fonte
                                                    .getFilterList()
                                            }
                                        }
                                    } catch (e: CancellationException) {
                                        throw e
                                    } catch (e: Throwable) {
                                        AnimeFilterList()
                                    }
                                    // Com texto, filtro so de
                                    // cabecalho/separador sai,
                                    // igual a tela da fonte.
                                    val uteis = AnimeFilterList(
                                        filtros.filter {
                                            it !is AnimeFilter.Header &&
                                                it !is AnimeFilter.Separator
                                        },
                                    )
                                    // INKVERSE pacote 265: pagina
                                    // toda ja salva carrega a
                                    // proxima sozinha.
                                    val animes =
                                        buscarAnimesAteVisivel(
                                            context,
                                            carregada.id,
                                            RESULTADOS_POR_FONTE,
                                        ) { paginaAlvo ->
                                            chamarFonte {
                                                withContext(
                                                    Dispatchers.IO,
                                                ) {
                                                    carregada.fonte
                                                        .getSearchAnime(
                                                            paginaAlvo,
                                                            texto,
                                                            uteis,
                                                        )
                                                }
                                            }
                                        }
                                    ResultadoBuscaGlobal(
                                        fonte = carregada,
                                        animes = animes,
                                        carregando = false,
                                    )
""",
    "buscarAnimesAteVisivel(",
)

# 4. Feed de anime: busca salva idem.
trocar(
    FEED_ANIME,
    """                                    val pagina = chamarFonte {
                                        withContext(Dispatchers.IO) {
                                            buscarNaFonteFeed(
                                                carregada,
                                                salva,
                                            )
                                        }
                                    }
                                    ResultadoFeed(
                                        animes = sanitizarAnimes(
                                            pagina.animes,
                                        ).take(RESULTADOS_POR_BUSCA_FEED),
""",
    """                                    // INKVERSE pacote 265: pagina
                                    // toda ja salva carrega a
                                    // proxima sozinha.
                                    val animes =
                                        buscarAnimesAteVisivel(
                                            context,
                                            carregada.id,
                                            RESULTADOS_POR_BUSCA_FEED,
                                        ) { paginaAlvo ->
                                            chamarFonte {
                                                withContext(
                                                    Dispatchers.IO,
                                                ) {
                                                    buscarNaFonteFeed(
                                                        carregada,
                                                        salva,
                                                        paginaAlvo,
                                                    )
                                                }
                                            }
                                        }
                                    ResultadoFeed(
                                        animes = animes,
""",
    "buscarAnimesAteVisivel(",
)
trocar(
    FEED_ANIME,
    """private suspend fun buscarNaFonteFeed(
    carregada: FonteAnimeCarregada,
    salva: BuscaSalvaFeed,
) = when (salva.modo) {
    "popular" -> carregada.fonte.getPopularAnime(1)
    "recentes" -> if (carregada.suportaRecentes) {
        carregada.fonte.getLatestUpdates(1)
    } else {
        carregada.fonte.getPopularAnime(1)
    }
""",
    """private suspend fun buscarNaFonteFeed(
    carregada: FonteAnimeCarregada,
    salva: BuscaSalvaFeed,
    pagina: Int = 1,
) = when (salva.modo) {
    "popular" -> carregada.fonte.getPopularAnime(pagina)
    "recentes" -> if (carregada.suportaRecentes) {
        carregada.fonte.getLatestUpdates(pagina)
    } else {
        carregada.fonte.getPopularAnime(pagina)
    }
""",
    "pagina: Int = 1,",
)
trocar(
    FEED_ANIME,
    "        carregada.fonte.getSearchAnime(1, salva.termo, uteis)\n",
    "        carregada.fonte.getSearchAnime(pagina, salva.termo, uteis)\n",
    "getSearchAnime(pagina, salva.termo, uteis)",
)

# 5. Busca unica: anime pelo ajudante, manga pelo
# favorito ja calculado, mesmo teto.
trocar(
    UNIFICADA,
    "import eu.kanade.tachiyomi.ui.browse.anime.SeloNaBibliotecaAnime\n",
    "import eu.kanade.tachiyomi.ui.browse.anime."
    "MAX_PAGINAS_OCULTAS_AUTOMATICAS\n"
    "import eu.kanade.tachiyomi.ui.browse.anime.SeloNaBibliotecaAnime\n"
    "import eu.kanade.tachiyomi.ui.browse.anime."
    "buscarAnimesAteVisivel\n",
    "buscarAnimesAteVisivel\n",
)
trocar(
    UNIFICADA,
    """        val pagina = chamarFonte {
            withContext(Dispatchers.IO) {
                val fonte = carregada.fonte
                val filtros = try {
                    fonte.getFilterList()
                } catch (e: Throwable) {
                    AnimeFilterList()
                }
                val uteis = AnimeFilterList(
                    filtros.filter {
                        it !is AnimeFilter.Header &&
                            it !is AnimeFilter.Separator
                    },
                )
                fonte.getSearchAnime(1, texto, uteis)
            }
        }
        val animes = sanitizarAnimes(pagina.animes)
            .take(RESULTADOS_POR_FONTE_UNIFICADA)
""",
    """        val filtros = try {
            chamarFonte {
                withContext(Dispatchers.IO) {
                    carregada.fonte.getFilterList()
                }
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Throwable) {
            AnimeFilterList()
        }
        val uteis = AnimeFilterList(
            filtros.filter {
                it !is AnimeFilter.Header &&
                    it !is AnimeFilter.Separator
            },
        )
        // INKVERSE pacote 265: pagina toda ja salva
        // carrega a proxima sozinha.
        val animes = buscarAnimesAteVisivel(
            context,
            carregada.id,
            RESULTADOS_POR_FONTE_UNIFICADA,
        ) { paginaAlvo ->
            chamarFonte {
                withContext(Dispatchers.IO) {
                    carregada.fonte.getSearchAnime(
                        paginaAlvo,
                        texto,
                        uteis,
                    )
                }
            }
        }
""",
    "buscarAnimesAteVisivel(",
)
trocar(
    UNIFICADA,
    """    return try {
        val pagina = withTimeoutOrNull(60_000) {
            withContext(Dispatchers.IO) {
                fonte.getSearchManga(1, texto, fonte.getFilterList())
            }
        } ?: return base.copy(
            erro = "A fonte demorou demais pra responder.",
            carregando = false,
        )
        val obras = pagina.mangas
            .map { it.toDomainManga(fonte.id) }
            .distinctBy { it.url }
            .take(RESULTADOS_POR_FONTE_UNIFICADA)
        val locais = withContext(Dispatchers.IO) {
            context.appGraph.networkToLocalManga(obras)
        }
        base.copy(
            itens = locais.map { manga ->
""",
    """    return try {
        // INKVERSE pacote 265: com ocultar ligado,
        // pagina toda ja salva carrega a proxima
        // sozinha, com o mesmo teto do anime.
        val ocultar = context.appGraph.sourcePreferences
            .hideInLibraryItems.get()
        val filtros = withContext(Dispatchers.IO) {
            fonte.getFilterList()
        }
        val acumuladas = mutableListOf<Manga>()
        var paginaAlvo = 1
        var temProxima = true
        while (temProxima &&
            paginaAlvo <= MAX_PAGINAS_OCULTAS_AUTOMATICAS
        ) {
            val pagina = withTimeoutOrNull(60_000) {
                withContext(Dispatchers.IO) {
                    fonte.getSearchManga(
                        paginaAlvo,
                        texto,
                        filtros,
                    )
                }
            }
            if (pagina == null) {
                if (acumuladas.isEmpty()) {
                    return base.copy(
                        erro = "A fonte demorou demais pra responder.",
                        carregando = false,
                    )
                }
                break
            }
            val obras = pagina.mangas
                .map { it.toDomainManga(fonte.id) }
                .distinctBy { it.url }
            val locais = withContext(Dispatchers.IO) {
                context.appGraph.networkToLocalManga(obras)
            }
            val urlsVistas = acumuladas.map { it.url }.toSet()
            acumuladas += locais.filter { it.url !in urlsVistas }
            temProxima = pagina.hasNextPage && obras.isNotEmpty()
            if (!ocultar ||
                acumuladas.any { it.favoriteAt == null }
            ) {
                break
            }
            paginaAlvo++
        }
        val ordenadas = if (ocultar) {
            acumuladas.filter { it.favoriteAt == null } +
                acumuladas.filter { it.favoriteAt != null }
        } else {
            acumuladas
        }
        base.copy(
            itens = ordenadas
                .take(RESULTADOS_POR_FONTE_UNIFICADA)
                .map { manga ->
""",
    "MAX_PAGINAS_OCULTAS_AUTOMATICAS\n        ) {",
)
# Fecha o map com a indentacao nova.
trocar(
    UNIFICADA,
    """                ItemBuscaUnificada(
                    titulo = manga.title,
                    capa = manga.thumbnailUrl,
                    url = manga.url,
                    naBiblioteca = manga.favoriteAt != null,
                    manga = manga,
                )
            },
            carregando = false,
        )
""",
    """                    ItemBuscaUnificada(
                        titulo = manga.title,
                        capa = manga.thumbnailUrl,
                        url = manga.url,
                        naBiblioteca = manga.favoriteAt != null,
                        manga = manga,
                    )
                },
            carregando = false,
        )
""",
    "                        titulo = manga.title,",
)

texto_unificada = ler(UNIFICADA)
if "import eu.kanade.tachiyomi.ui.browse.anime.sanitizarAnimes\n" in texto_unificada:
    gravar(
        UNIFICADA,
        texto_unificada.replace(
            "import eu.kanade.tachiyomi.ui.browse.anime.sanitizarAnimes\n",
            "",
        ),
    )

# 6. Fonte de manga: ocultar dentro do PagingSource,
# buscando paginas seguintes no mesmo carregamento.
REPO_IFACE = (
    "domain/src/main/java/tachiyomi/domain/source/repository/"
    "SourceRepository.kt"
)
REPO_IMPL = "data/src/main/java/tachiyomi/data/source/SourceRepositoryImpl.kt"
PAGING = "data/src/main/java/tachiyomi/data/source/SourcePagingSource.kt"
GET_REMOTE = (
    "domain/src/main/java/tachiyomi/domain/source/interactor/"
    "GetRemoteManga.kt"
)
VM_MANGA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/source/browse/"
    "BrowseSourceViewModel.kt"
)
TELA_MANGA = (
    "app/src/main/java/eu/kanade/presentation/browse/"
    "BrowseSourceScreen.kt"
)

trocar(
    REPO_IFACE,
    """    fun search(sourceId: Long, query: String, filterList: FilterList): SourcePagingSource

    fun getPopular(sourceId: Long): SourcePagingSource

    fun getLatest(sourceId: Long): SourcePagingSource
""",
    """    fun search(
        sourceId: Long,
        query: String,
        filterList: FilterList,
        hideInLibraryItems: Boolean = false,
    ): SourcePagingSource

    fun getPopular(
        sourceId: Long,
        hideInLibraryItems: Boolean = false,
    ): SourcePagingSource

    fun getLatest(
        sourceId: Long,
        hideInLibraryItems: Boolean = false,
    ): SourcePagingSource
""",
    "hideInLibraryItems: Boolean = false,",
)
trocar(
    REPO_IMPL,
    """    override fun search(
        sourceId: Long,
        query: String,
        filterList: FilterList,
    ): SourcePagingSource {
        return SourceSearchPagingSource(
            { sourceManager.getOrStub(sourceId) },
            query,
            filterList,
            networkToLocalManga,
        )
    }

    override fun getPopular(sourceId: Long): SourcePagingSource {
        return SourcePopularPagingSource({ sourceManager.getOrStub(sourceId) }, networkToLocalManga)
    }

    override fun getLatest(sourceId: Long): SourcePagingSource {
        return SourceLatestPagingSource({ sourceManager.getOrStub(sourceId) }, networkToLocalManga)
    }
""",
    """    override fun search(
        sourceId: Long,
        query: String,
        filterList: FilterList,
        hideInLibraryItems: Boolean,
    ): SourcePagingSource {
        return SourceSearchPagingSource(
            { sourceManager.getOrStub(sourceId) },
            query,
            filterList,
            networkToLocalManga,
            hideInLibraryItems,
        )
    }

    override fun getPopular(
        sourceId: Long,
        hideInLibraryItems: Boolean,
    ): SourcePagingSource {
        return SourcePopularPagingSource(
            { sourceManager.getOrStub(sourceId) },
            networkToLocalManga,
            hideInLibraryItems,
        )
    }

    override fun getLatest(
        sourceId: Long,
        hideInLibraryItems: Boolean,
    ): SourcePagingSource {
        return SourceLatestPagingSource(
            { sourceManager.getOrStub(sourceId) },
            networkToLocalManga,
            hideInLibraryItems,
        )
    }
""",
    "hideInLibraryItems,\n        )\n    }\n\n    override fun getPopular(",
)
trocar(
    GET_REMOTE,
    """    operator fun invoke(sourceId: Long, query: String, filterList: FilterList): SourcePagingSource {
        return when (query) {
            QUERY_POPULAR -> repository.getPopular(sourceId)
            QUERY_LATEST -> repository.getLatest(sourceId)
            else -> repository.search(sourceId, query, filterList)
        }
    }
""",
    """    operator fun invoke(
        sourceId: Long,
        query: String,
        filterList: FilterList,
        hideInLibraryItems: Boolean = false,
    ): SourcePagingSource {
        return when (query) {
            QUERY_POPULAR -> repository.getPopular(
                sourceId,
                hideInLibraryItems,
            )
            QUERY_LATEST -> repository.getLatest(
                sourceId,
                hideInLibraryItems,
            )
            else -> repository.search(
                sourceId,
                query,
                filterList,
                hideInLibraryItems,
            )
        }
    }
""",
    "hideInLibraryItems: Boolean = false,",
)
trocar(
    VM_MANGA,
    "                getRemoteManga(sourceId, listing.query ?: \"\", listing.filters)\n",
    "                getRemoteManga(\n"
    "                    sourceId,\n"
    "                    listing.query ?: \"\",\n"
    "                    listing.filters,\n"
    "                    hideInLibraryItems,\n"
    "                )\n",
    "                    hideInLibraryItems,\n                )\n",
)
trocar(
    PAGING,
    """class SourceSearchPagingSource(
    source: suspend () -> Source,
    private val query: String,
    private val filters: FilterList,
    networkToLocalManga: NetworkToLocalManga,
) : BaseSourcePagingSource(source, networkToLocalManga) {
""",
    """class SourceSearchPagingSource(
    source: suspend () -> Source,
    private val query: String,
    private val filters: FilterList,
    networkToLocalManga: NetworkToLocalManga,
    hideInLibraryItems: Boolean = false,
) : BaseSourcePagingSource(
    source,
    networkToLocalManga,
    hideInLibraryItems,
) {
""",
    "hideInLibraryItems: Boolean = false,\n) : BaseSourcePagingSource(\n    source,\n    networkToLocalManga,\n    hideInLibraryItems,\n) {\n    override suspend fun requestNextPage(source: Source, currentPage: Int): MangasPage {\n        return source.getSearchManga(currentPage, query, filters)",
)
trocar(
    PAGING,
    """class SourcePopularPagingSource(
    source: suspend () -> Source,
    networkToLocalManga: NetworkToLocalManga,
) : BaseSourcePagingSource(source, networkToLocalManga) {
""",
    """class SourcePopularPagingSource(
    source: suspend () -> Source,
    networkToLocalManga: NetworkToLocalManga,
    hideInLibraryItems: Boolean = false,
) : BaseSourcePagingSource(
    source,
    networkToLocalManga,
    hideInLibraryItems,
) {
""",
    "class SourcePopularPagingSource(\n    source: suspend () -> Source,\n    networkToLocalManga: NetworkToLocalManga,\n    hideInLibraryItems: Boolean = false,",
)
trocar(
    PAGING,
    """class SourceLatestPagingSource(
    source: suspend () -> Source,
    networkToLocalManga: NetworkToLocalManga,
) : BaseSourcePagingSource(source, networkToLocalManga) {
""",
    """class SourceLatestPagingSource(
    source: suspend () -> Source,
    networkToLocalManga: NetworkToLocalManga,
    hideInLibraryItems: Boolean = false,
) : BaseSourcePagingSource(
    source,
    networkToLocalManga,
    hideInLibraryItems,
) {
""",
    "class SourceLatestPagingSource(\n    source: suspend () -> Source,\n    networkToLocalManga: NetworkToLocalManga,\n    hideInLibraryItems: Boolean = false,",
)
trocar(
    PAGING,
    """abstract class BaseSourcePagingSource(
    private val source: suspend () -> Source,
    private val networkToLocalManga: NetworkToLocalManga,
) : SourcePagingSource() {
""",
    """abstract class BaseSourcePagingSource(
    private val source: suspend () -> Source,
    private val networkToLocalManga: NetworkToLocalManga,
    private val hideInLibraryItems: Boolean = false,
) : SourcePagingSource() {
""",
    "private val hideInLibraryItems: Boolean = false,",
)
trocar(
    PAGING,
    """        return try {
            val source = source()
            val mangasPage = withContext(Dispatchers.IO) {
                requestNextPage(source, page.toInt())
                    .takeIf { it.mangas.isNotEmpty() }
                    ?: throw NoResultsException()
            }

            val manga = mangasPage.mangas
                .map { it.toDomainManga(source.id) }
                .filter { seenManga.add(it.url) }
                .let { networkToLocalManga(it) }

            LoadResult.Page(
                data = manga,
                prevKey = null,
                nextKey = if (mangasPage.hasNextPage) page + 1 else null,
            )
""",
    """        return try {
            val source = source()
            // INKVERSE pacote 265: com ocultar ligado,
            // pagina inteira ja favorita nao vira tela
            // vazia: busca as proximas paginas dentro
            // deste carregamento ate achar titulo fora
            // da biblioteca, com teto de paginas
            // seguidas e respeitando o fim da fonte.
            val visiveis = mutableListOf<Manga>()
            var paginaAtual = page
            var temProxima = true
            var primeira = true
            while (temProxima &&
                paginaAtual - page < MAX_PAGINAS_OCULTAS
            ) {
                val mangasPage = withContext(Dispatchers.IO) {
                    requestNextPage(source, paginaAtual.toInt())
                }
                if (mangasPage.mangas.isEmpty()) {
                    if (primeira) throw NoResultsException()
                    temProxima = false
                    break
                }
                primeira = false
                val manga = mangasPage.mangas
                    .map { it.toDomainManga(source.id) }
                    .filter { seenManga.add(it.url) }
                    .let { networkToLocalManga(it) }
                visiveis += if (hideInLibraryItems) {
                    manga.filter { !it.favorite }
                } else {
                    manga
                }
                temProxima = mangasPage.hasNextPage
                if (visiveis.isNotEmpty() || !temProxima ||
                    paginaAtual - page + 1 >= MAX_PAGINAS_OCULTAS
                ) {
                    break
                }
                paginaAtual++
            }

            LoadResult.Page(
                data = visiveis,
                prevKey = null,
                nextKey = if (temProxima) paginaAtual + 1 else null,
            )
""",
    "MAX_PAGINAS_OCULTAS",
)
trocar(
    PAGING,
    "class NoResultsException : Exception()\n",
    """class NoResultsException : Exception()

// INKVERSE pacote 265: teto de paginas seguidas
// atras de titulo fora da biblioteca por
// carregamento, igual ao lado anime.
private const val MAX_PAGINAS_OCULTAS = 10L
""",
    "MAX_PAGINAS_OCULTAS = 10L",
)
trocar(
    TELA_MANGA,
    """    if (mangaList.itemCount == 0 && mangaList.loadState.refresh is LoadState.Loading) {
""",
    """    // INKVERSE pacote 265: pagina toda oculta com a
    // proxima ainda carregando mostra espera, nao a
    // tela vazia de nenhum resultado.
    if (mangaList.itemCount == 0 &&
        (
            mangaList.loadState.refresh is LoadState.Loading ||
                mangaList.loadState.append is LoadState.Loading
            )
    ) {
""",
    "INKVERSE pacote 265: pagina toda oculta com a",
)

# 7. Texto novo nos tres idiomas, ancorado na linha
# do aviso existente de cada arquivo.
for caminho, texto_novo in [
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        "Procurando títulos fora da sua biblioteca...",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        "Procurando títulos fora da sua biblioteca...",
    ),
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        "Looking for titles outside your library...",
    ),
]:
    linhas = ler(caminho).splitlines(keepends=True)
    if any("ink_procurando_fora_biblioteca" in linha for linha in linhas):
        continue
    indice = [
        i for i, linha in enumerate(linhas)
        if "ink_todos_ocultos_na_biblioteca" in linha
    ]
    if len(indice) != 1:
        print("Ancora de string nao unica em " + caminho)
        sys.exit(1)
    linhas.insert(
        indice[0] + 1,
        '    <string name="ink_procurando_fora_biblioteca">'
        + texto_novo
        + "</string>\n",
    )
    gravar(caminho, "".join(linhas))

# 8. Doc, CHANGELOG e NOVIDADES com guarda, sem
# ancorar no topo mutavel (licao da correcao 253).
gravar(
    "docs/architecture/INKVERSE-OCULTOS-CARREGA-PROXIMA-265.md",
    DOC,
)
if "## INKVERSE pacote 265" not in ler("CHANGELOG.md"):
    gravar("CHANGELOG.md", ler("CHANGELOG.md").rstrip() + "\n" + CHANGELOG)
novidades = ler("NOVIDADES.md")
if "a fonte não para mais no" not in novidades:
    novidades = novidades.replace(
        "## Português\n", "## Português\n\n" + NOV_PT, 1,
    )
if "a source no longer stops at the notice" not in novidades:
    novidades = novidades.replace(
        "## English\n", "## English\n\n" + NOV_EN, 1,
    )
gravar("NOVIDADES.md", novidades)

print("Pacote 265 aplicado.")
