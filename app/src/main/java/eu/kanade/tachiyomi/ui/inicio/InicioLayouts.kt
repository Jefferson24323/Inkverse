package eu.kanade.tachiyomi.ui.inicio

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.blur
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.inkverse.domain.progress.ProgressMediaType
import app.inkverse.domain.progress.UnifiedProgressEntry
import coil3.compose.AsyncImage
import coil3.request.ImageRequest
import coil3.size.Precision
import dev.zacsweers.metrox.viewmodel.metroViewModel
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.presentation.theme.cantoCapa
import eu.kanade.tachiyomi.R
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco
import eu.kanade.tachiyomi.ui.browse.anime.AnimeTemporada
import eu.kanade.tachiyomi.ui.browse.anime.HistoricoAnimeSalvo
import eu.kanade.tachiyomi.ui.browse.anime.SecaoAnimesTemporada
import eu.kanade.tachiyomi.ui.browse.anime.SecaoQueroAssistirDepois
import eu.kanade.tachiyomi.ui.browse.anime.SecaoSortearEpisodio
import eu.kanade.tachiyomi.ui.browse.anime.TemporadaAnime
import eu.kanade.tachiyomi.ui.browse.anime.modoAnonimoAtivo
import eu.kanade.tachiyomi.ui.browse.anime.retomarEpisodioSalvo
import eu.kanade.tachiyomi.ui.inicio.continuefeed.SecaoContinuarUnificado
import eu.kanade.tachiyomi.ui.inicio.continuefeed.UnifiedProgressViewModel
import eu.kanade.tachiyomi.ui.inicio.discovery.SecaoDescoberta
import eu.kanade.tachiyomi.ui.reader.ReaderActivity
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Bookmark
import mihon.icons.materialsymbols.rounded.FilterList
import mihon.icons.materialsymbols.rounded.MoreVert
import mihon.icons.materialsymbols.rounded.Search
import mihon.icons.materialsymbols.rounded.Settings
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
import tachiyomi.domain.manga.model.MangaCover
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

// INKVERSE pacote 175: cada layout muda a estrutura do
// Inicio, nao so a paleta (pacote 156). Os prints de
// referencia do Jefferson: Crunchyroll com heroi de tela
// cheia e fileiras, Kototoro com pesquisar no topo,
// cartao grande de continuar e mini-cartao flutuante.
// Netflix, Prime Video e Disney+ seguem o mesmo espirito
// de streaming, cada um com seu formato de capa e botao.
// Sem logo nem marca de outro app: o simbolo no topo e o
// do INKVERSE. Heroi e fileiras usam dados reais que ja
// existem (temporada do AniList com cache, continuar
// unificado, quero assistir depois); sem dado, a secao
// some em vez de inventar conteudo. O layout INKVERSE
// continua exatamente como estava, no InicioTab.

private class ContinuarEstado(
    val entries: List<UnifiedProgressEntry>,
    val erro: String?,
    val abrir: (UnifiedProgressEntry) -> Unit,
)

