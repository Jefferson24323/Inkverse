# Pacote 346 - Capa larga panorama no
# Feed e favoritar em lote na busca
# global.
#
# "Proximo" dele de 2027-01-02 01:37,
# continuando a fila registrada do
# AniZen (339, item 1 do Navegar): capa
# larga panorama no Feed e favoritar
# em lote na busca global.
#
# AniZen conferido no repositorio
# (github.com/salmanbappi/AniZen,
# LICENSE Apache 2.0, adaptar com
# credito): no Feed, o botao de
# panorama (icone de foto) liga a capa
# larga; capa cuja imagem e larga
# entra em 200dp no formato 3:2
# (AnimeCover.Panorama), capa em pe
# continua no formato livro. Na busca
# global, segurar num resultado entra
# na selecao, tocar alterna, e a barra
# de selecao adiciona os escolhidos a
# biblioteca, com categorias
# (BulkFavoriteScreenModel).
#
# Aqui o Feed so tinha capa em pe e a
# busca global de anime nao tinha
# selecao: adicionar era um por vez
# pelos detalhes. Entrou: botao de
# capa larga no topo do Feed, com a
# escolha guardada e nascendo
# desligada; ligada, capa cuja imagem
# e larga abre em 200dp 3:2 e capa em
# pe nao muda. Na busca global,
# segurar entra na selecao (vale
# entre fontes), tocar alterna, voltar
# limpa a selecao antes de sair, e a
# barra de baixo adiciona em lote com
# categorias, reusando o mesmo
# adicionar da selecao da fonte.
# Contador so dos novos, sem dizer
# quantos ja estao salvos (343). O
# lado manga nao tem Feed de buscas
# salvas e a busca global dele ja
# adiciona pelo toque longo nos
# detalhes; nao muda.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 345\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 345 ainda nao aplicado; abortando sem escrever.")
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


PREFS = (
    "app/src/main/java/eu/kanade/tachiyomi/util/"
    "BuscaAnimePreferencias.kt"
)
FEED = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeFeed.kt"
)
BUSCA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "browse/anime/AnimeBuscaGlobal.kt"
)

# 1) Escolha da capa larga guardada,
#    nascendo desligada: nada muda pra
#    quem nao tocar no botao.
editar(
    PREFS,
    '    private const val CHAVE_SOMENTE_FIXADAS = "somente_fixadas"\n',
    '    private const val CHAVE_SOMENTE_FIXADAS = "somente_fixadas"\n'
    '    private const val CHAVE_FEED_PANORAMA = "feed_capa_panorama"\n',
)
editar(
    PREFS,
    """    fun definirSomenteFixadas(context: Context, somente: Boolean) {
        prefs(context).edit().putBoolean(CHAVE_SOMENTE_FIXADAS, somente).apply()
    }
""",
    """    fun definirSomenteFixadas(context: Context, somente: Boolean) {
        prefs(context).edit().putBoolean(CHAVE_SOMENTE_FIXADAS, somente).apply()
    }

    // INKVERSE pacote 346: capa larga panorama no Feed,
    // igual ao botao de panorama do AniZen. Nasce
    // desligada; a escolha fica guardada.
    fun capaPanoramaFeed(context: Context): Boolean {
        return prefs(context).getBoolean(CHAVE_FEED_PANORAMA, false)
    }

    fun definirCapaPanoramaFeed(context: Context, panorama: Boolean) {
        prefs(context).edit().putBoolean(CHAVE_FEED_PANORAMA, panorama).apply()
    }
""",
)

# 2) Feed: botao de panorama no topo,
#    igual ao AniZen.
editar(
    FEED,
    "import mihon.icons.materialsymbols.rounded.Newspaper\n",
    "import mihon.icons.materialsymbols.rounded.Newspaper\n"
    "import mihon.icons.materialsymbols.rounded.Photo\n",
)
editar(
    FEED,
    """    var excluindoCategoria by remember {
        mutableStateOf<String?>(null)
    }
""",
    """    var excluindoCategoria by remember {
        mutableStateOf<String?>(null)
    }
    // INKVERSE pacote 346: capa larga panorama no
    // Feed, igual ao AniZen, escolha guardada.
    var capaPanorama by remember {
        mutableStateOf(
            BuscaAnimePreferencias.capaPanoramaFeed(context),
        )
    }
""",
)
editar(
    FEED,
    """            IconButton(
                onClick = {
                    buscas = AnimeFeed.carregar(context)
                    atualizar(buscas)
                },
""",
    """            IconButton(
                onClick = {
                    capaPanorama = !capaPanorama
                    BuscaAnimePreferencias
                        .definirCapaPanoramaFeed(context, capaPanorama)
                },
            ) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Photo,
                    contentDescription = stringResource(
                        MR.strings.ink_feed_capa_panorama,
                    ),
                    tint = if (capaPanorama) {
                        MaterialTheme.colorScheme.primary
                    } else {
                        MaterialTheme.colorScheme.onSurfaceVariant
                    },
                )
            }
            IconButton(
                onClick = {
                    buscas = AnimeFeed.carregar(context)
                    atualizar(buscas)
                },
""",
)
editar(
    FEED,
    """                        GrupoFeed(
                            arrastar = Modifier.draggableHandle(),
""",
    """                        GrupoFeed(
                            panorama = capaPanorama,
                            arrastar = Modifier.draggableHandle(),
""",
)
editar(
    FEED,
    """@Composable
private fun GrupoFeed(
    arrastar: Modifier,
""",
    """@Composable
private fun GrupoFeed(
    panorama: Boolean,
    arrastar: Modifier,
""",
)
editar(
    FEED,
    """                        CapaFeed(
                            fonteId = salva.fonteId,
""",
    """                        CapaFeed(
                            panorama = panorama,
                            fonteId = salva.fonteId,
""",
)

# 3) Capa do Feed: ligada a panorama,
#    imagem larga abre em 200dp 3:2,
#    igual ao AnimeCover.Panorama do
#    AniZen; imagem em pe nao muda.
editar(
    FEED,
    """@Composable
private fun CapaFeed(
    fonteId: Long,
    capaPersonalizada: String?,
    anime: SAnime,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
) {
    val degradeTitulo = Brush.verticalGradient(
        colors = listOf(
            Color.Transparent,
            Color.Black.copy(alpha = 0.85f),
        ),
    )
    Box(
        modifier = Modifier
            .width(112.dp)
            .aspectRatio(0.68f)
""",
    """@Composable
private fun CapaFeed(
    panorama: Boolean,
    fonteId: Long,
    capaPersonalizada: String?,
    anime: SAnime,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
) {
    val degradeTitulo = Brush.verticalGradient(
        colors = listOf(
            Color.Transparent,
            Color.Black.copy(alpha = 0.85f),
        ),
    )
    val capa = capaPersonalizada
        ?: runCatching { anime.thumbnail_url }.getOrNull()
    // INKVERSE pacote 346: panorama so alarga a capa
    // cuja imagem e larga de verdade, igual ao
    // AniZen; capa em pe continua no formato livro.
    var capaLarga by remember(capa, panorama) {
        mutableStateOf(false)
    }
    Box(
        modifier = Modifier
            .width(if (capaLarga) 200.dp else 112.dp)
            .aspectRatio(if (capaLarga) 1.5f else 0.68f)
""",
)
editar(
    FEED,
    """        val capa = capaPersonalizada
            ?: runCatching { anime.thumbnail_url }.getOrNull()
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                // INKVERSE pacote 340: capa com a fonte
                // junto, nao a URL crua.
                model = CapaFonteAnime(
""",
    """        if (!capa.isNullOrBlank()) {
            AsyncImage(
                // INKVERSE pacote 340: capa com a fonte
                // junto, nao a URL crua.
                model = CapaFonteAnime(
""",
)
editar(
    FEED,
    """                placeholder = ColorPainter(
                    MaterialTheme.colorScheme.surfaceVariant,
                ),
                error = ColorPainter(
                    MaterialTheme.colorScheme.surfaceVariant,
                ),
                contentDescription = anime.title,
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .fillMaxSize()
                    .alpha(if (naBiblioteca) 0.34f else 1f),
            )
        } else {
            Text(
                text = anime.title.take(1).uppercase(),
                style = MaterialTheme.typography.headlineLarge,
""",
    """                placeholder = ColorPainter(
                    MaterialTheme.colorScheme.surfaceVariant,
                ),
                error = ColorPainter(
                    MaterialTheme.colorScheme.surfaceVariant,
                ),
                onSuccess = { estado ->
                    val tamanho = estado.painter.intrinsicSize
                    capaLarga = panorama &&
                        tamanho.width > tamanho.height
                },
                contentDescription = anime.title,
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .fillMaxSize()
                    .alpha(if (naBiblioteca) 0.34f else 1f),
            )
        } else {
            Text(
                text = anime.title.take(1).uppercase(),
                style = MaterialTheme.typography.headlineLarge,
""",
)