// Mesmo retomar da fileira unificada do pacote 148:
// manga abre o leitor no capitulo salvo, anime busca os
// servidores e abre o player na posicao salva.
@Composable
private fun lembrarContinuar(): ContinuarEstado {
    val context = LocalContext.current
    val viewModel = metroViewModel<UnifiedProgressViewModel>()
    val state by viewModel.state.collectAsStateWithLifecycle()
    val scope = rememberCoroutineScope()
    var animeHistory by remember {
        mutableStateOf<List<HistoricoAnimeSalvo>>(emptyList())
    }
    var carregado by remember { mutableStateOf(false) }
    var ativo by remember { mutableStateOf<String?>(null) }
    var erro by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(state.entries) {
        carregado = false
        animeHistory = if (modoAnonimoAtivo(context)) {
            emptyList()
        } else {
            try {
                AnimeBanco.continuarAssistindo(context, limite = 50L)
            } catch (error: CancellationException) {
                throw error
            } catch (_: Exception) {
                emptyList()
            }
        }
        carregado = true
    }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        viewModel.refresh()
    }

    val entries = if (modoAnonimoAtivo(context)) {
        state.entries.filter { it.mediaType == ProgressMediaType.MANGA }
    } else {
        state.entries
    }

    return ContinuarEstado(entries, erro ?: state.errorMessage) { entry ->
        if (ativo == null) {
            erro = null
            when (entry.mediaType) {
                ProgressMediaType.MANGA -> {
                    val mangaId = entry.mediaId.toLongOrNull()
                    val chapterId = entry.itemId.toLongOrNull()
                    if (mangaId == null || chapterId == null) {
                        erro = "Não foi possível identificar " +
                            "este capítulo salvo."
                    } else {
                        context.startActivity(
                            ReaderActivity.newIntent(
                                context,
                                mangaId,
                                chapterId,
                            ),
                        )
                    }
                }
                ProgressMediaType.ANIME -> {
                    val episodeId = entry.itemId.toLongOrNull()
                    val saved = animeHistory.firstOrNull {
                        it.episodioId == episodeId
                    }
                    if (!carregado || saved == null) {
                        erro = "O episódio não está disponível " +
                            "para retomada. Abra o anime " +
                            "pela biblioteca."
                    } else {
                        ativo = entry.stableKey
                        scope.launch {
                            erro = retomarEpisodioSalvo(context, saved)
                            ativo = null
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun lembrarTemporada(): List<AnimeTemporada> {
    val context = LocalContext.current
    var animes by remember {
        mutableStateOf<List<AnimeTemporada>>(emptyList())
    }
    LaunchedEffect(Unit) {
        animes = withContext(Dispatchers.IO) {
            runCatching {
                TemporadaAnime.buscar(context, false)
            }.getOrNull().orEmpty()
        }
    }
    return animes
}

@Composable
private fun TopoStreaming(onPesquisar: () -> Unit) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Image(
            painter = painterResource(R.drawable.ink_icon),
            contentDescription = null,
            modifier = Modifier
                .size(38.dp)
                .clip(RoundedCornerShape(10.dp)),
        )
        Spacer(Modifier.weight(1f))
        IconButton(onClick = onPesquisar) {
            Icon(
                imageVector = MaterialSymbols.Rounded.Search,
                contentDescription = stringResource(
                    MR.strings.action_search,
                ),
                tint = Color.White,
                modifier = Modifier.size(28.dp),
            )
        }
    }
}

@Composable
fun InicioStreaming(
    layout: AppLayout,
    onBuscar: (String) -> Unit,
    onPesquisar: () -> Unit,
    rodape: @Composable () -> Unit,
) {
    val animes = lembrarTemporada()
    val herois = animes.take(6)
    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState()),
        verticalArrangement = Arrangement.spacedBy(18.dp),
    ) {
        if (herois.isEmpty()) {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(MaterialTheme.colorScheme.surface),
            ) {
                TopoStreaming(onPesquisar)
            }
        } else {
            HeroiStreaming(
                layout = layout,
                herois = herois,
                onBuscar = onBuscar,
                onPesquisar = onPesquisar,
            )
        }
        Column(
            modifier = Modifier.padding(horizontal = 16.dp),
            verticalArrangement = Arrangement.spacedBy(18.dp),
        ) {
            SecaoContinuarUnificado()
            if (animes.isEmpty()) {
                SecaoAnimesTemporada(onBuscar = onBuscar)
            } else {
                FileiraTemporadaStreaming(
                    layout = layout,
                    animes = animes,
                    onBuscar = onBuscar,
                )
            }
            SecaoQueroAssistirDepois()
            SecaoSortearEpisodio()
            SecaoDescoberta()
            rodape()
            Spacer(Modifier.height(8.dp))
        }
    }
}

// INKVERSE pacote 317: pedido da imagem do
// banner com tamanho de tela cheia e precisao
// exata, pra decodificar na maior resolucao
// que a fonte tem, sem reduzir por baixo.
// So o banner pede grande; o resto da tela
// continua no tamanho do cartao, com o cache
// do Coil guardando a imagem ja baixada.
// INKVERSE pacote 353: capa do Continuar
// com a fonte junto nos dois lados, nao
// a URL crua (340). Sem fonte guardada,
// cai na URL como antes.
private fun modeloCapaContinuar(
    entry: UnifiedProgressEntry,
): Any? {
    val url = entry.thumbnailUrl ?: return null
    val fonteId = entry.sourceId ?: return url
    return if (entry.mediaType ==
        ProgressMediaType.ANIME
    ) {
        CapaFonteAnime(
            fonteId = fonteId,
            url = url,
            naBiblioteca = true,
        )
    } else {
        MangaCover(
            mangaId = entry.mediaId.toLongOrNull()
                ?: 0L,
            sourceId = fonteId,
            isMangaFavorite = true,
            url = url,
            lastModified = null,
        )
    }
}

@Composable
private fun lembrarPedidoImagemBanner(
    url: String?,
    largura: Int,
    altura: Int,
): ImageRequest {
    val contexto = LocalContext.current
    return remember(url, largura, altura) {
        ImageRequest.Builder(contexto)
            .data(url)
            .size(largura, altura)
            .precision(Precision.EXACT)
            .build()
    }
}

@Composable
private fun HeroiStreaming(
    layout: AppLayout,
    herois: List<AnimeTemporada>,
    onBuscar: (String) -> Unit,
    onPesquisar: () -> Unit,
) {
    val pagerState = rememberPagerState { herois.size }
    val altura = when (layout) {
        AppLayout.CRUNCHYROLL -> 560.dp
        AppLayout.NETFLIX -> 520.dp
        AppLayout.DISNEY -> 500.dp
        else -> 440.dp
    }
    Column {
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(altura),
        ) {
            HorizontalPager(
                state = pagerState,
                modifier = Modifier.fillMaxSize(),
            ) { pagina ->
                val anime = herois[pagina]
                Box(modifier = Modifier.fillMaxSize()) {
                    if (!anime.capa.isNullOrBlank()) {
                        AsyncImage(
                            model = lembrarPedidoImagemBanner(
                                anime.capa,
                                1080,
                                1920,
                            ),
                            contentDescription = anime.titulo,
                            contentScale = ContentScale.Crop,
                            modifier = Modifier.fillMaxSize(),
                        )
                    }
                    Box(
                        modifier = Modifier
                            .fillMaxSize()
                            .background(
                                Brush.verticalGradient(
                                    listOf(
                                        Color.Black.copy(alpha = 0.35f),
                                        Color.Transparent,
                                        Color.Black.copy(alpha = 0.55f),
                                        MaterialTheme.colorScheme.background,
                                    ),
                                ),
                            ),
                    )
                    ConteudoHeroi(
                        layout = layout,
                        anime = anime,
                        onBuscar = onBuscar,
                        modifier = Modifier.align(Alignment.BottomCenter),
                    )
                }
            }
            TopoStreaming(onPesquisar)
        }
        IndicadorHeroi(
            layout = layout,
            total = herois.size,
            atual = pagerState.currentPage,
        )
    }
}