# 4) Busca global: selecao em lote
#    igual ao favoritar em lote do
#    AniZen, segurada fora da tela.
editar(
    BUSCA,
    "import androidx.compose.foundation.background\n",
    "import androidx.compose.foundation.background\n"
    "import androidx.compose.foundation.border\n",
)
editar(
    BUSCA,
    "import androidx.compose.foundation.clickable\n",
    "import androidx.compose.foundation.clickable\n"
    "import androidx.compose.foundation.combinedClickable\n",
)
editar(
    BUSCA,
    "import androidx.compose.foundation.layout.height\n",
    "import androidx.compose.foundation.layout.height\n"
    "import androidx.compose.foundation.layout.navigationBarsPadding\n",
)
editar(
    BUSCA,
    "import androidx.compose.material3.MaterialTheme\n",
    "import androidx.compose.material3.MaterialTheme\n"
    "import androidx.compose.material3.Surface\n",
)
editar(
    BUSCA,
    "import eu.kanade.tachiyomi.util.TraducaoAutomatica\n",
    "import eu.kanade.tachiyomi.util.TraducaoAutomatica\n"
    "import eu.kanade.tachiyomi.util.system.toast\n",
)
editar(
    BUSCA,
    "import mihon.icons.materialsymbols.rounded.DoneAll\n",
    "import mihon.icons.materialsymbols.rounded.DoneAll\n"
    "import mihon.icons.materialsymbols.rounded.Edit\n",
)
editar(
    BUSCA,
    "import mihon.icons.materialsymbols.rounded.Keep\n",
    "import mihon.icons.materialsymbols.rounded.Keep\n"
    "import mihon.icons.materialsymbols.roundedfilled.CheckCircle\n"
    "import mihon.icons.materialsymbols.roundedfilled.Favorite\n",
)
editar(
    BUSCA,
    "import tachiyomi.i18n.MR\n",
    "import tachiyomi.core.common.i18n.stringResource\n"
    "import tachiyomi.i18n.MR\n",
)
editar(
    BUSCA,
    """    val geracao = mutableStateOf(0)
    val iniciado = mutableStateOf(false)
    val lista = LazyListState()
}
""",
    """    val geracao = mutableStateOf(0)
    val iniciado = mutableStateOf(false)
    val lista = LazyListState()
    // INKVERSE pacote 346: selecao em lote da busca
    // global, igual ao favoritar em lote do AniZen.
    // A chave junta fonte e endereco, pra selecao
    // valer entre fontes sem misturar titulo igual
    // de fonte diferente.
    val selecionados = mutableStateOf<
        Map<String, SelecionadoBuscaGlobal>
    >(emptyMap())
}

private data class SelecionadoBuscaGlobal(
    val fonteId: Long,
    val anime: SAnime,
)
""",
)
editar(
    BUSCA,
    """    var buscando by estadoBusca.buscando
    var tarefa by estadoBusca.tarefa
    var geracao by estadoBusca.geracao
""",
    """    var buscando by estadoBusca.buscando
    var tarefa by estadoBusca.tarefa
    var geracao by estadoBusca.geracao
    var selecionados by estadoBusca.selecionados
    var salvandoSelecao by remember { mutableStateOf(false) }
    var mostrarCategoriasSelecao by remember {
        mutableStateOf(false)
    }
    var versaoSelo by remember { mutableStateOf(0) }
    var bibliotecasPorFonte by remember {
        mutableStateOf<Map<Long, EstadoBibliotecaAnime>>(
            emptyMap(),
        )
    }
    // INKVERSE pacote 346: contador so dos novos,
    // sem dizer quantos ja estao salvos (343).
    val novosSelecionados = selecionados.values.count { sel ->
        val estadoFonte = bibliotecasPorFonte[sel.fonteId]
        estadoFonte != null &&
            sel.anime.url in estadoFonte.conferidas &&
            sel.anime.url !in estadoFonte.naBiblioteca
    }
""",
)
editar(
    BUSCA,
    """    fun abrirAnime(fonte: FonteAnimeCarregada, anime: SAnime) {
        AnimeFontes.lembrarAnime(fonte.id, anime)
        navigator.push(AnimeDetailsRoute(fonte.id, anime.url))
    }
""",
    """    fun abrirAnime(fonte: FonteAnimeCarregada, anime: SAnime) {
        AnimeFontes.lembrarAnime(fonte.id, anime)
        navigator.push(AnimeDetailsRoute(fonte.id, anime.url))
    }

    // INKVERSE pacote 346: segurar entra na selecao
    // e tocar alterna, igual ao AniZen; adicionar
    // reusa o mesmo caminho da selecao da fonte,
    // com categorias e aviso so dos novos (343).
    fun alternarSelecao(fonte: FonteAnimeCarregada, anime: SAnime) {
        val chave = fonte.id.toString() + ":" + anime.url
        selecionados = if (chave in selecionados) {
            selecionados - chave
        } else {
            selecionados + (chave to SelecionadoBuscaGlobal(
                fonteId = fonte.id,
                anime = anime,
            ))
        }
    }

    fun salvarSelecionados(categoriaIds: Set<Long> = emptySet()) {
        if (salvandoSelecao) return
        val escolhidos = selecionados.values.toList()
        if (escolhidos.isEmpty()) return
        salvandoSelecao = true
        escopo.launch {
            var novos = 0
            try {
                escolhidos.forEach { sel ->
                    if (AnimeBanco.adicionarBibliotecaComCategorias(
                            context,
                            sel.fonteId,
                            sel.anime,
                            categoriaIds,
                        )
                    ) {
                        novos++
                    }
                }
                context.toast(
                    when {
                        novos > 0 -> context.stringResource(
                            MR.strings
                                .ink_novos_adicionados_biblioteca,
                            novos,
                        )
                        categoriaIds.isNotEmpty() ->
                            context.stringResource(
                                MR.strings.ink_categorias_salvas,
                            )
                        else -> context.stringResource(
                            MR.strings.ink_nenhum_novo_adicionar,
                        )
                    },
                )
                selecionados = emptyMap()
                versaoSelo++
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                context.toast(
                    "Não deu pra salvar na biblioteca. Tente de novo.",
                )
            } finally {
                salvandoSelecao = false
            }
        }
    }
""",
)
editar(
    BUSCA,
    "    BackHandler { voltar() }\n",
    """    // INKVERSE pacote 346: voltar limpa a selecao
    // antes de sair da busca, igual ao AniZen.
    BackHandler {
        if (selecionados.isNotEmpty()) {
            selecionados = emptyMap()
        } else {
            voltar()
        }
    }
""",
)
editar(
    BUSCA,
    """                LazyColumn(
                    state = estadoBusca.lista,
                    modifier = Modifier.fillMaxSize(),
""",
    """                LazyColumn(
                    state = estadoBusca.lista,
                    modifier = Modifier.weight(1f),
""",
)
editar(
    BUSCA,
    """                        GrupoBuscaGlobal(
                            resultado = resultado,
""",
    """                        GrupoBuscaGlobal(
                            versaoSelo = versaoSelo,
                            modoSelecao = selecionados.isNotEmpty(),
                            selecionados = selecionados.keys,
                            onAlternarSelecao = { anime ->
                                alternarSelecao(resultado.fonte, anime)
                            },
                            onEstadoBiblioteca = { estadoFonte ->
                                if (
                                    bibliotecasPorFonte[
                                        resultado.fonte.id
                                    ] != estadoFonte
                                ) {
                                    bibliotecasPorFonte =
                                        bibliotecasPorFonte +
                                        (resultado.fonte.id to
                                            estadoFonte)
                                }
                            },
                            resultado = resultado,
""",
)

# 5) Barra da selecao embaixo da lista,
#    igual a da fonte: adicionar so os
#    novos e Categorias.
editar(
    BUSCA,
    """                            onAbrirAnime = { anime ->
                                abrirAnime(resultado.fonte, anime)
                            },
                        )
                    }
                }
            }
        }
    }
}
""",
    """                            onAbrirAnime = { anime ->
                                abrirAnime(resultado.fonte, anime)
                            },
                        )
                    }
                }
                if (selecionados.isNotEmpty()) {
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier.padding(top = 4.dp),
                    ) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_selecionados_contagem,
                                selecionados.size,
                            ),
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                            modifier = Modifier.weight(1f),
                        )
                        TextButton(
                            onClick = { selecionados = emptyMap() },
                            enabled = !salvandoSelecao,
                        ) {
                            Text(
                                stringResource(
                                    MR.strings.ink_limpar_selecao,
                                ),
                            )
                        }
                    }
                    Surface(
                        color = MaterialTheme.colorScheme
                            .surfaceContainer,
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .navigationBarsPadding(),
                        ) {
                            Column(
                                horizontalAlignment =
                                Alignment.CenterHorizontally,
                                modifier = Modifier
                                    .weight(1f)
                                    .clickable(
                                        enabled = !salvandoSelecao &&
                                            novosSelecionados > 0,
                                    ) {
                                        salvarSelecionados()
                                    }
                                    .padding(vertical = 10.dp),
                            ) {
                                if (salvandoSelecao) {
                                    CircularProgressIndicator(
                                        modifier = Modifier.size(24.dp),
                                    )
                                } else {
                                    Icon(
                                        imageVector = MaterialSymbols
                                            .RoundedFilled.Favorite,
                                        contentDescription = null,
                                        tint = MaterialTheme
                                            .colorScheme.primary,
                                    )
                                }
                                Text(
                                    text = stringResource(
                                        MR.strings
                                            .ink_adicionar_novos_biblioteca,
                                        novosSelecionados,
                                    ),
                                    style = MaterialTheme
                                        .typography.labelLarge,
                                    color = MaterialTheme
                                        .colorScheme.primary,
                                )
                            }
                            Column(
                                horizontalAlignment =
                                Alignment.CenterHorizontally,
                                modifier = Modifier
                                    .weight(1f)
                                    .clickable(
                                        enabled = !salvandoSelecao,
                                    ) {
                                        mostrarCategoriasSelecao = true
                                    }
                                    .padding(vertical = 10.dp),
                            ) {
                                Icon(
                                    imageVector =
                                    MaterialSymbols.Rounded.Edit,
                                    contentDescription = null,
                                    tint = MaterialTheme
                                        .colorScheme.primary,
                                )
                                Text(
                                    text = stringResource(
                                        MR.strings.ink_categorias,
                                    ),
                                    style = MaterialTheme
                                        .typography.labelLarge,
                                    color = MaterialTheme
                                        .colorScheme.primary,
                                )
                            }
                        }
                    }
                }
            }
        }
    }

    if (mostrarCategoriasSelecao) {
        DialogoCategoriasAnime(
            iniciais = emptySet(),
            onSalvar = { escolhidas ->
                salvarSelecionados(escolhidas)
            },
            onFechar = { mostrarCategoriasSelecao = false },
        )
    }
}
""",
)