@Composable
private fun ConteudoHeroi(
    layout: AppLayout,
    anime: AnimeTemporada,
    onBuscar: (String) -> Unit,
    modifier: Modifier = Modifier,
) {
    val centrado = layout == AppLayout.NETFLIX ||
        layout == AppLayout.DISNEY
    Column(
        modifier = modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 14.dp),
        horizontalAlignment = if (centrado) {
            Alignment.CenterHorizontally
        } else {
            Alignment.Start
        },
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Text(
            text = anime.titulo,
            style = MaterialTheme.typography.headlineMedium,
            fontWeight = FontWeight.ExtraBold,
            color = Color.White,
            textAlign = if (centrado) TextAlign.Center else null,
            maxLines = 3,
            overflow = TextOverflow.Ellipsis,
        )
        val meta = listOfNotNull(
            anime.formato,
            if (anime.episodios > 0) {
                anime.episodios.toString() + " " +
                    stringResource(MR.strings.ink_episodios)
            } else {
                null
            },
            anime.generos.take(3).joinToString(", ")
                .takeIf { it.isNotBlank() },
        ).joinToString(" · ")
        if (meta.isNotBlank()) {
            Text(
                text = meta,
                style = MaterialTheme.typography.bodyMedium,
                color = Color.White.copy(alpha = 0.85f),
                textAlign = if (centrado) TextAlign.Center else null,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
        if (!anime.sinopse.isNullOrBlank() &&
            layout != AppLayout.NETFLIX
        ) {
            Text(
                text = anime.sinopse,
                style = MaterialTheme.typography.bodyMedium,
                color = Color.White.copy(alpha = 0.9f),
                textAlign = if (centrado) TextAlign.Center else null,
                maxLines = 3,
                overflow = TextOverflow.Ellipsis,
            )
        }
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(12.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            val botaoBranco = layout == AppLayout.NETFLIX ||
                layout == AppLayout.DISNEY
            Button(
                onClick = { onBuscar(anime.tituloBusca) },
                modifier = Modifier
                    .weight(1f)
                    .height(52.dp),
                shape = RoundedCornerShape(
                    if (layout == AppLayout.PRIME_VIDEO) 8.dp else 50.dp,
                ),
                colors = if (botaoBranco) {
                    ButtonDefaults.buttonColors(
                        containerColor = Color.White,
                        contentColor = Color.Black,
                    )
                } else {
                    ButtonDefaults.buttonColors()
                },
            ) {
                Icon(
                    imageVector = MaterialSymbols.RoundedFilled.PlayArrow,
                    contentDescription = null,
                )
                Spacer(Modifier.width(8.dp))
                Text(
                    text = stringResource(
                        if (layout == AppLayout.CRUNCHYROLL) {
                            MR.strings.ink_comece_assistir_e1
                        } else {
                            MR.strings.ink_assistir
                        },
                    ),
                    fontWeight = FontWeight.Bold,
                )
            }
            // Marcador: abre a busca nas fontes pra salvar
            // na biblioteca ou no assistir depois.
            OutlinedButton(
                onClick = { onBuscar(anime.tituloBusca) },
                modifier = Modifier.size(52.dp),
                shape = CircleShape,
                contentPadding = PaddingValues(0.dp),
            ) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Bookmark,
                    contentDescription = stringResource(
                        MR.strings.ink_assistir_depois,
                    ),
                    tint = Color.White,
                )
            }
        }
    }
}

@Composable
private fun IndicadorHeroi(layout: AppLayout, total: Int, atual: Int) {
    if (total <= 1) return
    val barrinhas = layout == AppLayout.CRUNCHYROLL ||
        layout == AppLayout.PRIME_VIDEO
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 4.dp),
        horizontalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        repeat(total) { indice ->
            Box(
                modifier = Modifier
                    .then(
                        if (barrinhas) {
                            Modifier.weight(1f).height(4.dp)
                        } else {
                            Modifier.size(8.dp)
                        },
                    )
                    .clip(RoundedCornerShape(50))
                    .background(
                        if (indice == atual) {
                            MaterialTheme.colorScheme.primary
                        } else {
                            Color.White.copy(alpha = 0.35f)
                        },
                    ),
            )
        }
    }
}

@Composable
private fun FileiraTemporadaStreaming(
    layout: AppLayout,
    animes: List<AnimeTemporada>,
    onBuscar: (String) -> Unit,
) {
    val paisagem = layout == AppLayout.CRUNCHYROLL ||
        layout == AppLayout.PRIME_VIDEO
    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text(
            text = stringResource(
                if (layout == AppLayout.CRUNCHYROLL) {
                    MR.strings.ink_animes_em_alta
                } else {
                    MR.strings.ink_temporada_titulo
                },
            ),
            style = MaterialTheme.typography.titleLarge,
            fontWeight = FontWeight.Bold,
        )
        LazyRow(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            items(animes, key = { it.tituloBusca }) { anime ->
                Column(
                    modifier = Modifier.width(
                        if (paisagem) 220.dp else 124.dp,
                    ),
                ) {
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .aspectRatio(if (paisagem) 16f / 9f else 2f / 3f)
                            .clip(
                                RoundedCornerShape(
                                    if (layout == AppLayout.DISNEY) {
                                        16.dp
                                    } else {
                                        layout.cantoCapa
                                    },
                                ),
                            )
                            .background(
                                MaterialTheme.colorScheme.surfaceVariant,
                            )
                            .clickable { onBuscar(anime.tituloBusca) },
                        contentAlignment = Alignment.Center,
                    ) {
                        val imagemCartao = if (paisagem) {
                            anime.banner ?: anime.capa
                        } else {
                            anime.capa
                        }
                        if (!imagemCartao.isNullOrBlank()) {
                            AsyncImage(
                                model = lembrarPedidoImagemBanner(
                                    imagemCartao,
                                    if (paisagem) 1280 else 720,
                                    if (paisagem) 720 else 1080,
                                ),
                                contentDescription = anime.titulo,
                                contentScale = ContentScale.Crop,
                                modifier = Modifier.fillMaxSize(),
                            )
                        } else {
                            Text(
                                text = anime.titulo.take(1).uppercase(),
                                color = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                        }
                    }
                    Spacer(Modifier.height(6.dp))
                    Text(
                        text = anime.titulo,
                        style = MaterialTheme.typography.bodySmall,
                        maxLines = 2,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
            }
        }
    }
}

@Composable
fun InicioKototoro(
    onBuscar: (String) -> Unit,
    onPesquisar: () -> Unit,
    onExplorar: () -> Unit,
    onMais: () -> Unit,
    onHistorico: () -> Unit,
    onBiblioteca: () -> Unit,
    rodape: @Composable () -> Unit,
) {
    val continuar = lembrarContinuar()
    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 16.dp, vertical = 12.dp),
        verticalArrangement = Arrangement.spacedBy(18.dp),
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            Text(
                text = stringResource(MR.strings.ink_inicio),
                style = MaterialTheme.typography.headlineMedium,
                fontWeight = FontWeight.Bold,
            )
            Surface(
                modifier = Modifier
                    .weight(1f)
                    .height(52.dp)
                    .clickable(onClick = onPesquisar),
                shape = RoundedCornerShape(50),
                color = MaterialTheme.colorScheme.surfaceContainerHigh,
            ) {
                Row(
                    modifier = Modifier.padding(horizontal = 16.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Search,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Text(
                        text = stringResource(
                            MR.strings.ink_pesquisar_reticencias,
                        ),
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1,
                    )
                }
            }
            Surface(
                shape = RoundedCornerShape(50),
                color = MaterialTheme.colorScheme.surfaceContainerHigh,
            ) {
                Row {
                    IconButton(onClick = onExplorar) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded
                                .FilterList,
                            contentDescription = stringResource(
                                MR.strings.ink_explorar,
                            ),
                        )
                    }
                    IconButton(onClick = onMais) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.MoreVert,
                            contentDescription = stringResource(
                                MR.strings.label_more,
                            ),
                        )
                    }
                }
            }
        }

        continuar.erro?.let { mensagem ->
            Text(
                text = mensagem,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.error,
            )
        }

        if (continuar.entries.isNotEmpty()) {
            CartaoGrandeContinuar(continuar)
            FileiraHistoricoKototoro(
                continuar = continuar,
                onHistorico = onHistorico,
            )
        }

        Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    text = stringResource(MR.strings.ink_acesso_rapido),
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.weight(1f),
                )
                IconButton(onClick = onMais) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Settings,
                        contentDescription = stringResource(
                            MR.strings.label_settings,
                        ),
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                CartaoAcessoRapido(
                    rotulo = stringResource(MR.strings.label_settings),
                    onClick = onMais,
                    modifier = Modifier.weight(1f),
                )
                CartaoAcessoRapido(
                    rotulo = stringResource(MR.strings.label_library),
                    onClick = onBiblioteca,
                    modifier = Modifier.weight(1f),
                )
            }
        }

        SecaoDescoberta()
        SecaoAnimesTemporada(onBuscar = onBuscar)
        SecaoQueroAssistirDepois()
        SecaoSortearEpisodio()
        rodape()
        Spacer(Modifier.height(8.dp))
    }
}