# 6) Grupo e capa da busca global com
#    selecao: segurar entra, tocar
#    alterna, marca de selecionado.
editar(
    BUSCA,
    """@Composable
private fun GrupoBuscaGlobal(
    resultado: ResultadoBuscaGlobal,
    onAbrirFonte: () -> Unit,
    onAbrirAnime: (SAnime) -> Unit,
) {
""",
    """@Composable
private fun GrupoBuscaGlobal(
    versaoSelo: Int,
    modoSelecao: Boolean,
    selecionados: Set<String>,
    onAlternarSelecao: (SAnime) -> Unit,
    onEstadoBiblioteca: (EstadoBibliotecaAnime) -> Unit,
    resultado: ResultadoBuscaGlobal,
    onAbrirFonte: () -> Unit,
    onAbrirAnime: (SAnime) -> Unit,
) {
""",
)
editar(
    BUSCA,
    """    val estadoBiblioteca = estadoBibliotecaAnime(
        fonteId = fonte.id,
        animes = resultado.animes,
    )
""",
    """    val estadoBiblioteca = estadoBibliotecaAnime(
        fonteId = fonte.id,
        animes = resultado.animes,
        versao = versaoSelo,
    )
    // INKVERSE pacote 346: o contador da selecao
    // le as conferidas de cada fonte daqui.
    LaunchedEffect(estadoBiblioteca) {
        onEstadoBiblioteca(estadoBiblioteca)
    }
""",
)
editar(
    BUSCA,
    """                        CapaBuscaGlobal(
                            fonteId = fonte.id,
                            capaPersonalizada =
                            capasPersonalizadas[anime.url],
                            anime = anime,
                            naBiblioteca = anime.url in urlsBiblioteca,
                            onClick = { onAbrirAnime(anime) },
                        )
""",
    """                        CapaBuscaGlobal(
                            fonteId = fonte.id,
                            capaPersonalizada =
                            capasPersonalizadas[anime.url],
                            anime = anime,
                            naBiblioteca = anime.url in urlsBiblioteca,
                            selecionado = (fonte.id.toString() +
                                ":" + anime.url) in selecionados,
                            onClick = {
                                if (modoSelecao) {
                                    onAlternarSelecao(anime)
                                } else {
                                    onAbrirAnime(anime)
                                }
                            },
                            onLongClick = {
                                onAlternarSelecao(anime)
                            },
                        )
""",
)
editar(
    BUSCA,
    """@Composable
private fun CapaBuscaGlobal(
    fonteId: Long,
    capaPersonalizada: String?,
    anime: SAnime,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
) {
""",
    """@Composable
private fun CapaBuscaGlobal(
    fonteId: Long,
    capaPersonalizada: String?,
    anime: SAnime,
    naBiblioteca: Boolean,
    selecionado: Boolean,
    onClick: () -> Unit,
    onLongClick: () -> Unit,
) {
""",
)
editar(
    BUSCA,
    """            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        val capa = capaPersonalizada ?: anime.thumbnail_url
""",
    """            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .then(
                if (selecionado) {
                    Modifier.border(
                        width = 3.dp,
                        color = MaterialTheme.colorScheme.primary,
                        shape = RoundedCornerShape(16.dp),
                    )
                } else {
                    Modifier
                },
            )
            .combinedClickable(
                onClick = onClick,
                onLongClick = onLongClick,
            ),
        contentAlignment = Alignment.Center,
    ) {
        val capa = capaPersonalizada ?: anime.thumbnail_url
""",
)
editar(
    BUSCA,
    """        if (naBiblioteca) {
            SeloNaBibliotecaAnime(
                modifier = Modifier.align(Alignment.TopStart),
            )
        }
    }
}
""",
    """        if (naBiblioteca) {
            SeloNaBibliotecaAnime(
                modifier = Modifier.align(Alignment.TopStart),
            )
        }
        if (selecionado) {
            Icon(
                imageVector = MaterialSymbols
                    .RoundedFilled.CheckCircle,
                contentDescription = null,
                tint = MaterialTheme.colorScheme.primary,
                modifier = Modifier
                    .align(Alignment.TopEnd)
                    .padding(4.dp),
            )
        }
    }
}
""",
)