@Composable
private fun CartaoAcessoRapido(
    rotulo: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
) {
    Surface(
        modifier = modifier
            .height(88.dp)
            .clickable(onClick = onClick),
        shape = RoundedCornerShape(24.dp),
        color = MaterialTheme.colorScheme.surfaceContainerLow,
    ) {
        Column(
            modifier = Modifier.fillMaxSize(),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center,
        ) {
            Icon(
                imageVector = MaterialSymbols.Rounded.Settings,
                contentDescription = null,
                tint = MaterialTheme.colorScheme.primary,
            )
            Spacer(Modifier.height(6.dp))
            Text(
                text = rotulo,
                style = MaterialTheme.typography.bodyMedium,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
    }
}

@Composable
private fun CartaoGrandeContinuar(continuar: ContinuarEstado) {
    val itens = continuar.entries.take(7)
    val pagerState = rememberPagerState { itens.size }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        HorizontalPager(
            state = pagerState,
            modifier = Modifier
                .fillMaxWidth()
                .height(196.dp),
            pageSpacing = 12.dp,
        ) { pagina ->
            val entry = itens[pagina]
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .clip(RoundedCornerShape(24.dp))
                    .background(MaterialTheme.colorScheme.surfaceVariant)
                    .clickable { continuar.abrir(entry) },
            ) {
                if (!entry.thumbnailUrl.isNullOrBlank()) {
                    AsyncImage(
                        model = modeloCapaContinuar(entry),
                        contentDescription = null,
                        contentScale = ContentScale.Crop,
                        modifier = Modifier
                            .fillMaxSize()
                            .blur(18.dp),
                    )
                }
                Box(
                    modifier = Modifier
                        .fillMaxSize()
                        .background(Color.Black.copy(alpha = 0.45f)),
                )
                Row(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(16.dp),
                    horizontalArrangement = Arrangement.spacedBy(16.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Box(
                        modifier = Modifier
                            .width(96.dp)
                            .fillMaxHeight()
                            .clip(RoundedCornerShape(16.dp))
                            .background(
                                MaterialTheme.colorScheme.surfaceContainer,
                            ),
                        contentAlignment = Alignment.Center,
                    ) {
                        if (!entry.thumbnailUrl.isNullOrBlank()) {
                            AsyncImage(
                                model = modeloCapaContinuar(entry),
                                contentDescription = entry.title,
                                contentScale = ContentScale.Crop,
                                modifier = Modifier.fillMaxSize(),
                            )
                        } else {
                            Text(
                                text = entry.title.take(1).uppercase(),
                                style = MaterialTheme.typography
                                    .headlineMedium,
                                color = Color.White,
                            )
                        }
                    }
                    Column(
                        verticalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        Surface(
                            shape = RoundedCornerShape(50),
                            color = Color.Black.copy(alpha = 0.55f),
                        ) {
                            Row(
                                modifier = Modifier.padding(
                                    horizontal = 12.dp,
                                    vertical = 6.dp,
                                ),
                                verticalAlignment = Alignment
                                    .CenterVertically,
                                horizontalArrangement = Arrangement
                                    .spacedBy(6.dp),
                            ) {
                                Icon(
                                    imageVector = MaterialSymbols
                                        .RoundedFilled.PlayArrow,
                                    contentDescription = null,
                                    tint = Color.White,
                                    modifier = Modifier.size(16.dp),
                                )
                                Text(
                                    text = stringResource(
                                        if (entry.mediaType ==
                                            ProgressMediaType.ANIME
                                        ) {
                                            MR.strings
                                                .ink_continuar_assistindo
                                        } else {
                                            MR.strings.ink_continuar_lendo
                                        },
                                    ),
                                    style = MaterialTheme.typography
                                        .labelMedium,
                                    color = Color.White,
                                    maxLines = 1,
                                )
                            }
                        }
                        Text(
                            text = entry.title,
                            style = MaterialTheme.typography
                                .headlineSmall,
                            fontWeight = FontWeight.Bold,
                            color = Color.White,
                            maxLines = 2,
                            overflow = TextOverflow.Ellipsis,
                        )
                        Text(
                            text = entry.itemTitle,
                            style = MaterialTheme.typography.bodyMedium,
                            color = Color.White.copy(alpha = 0.85f),
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                        )
                        if (entry.total > 0L) {
                            LinearProgressIndicator(
                                progress = { entry.progressFraction },
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .height(4.dp)
                                    .clip(RoundedCornerShape(50)),
                            )
                        }
                    }
                }
            }
        }
        if (itens.size > 1) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(
                    6.dp,
                    Alignment.CenterHorizontally,
                ),
            ) {
                repeat(itens.size) { indice ->
                    Box(
                        modifier = Modifier
                            .size(
                                width = if (indice ==
                                    pagerState.currentPage
                                ) {
                                    22.dp
                                } else {
                                    8.dp
                                },
                                height = 8.dp,
                            )
                            .clip(RoundedCornerShape(50))
                            .background(
                                if (indice == pagerState.currentPage) {
                                    Color.White
                                } else {
                                    Color.White.copy(alpha = 0.35f)
                                },
                            ),
                    )
                }
            }
        }
    }
}

@Composable
private fun FileiraHistoricoKototoro(
    continuar: ContinuarEstado,
    onHistorico: () -> Unit,
) {
    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(
                text = stringResource(MR.strings.ink_historico),
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
            )
            Spacer(Modifier.width(8.dp))
            Text(
                text = continuar.entries.size.toString(),
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.weight(1f),
            )
            IconButton(onClick = onHistorico) {
                Text(
                    text = "→",
                    style = MaterialTheme.typography.titleLarge,
                )
            }
            IconButton(onClick = onHistorico) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Settings,
                    contentDescription = stringResource(
                        MR.strings.ink_historico,
                    ),
                    tint = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        LazyRow(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            items(
                continuar.entries,
                key = { it.stableKey },
            ) { entry ->
                Column(modifier = Modifier.width(172.dp)) {
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .aspectRatio(16f / 10f)
                            .clip(RoundedCornerShape(18.dp))
                            .background(
                                MaterialTheme.colorScheme.surfaceVariant,
                            )
                            .clickable { continuar.abrir(entry) },
                        contentAlignment = Alignment.Center,
                    ) {
                        if (!entry.thumbnailUrl.isNullOrBlank()) {
                            AsyncImage(
                                model = modeloCapaContinuar(entry),
                                contentDescription = entry.title,
                                contentScale = ContentScale.Crop,
                                modifier = Modifier.fillMaxSize(),
                            )
                        } else {
                            Text(
                                text = entry.title.take(1).uppercase(),
                                color = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                        }
                        if (entry.total > 0L) {
                            LinearProgressIndicator(
                                progress = { entry.progressFraction },
                                modifier = Modifier
                                    .align(Alignment.BottomCenter)
                                    .fillMaxWidth()
                                    .height(4.dp),
                            )
                        }
                    }
                    Spacer(Modifier.height(6.dp))
                    Text(
                        text = entry.title,
                        style = MaterialTheme.typography.bodyMedium,
                        maxLines = 2,
                        overflow = TextOverflow.Ellipsis,
                    )
                    Text(
                        text = entry.itemTitle,
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.primary,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
            }
        }
    }
}

// Mini-cartao flutuante do Kototoro, acima da barra de
// baixo em qualquer aba: o item mais recente do
// continuar, tocando retoma do ponto certo.
@Composable
fun MiniContinuarFlutuante() {
    val continuar = lembrarContinuar()
    val entry = continuar.entries.firstOrNull() ?: return
    Surface(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { continuar.abrir(entry) },
        shape = RoundedCornerShape(50),
        color = MaterialTheme.colorScheme.surfaceContainerHigh
            .copy(alpha = 0.96f),
        shadowElevation = 12.dp,
    ) {
        Row(
            modifier = Modifier.padding(
                horizontal = 12.dp,
                vertical = 8.dp,
            ),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Box(
                modifier = Modifier
                    .size(width = 40.dp, height = 56.dp)
                    .clip(RoundedCornerShape(12.dp))
                    .background(MaterialTheme.colorScheme.surfaceVariant),
                contentAlignment = Alignment.Center,
            ) {
                if (!entry.thumbnailUrl.isNullOrBlank()) {
                    AsyncImage(
                        model = modeloCapaContinuar(entry),
                        contentDescription = entry.title,
                        contentScale = ContentScale.Crop,
                        modifier = Modifier.fillMaxSize(),
                    )
                } else {
                    Text(
                        text = entry.title.take(1).uppercase(),
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = entry.title,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Bold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                Text(
                    text = stringResource(
                        MR.strings.ink_continuar_reproducao,
                    ),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1,
                )
            }
            Icon(
                imageVector = MaterialSymbols.RoundedFilled.PlayArrow,
                contentDescription = stringResource(
                    MR.strings.ink_continuar_reproducao,
                ),
                modifier = Modifier.size(30.dp),
            )
        }
    }
}