# 7) Textos novos nos tres idiomas.
TEXTOS = {
    "i18n/src/commonMain/moko-resources/base/strings.xml": (
        '    <string name="ink_feed_arrastar_busca">Drag to reorder</string>\n',
        '    <string name="ink_feed_capa_panorama">Wide cover in the Feed</string>\n'
        '    <string name="ink_selecionados_contagem">%1$d selected</string>\n',
    ),
    "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml": (
        '    <string name="ink_feed_arrastar_busca">Arrastar pra reordenar</string>\n',
        '    <string name="ink_feed_capa_panorama">Capa larga no Feed</string>\n'
        '    <string name="ink_selecionados_contagem">%1$d selecionado(s)</string>\n',
    ),
    "i18n/src/commonMain/moko-resources/pt/strings.xml": (
        '    <string name="ink_feed_arrastar_busca">Arrastar para reordenar</string>\n',
        '    <string name="ink_feed_capa_panorama">Capa larga no Feed</string>\n'
        '    <string name="ink_selecionados_contagem">%1$d selecionado(s)</string>\n',
    ),
}
for caminho, (ancora, novos) in TEXTOS.items():
    editar(caminho, ancora, ancora + novos)

# 8) Doc do pacote.
doc = raiz / "docs/architecture/INKVERSE-PANORAMA-FAVORITAR-LOTE-346.md"
doc.parent.mkdir(parents=True, exist_ok=True)
if not doc.exists():
    doc.write_text(
        "# Capa panorama no Feed e favoritar em lote (346)\n"
        "\n"
        "Proximo dele de 2027-01-02, continuando a fila\n"
        "registrada do AniZen (339, item 1 do Navegar):\n"
        "capa larga panorama no Feed e favoritar em\n"
        "lote na busca global. AniZen conferido no\n"
        "repositorio (Apache 2.0, adaptar com credito):\n"
        "botao de panorama no Feed, capa larga em\n"
        "200dp 3:2 so quando a imagem e larga\n"
        "(AnimeCover.Panorama), e selecao na busca\n"
        "global segurando no resultado, com barra pra\n"
        "adicionar em lote com categorias\n"
        "(BulkFavoriteScreenModel).\n"
        "\n"
        "Aqui o Feed so tinha capa em pe e a busca\n"
        "global de anime nao tinha selecao. Agora:\n"
        "botao de capa larga no topo do Feed, escolha\n"
        "guardada nascendo desligada, imagem larga\n"
        "abrindo em 200dp 3:2 e imagem em pe sem\n"
        "mudar; na busca global, segurar entra na\n"
        "selecao entre fontes, tocar alterna, voltar\n"
        "limpa a selecao antes de sair e a barra de\n"
        "baixo adiciona em lote com categorias,\n"
        "reusando o adicionar da selecao da fonte.\n"
        "Contador so dos novos, sem dizer quantos ja\n"
        "estao salvos (343). Manga nao tem Feed de\n"
        "buscas salvas e nao muda.\n"
        "\n"
        "Fila do AniZen que ainda falta: player com\n"
        "filtros de imagem, Anime4K adaptativo,\n"
        "volume 200%, proporcao personalizada e\n"
        "botoes configuraveis; downloads com\n"
        "gerenciador externo, espaco antes, legenda\n"
        "junto e pre-carregar o proximo; container\n"
        "por aba e vidro fosco; estatisticas de\n"
        "habito, exportar diagnostico e distribuicao\n"
        "de notas.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 346" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 346\n"
        "- Capa larga panorama no Feed e favoritar\n"
        "  em lote na busca global, proximo dele de\n"
        "  2027-01-02 continuando a fila registrada\n"
        "  do AniZen (339). AniZen conferido\n"
        "  (Apache 2.0, credito): botao de panorama\n"
        "  no Feed com capa larga 200dp 3:2 so\n"
        "  quando a imagem e larga, e selecao na\n"
        "  busca global segurando no resultado, com\n"
        "  adicionar em lote e categorias. Aqui o\n"
        "  Feed so tinha capa em pe e a busca global\n"
        "  nao tinha selecao. Entrou: botao de capa\n"
        "  larga no topo do Feed, escolha guardada\n"
        "  nascendo desligada; segurar na busca\n"
        "  global entra na selecao entre fontes,\n"
        "  tocar alterna, voltar limpa antes de\n"
        "  sair, barra de baixo adiciona em lote\n"
        "  com categorias reusando o adicionar da\n"
        "  fonte, contador so dos novos (343).\n"
        "  Textos novos nos tres idiomas. Manga\n"
        "  sem Feed de buscas salvas, nao muda.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "O Feed agora tem capa larga"
if guarda not in texto:
    item = (
        "- " + guarda + ": toque no botão de foto no topo do "
        "Feed e as capas cuja imagem é larga abrem bem mais "
        "largas, sem cortar as capas em pé. E na busca global "
        "agora dá pra segurar num resultado e selecionar "
        "vários, de fontes diferentes, pra adicionar tudo de "
        "uma vez na biblioteca, com categorias.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace("## Português\n", "## Português\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "The Feed now has wide covers" not in texto:
    item = (
        "- The Feed now has wide covers: tap the photo button "
        "at the top of the Feed and covers whose image is "
        "wide open much wider, without cropping portrait "
        "covers. And in global search you can now long-press "
        "a result and select several, from different "
        "sources, to add them all to your library at once, "
        "with categories.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace("## English\n", "## English\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 346 aplicado.")
