package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyListState
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.ColorPainter
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import app.inkverse.feature.watch.PlayCapability
import app.inkverse.feature.watch.PlaySourceCapabilities
import app.inkverse.feature.watch.WatchContentType
import coil3.compose.AsyncImage
import eu.kanade.presentation.components.SearchToolbar
import eu.kanade.tachiyomi.animesource.model.AnimeFilter
import eu.kanade.tachiyomi.animesource.model.AnimeFilterList
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import eu.kanade.tachiyomi.util.BuscaAnimePreferencias
import eu.kanade.tachiyomi.util.TraducaoAutomatica
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Semaphore
import kotlinx.coroutines.sync.withPermit
import kotlinx.coroutines.withContext
import mihon.app.di.appGraph
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.AnimeSourceRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.automirroredrounded.ArrowForward
import mihon.icons.materialsymbols.rounded.DoneAll
import mihon.icons.materialsymbols.rounded.Error
import mihon.icons.materialsymbols.rounded.FilterList
import mihon.icons.materialsymbols.rounded.Keep
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.material.Scaffold
import tachiyomi.presentation.core.i18n.stringResource

// INKVERSE - Busca global de animes (auditoria 31).
//
// Mesmo lugar e comportamento da busca global do AniZen/Aniyomi
// (Apache 2.0, adaptado): um toque em Navegar -> Animes -> Fontes
// abre esta tela, que procura o mesmo texto em todas as fontes
// instaladas e agrupa os resultados por fonte, cada fonte com o
// seu carregando/erro sem derrubar as outras. Fonte oculta pelo
// filtro de fontes nao entra, e fonte 18+ so entra com o
// interruptor ligado. Tocar numa capa abre os detalhes de sempre.

private data class ResultadoBuscaGlobal(
    val fonte: FonteAnimeCarregada,
    val animes: List<SAnime> = emptyList(),
    val erro: String? = null,
    val carregando: Boolean = true,
    // INKVERSE pacote 103: quantos o filtro
    // dublado/legendado escondeu nesta fonte, pra
    // tela nao dizer que a fonte nao achou nada.
    val ocultosAudio: Int = 0,
)

// No maximo 4 fontes buscando ao mesmo tempo: com dezenas de
// extensoes instaladas, disparar tudo de uma vez trava a rede e
// as proprias fontes. As outras esperam a vez na fila.
private const val FONTES_AO_MESMO_TEMPO = 4

// Teto por fonte na fileira de capas; o resto fica na fonte,
// pelo botao "Abrir fonte" do cabecalho do grupo.
private const val RESULTADOS_POR_FONTE = 30

// INKVERSE pacote 163: tela propria da busca global de anime,
// aberta pela lupa de Fontes, pelo atalho do icone e ao tocar num
// anime da temporada (ja com o titulo, buscando). Sem o cabecalho
// e as abas do Navegar por cima, como a busca global de manga.
// INKVERSE pacote 276: estado da busca global
// fora do composable, segurado pelo ViewModel
// da entrada de navegacao (padrao do 266 e do
// manga): abrir um anime e voltar mantem busca,
// filtros, resultados e posicao, e a busca
// continua rodando nos detalhes.
private class AnimeBuscaGlobalEstado(
    termoInicial: String,
    filtroAudioInicial: Int,
    somenteFixadasInicial: Boolean,
    somenteComResultadoInicial: Boolean,
) {
    val busca = mutableStateOf(termoInicial)
    val termoBuscado = mutableStateOf("")
    val filtroAudio = mutableStateOf(filtroAudioInicial)
    val somenteFixadas = mutableStateOf(somenteFixadasInicial)
    val somenteComResultado =
        mutableStateOf(somenteComResultadoInicial)
    val tipoPlay = mutableStateOf<WatchContentType?>(null)
    val resultados =
        mutableStateOf<List<ResultadoBuscaGlobal>>(emptyList())
    val buscando = mutableStateOf(false)
    val tarefa = mutableStateOf<Job?>(null)
    val geracao = mutableStateOf(0)
    val iniciado = mutableStateOf(false)
    val lista = LazyListState()
}

private class AnimeBuscaGlobalEstadoViewModel(
    val estado: AnimeBuscaGlobalEstado,
) : ViewModel()

@Composable
fun AnimeBuscaGlobalScreen(termoInicial: String = "") {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val estado = remember {
        AnimeCatalogoState().apply {
            termoBuscaGlobalPendente = termoInicial.ifBlank { null }
            fontesDesativadas = context
                .getSharedPreferences(AnimeFontes.PREFS_ANIME, Context.MODE_PRIVATE)
                .getStringSet("fontes_desativadas", emptySet())
                .orEmpty()
                .toSet()
        }
    }
    Scaffold { contentPadding ->
        AnimeBuscaGlobalContent(
            estado = estado,
            contentPadding = contentPadding,
            onVoltar = { navigator.pop() },
        )
    }
}

@Composable
fun AnimeBuscaGlobalContent(
    estado: AnimeCatalogoState,
    contentPadding: PaddingValues,
    onVoltar: (() -> Unit)? = null,
) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    // INKVERSE pacote 276: estado segurado pelo
    // ViewModel da entrada; o escopo e o dele,
    // pra busca nao cancelar ao abrir detalhes.
    val estadoVm: AnimeBuscaGlobalEstadoViewModel = viewModel(
        factory = viewModelFactory {
            initializer {
                val appContext = context.applicationContext
                AnimeBuscaGlobalEstadoViewModel(
                    AnimeBuscaGlobalEstado(
                        termoInicial = estado
                            .termoBuscaGlobalPendente.orEmpty(),
                        filtroAudioInicial =
                        FiltroAudioAnime.ler(appContext),
                        somenteFixadasInicial =
                        BuscaAnimePreferencias
                            .somenteFixadas(appContext),
                        somenteComResultadoInicial =
                        appContext.appGraph
                            .sourcePreferences
                            .globalSearchFilterState.get(),
                    ),
                )
            }
        },
    )
    val estadoBusca = estadoVm.estado
    val escopo = estadoVm.viewModelScope

    var busca by estadoBusca.busca
    var termoBuscado by estadoBusca.termoBuscado
    // INKVERSE pacote 163: o interruptor saiu daqui e foi pra
    // Configuracoes -> Navegar, ja ativado; a busca so le a
    // preferencia guardada.
    val incluirAdultas = remember {
        BuscaAnimePreferencias.incluirFontes18(context)
    }
    var filtroAudio by estadoBusca.filtroAudio
    var somenteFixadas by estadoBusca.somenteFixadas
    var somenteComResultado by estadoBusca.somenteComResultado
    var tipoPlay by estadoBusca.tipoPlay
    var resultados by estadoBusca.resultados
    var buscando by estadoBusca.buscando
    var tarefa by estadoBusca.tarefa
    var geracao by estadoBusca.geracao

    fun voltar() {
        tarefa?.cancel()
        onVoltar?.invoke()
    }

    fun abrirAnime(fonte: FonteAnimeCarregada, anime: SAnime) {
        AnimeFontes.lembrarAnime(fonte.id, anime)
        navigator.push(AnimeDetailsRoute(fonte.id, anime.url))
    }

    fun executarBusca(
        textoAlvo: String,
        incluirAdultasAlvo: Boolean,
        tipoAlvo: WatchContentType? = tipoPlay,
    ) {
        val texto = textoAlvo.trim()
        if (texto.isBlank()) return
        // Busca nova cancela a anterior: resposta velha nunca
        // sobrescreve o resultado da busca atual.
        geracao++
        val minhaGeracao = geracao
        tarefa?.cancel()
        termoBuscado = texto
        val fixadas = carregarFixadas(context)
        val fontes = estado.fontesCarregadas.filter { carregada ->
            val chave = "fonte:" + carregada.id
            // INKVERSE pacote 228 (Etapa 5): so
            // fonte habilitada compativel com a
            // categoria. Extensao de anime atual
            // declara LEGACY_ANIME (pacote 226):
            // entra em Anime/Todos, nunca em
            // Filme, Serie ou Dorama por presuncao.
            val capacidades =
                PlaySourceCapabilities.LEGACY_ANIME
            val compativel = if (tipoAlvo == null) {
                PlayCapability.SEARCH in
                    capacidades.capabilities
            } else {
                capacidades.supports(
                    tipoAlvo,
                    PlayCapability.SEARCH,
                )
            }
            compativel &&
                chave !in estado.fontesDesativadas &&
                carregada.pacote !in estado.fontesDesativadas &&
                (incluirAdultasAlvo || !carregada.adulta) &&
                (
                    !somenteFixadas || chave in fixadas ||
                        carregada.pacote in fixadas
                    )
        }.sortedWith(
            compareBy(
                {
                    "fonte:" + it.id !in fixadas &&
                        it.pacote !in fixadas
                },
                { it.nome.lowercase() },
            ),
        )
        resultados = fontes.map { ResultadoBuscaGlobal(fonte = it) }
        buscando = fontes.isNotEmpty()
        if (fontes.isEmpty()) return
        tarefa = escopo.launch {
            try {
                val permissoes = Semaphore(FONTES_AO_MESMO_TEMPO)
                coroutineScope {
                    fontes.map { carregada ->
                        async {
                            permissoes.withPermit {
                                val resultado = try {
                                    val filtros = try {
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
                                } catch (e: CancellationException) {
                                    throw e
                                } catch (e: Throwable) {
                                    ResultadoBuscaGlobal(
                                        fonte = carregada,
                                        // INKVERSE pacote 297: sem
                                        // resultados e vazio, nao erro.
                                        erro = if (
                                            ehSemResultadosFonte(e)
                                        ) {
                                            null
                                        } else {
                                            mensagemErroFonte(e)
                                                .substringBefore("\n")
                                        },
                                        carregando = false,
                                    )
                                }
                                if (minhaGeracao == geracao) {
                                    resultados = resultados.map {
                                        if (it.fonte.id == carregada.id) {
                                            resultado
                                        } else {
                                            it
                                        }
                                    }
                                }
                            }
                        }
                    }.awaitAll()
                }
            } catch (e: CancellationException) {
                throw e
            } finally {
                if (minhaGeracao == geracao) {
                    buscando = false
                }
            }
        }
    }

    LaunchedEffect(Unit) {
        if (estadoBusca.iniciado.value) {
            return@LaunchedEffect
        }
        estadoBusca.iniciado.value = true
        if (estado.fontesCarregadas.isEmpty()) {
            estado.carregandoFontes = true
            AnimeFontes.carregar(context)
            estado.fontesCarregadas = AnimeFontes.fontes
            estado.errosFontes = AnimeFontes.erros
            estado.carregandoFontes = false
        }
        // INKVERSE pacote 98: titulo vindo dos animes
        // da temporada ja entra buscando, depois que
        // as fontes carregam.
        val pendente = estado.termoBuscaGlobalPendente
        if (!pendente.isNullOrBlank()) {
            estado.termoBuscaGlobalPendente = null
            executarBusca(pendente, incluirAdultas)
        }
    }

    // INKVERSE pacote 276: sair pros detalhes nao
    // cancela mais a busca; ela cancela ao voltar
    // de vez (voltar) ou no Cancelar do progresso.

    BackHandler { voltar() }

    val prontas = resultados.count { !it.carregando }
    // INKVERSE pacote 103: o filtro dublado/
    // legendado vale na tela, sem buscar de novo:
    // trocar a escolha mostra e esconde na hora,
    // pelo marcador no titulo e nos generos.
    val resultadosFiltrados = remember(resultados, filtroAudio) {
        if (filtroAudio == FiltroAudioAnime.TODOS) {
            resultados
        } else {
            resultados.map { resultado ->
                val visiveis = resultado.animes.filter { anime ->
                    FiltroAudioAnime.corresponde(
                        filtroAudio,
                        anime.title,
                        anime.genre,
                    )
                }
                resultado.copy(
                    animes = visiveis,
                    ocultosAudio = resultado.animes.size - visiveis.size,
                )
            }
        }
    }
    val comResultado = resultadosFiltrados.count { it.animes.isNotEmpty() }
    // INKVERSE pacote 201: Com resultado esconde grupo
    // pronto sem anime visivel (erro e vazio), igual ao
    // manga; grupo ainda buscando continua aparecendo.
    val resultadosVisiveis = if (somenteComResultado) {
        resultadosFiltrados.filter { it.carregando || it.animes.isNotEmpty() }
    } else {
        resultadosFiltrados
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(top = contentPadding.calculateTopPadding())
            .padding(horizontal = 16.dp),
    ) {
        // INKVERSE pacote 276: topo igual ao da
        // busca de manga, reusando a mesma barra
        // de pesquisa dele (print dele).
        SearchToolbar(
            searchQuery = busca,
            onChangeSearchQuery = { busca = it.orEmpty() },
            onSearch = { executarBusca(it, incluirAdultas) },
            onClickCloseSearch = { voltar() },
            navigateUp = { voltar() },
        )
        if (buscando && resultados.isNotEmpty()) {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier.padding(top = 4.dp),
            ) {
                LinearProgressIndicator(
                    progress = {
                        prontas / resultados.size.toFloat()
                    },
                    modifier = Modifier.weight(1f),
                )
                Spacer(Modifier.width(8.dp))
                Text(
                    text = prontas.toString() + " / " +
                        resultados.size.toString(),
                    style = MaterialTheme.typography.bodySmall,
                    color =
                    MaterialTheme.colorScheme.onSurfaceVariant,
                )
                TextButton(
                    onClick = {
                        geracao++
                        tarefa?.cancel()
                        buscando = false
                        resultados = resultados.map {
                            if (it.carregando) {
                                it.copy(
                                    carregando = false,
                                    erro = "Busca cancelada.",
                                )
                            } else {
                                it
                            }
                        }
                    },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            }
        }
        Row(
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            modifier = Modifier.padding(top = 4.dp),
        ) {
            FilterChip(
                selected = somenteFixadas,
                onClick = {
                    somenteFixadas = true
                    BuscaAnimePreferencias
                        .definirSomenteFixadas(context, true)
                    if (termoBuscado.isNotBlank()) {
                        executarBusca(termoBuscado, incluirAdultas)
                    }
                },
                label = { Text(stringResource(MR.strings.pinned_sources)) },
                leadingIcon = {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Keep,
                        contentDescription = null,
                        modifier = Modifier.size(18.dp),
                    )
                },
            )
            FilterChip(
                selected = !somenteFixadas,
                onClick = {
                    somenteFixadas = false
                    BuscaAnimePreferencias
                        .definirSomenteFixadas(context, false)
                    if (termoBuscado.isNotBlank()) {
                        executarBusca(termoBuscado, incluirAdultas)
                    }
                },
                label = { Text(stringResource(MR.strings.all)) },
                leadingIcon = {
                    Icon(
                        imageVector =
                        MaterialSymbols.Rounded.DoneAll,
                        contentDescription = null,
                        modifier = Modifier.size(18.dp),
                    )
                },
            )
            FilterChip(
                selected = somenteComResultado,
                onClick = {
                    somenteComResultado = !somenteComResultado
                    context.appGraph.sourcePreferences
                        .globalSearchFilterState
                        .set(somenteComResultado)
                },
                label = { Text(stringResource(MR.strings.has_results)) },
                leadingIcon = {
                    Icon(
                        imageVector =
                        MaterialSymbols.Rounded.FilterList,
                        contentDescription = null,
                        modifier = Modifier.size(18.dp),
                    )
                },
            )
        }
        HorizontalDivider(modifier = Modifier.padding(top = 4.dp))
        // INKVERSE pacote 228 (Etapa 5): chips de
        // categoria do Play; trocar a categoria
        // refaz a busca so nas fontes compativeis.
        LazyRow(
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            modifier = Modifier.padding(top = 4.dp),
        ) {
            item {
                FilterChip(
                    selected = tipoPlay == null,
                    onClick = {
                        tipoPlay = null
                        if (termoBuscado.isNotBlank()) {
                            executarBusca(
                                termoBuscado,
                                incluirAdultas,
                                null,
                            )
                        }
                    },
                    label = {
                        Text(
                            stringResource(
                                MR.strings.ink_todos,
                            ),
                        )
                    },
                )
            }
            items(
                listOf(
                    WatchContentType.MOVIE,
                    WatchContentType.SERIES,
                    WatchContentType.ANIME,
                    WatchContentType.DRAMA,
                ),
            ) { tipo ->
                FilterChip(
                    selected = tipoPlay == tipo,
                    onClick = {
                        tipoPlay = tipo
                        if (termoBuscado.isNotBlank()) {
                            executarBusca(
                                termoBuscado,
                                incluirAdultas,
                                tipo,
                            )
                        }
                    },
                    label = {
                        Text(rotuloTipoPlay(tipo))
                    },
                )
            }
        }
        Row(
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            modifier = Modifier.padding(top = 4.dp),
        ) {
            listOf(
                MR.strings.ink_todos,
                MR.strings.ink_dublado,
                MR.strings.ink_legendado,
            ).forEachIndexed { indice, rotulo ->
                FilterChip(
                    selected = filtroAudio == indice,
                    onClick = {
                        filtroAudio = indice
                        FiltroAudioAnime.salvar(context, indice)
                    },
                    label = { Text(stringResource(rotulo)) },
                )
            }
        }
        Text(
            text = stringResource(
                MR.strings.ink_filtro_audio_explicacao,
            ),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.padding(top = 4.dp),
        )
        when {
            estado.carregandoFontes &&
                estado.fontesCarregadas.isEmpty() -> {
                Spacer(Modifier.height(16.dp))
                Row(verticalAlignment = Alignment.CenterVertically) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(20.dp),
                    )
                    Spacer(Modifier.width(12.dp))
                    Text(
                        text = stringResource(MR.strings.ink_carregando_fontes_instaladas),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            estado.fontesCarregadas.isEmpty() -> {
                Spacer(Modifier.height(16.dp))
                Text(
                    text = stringResource(MR.strings.ink_nenhuma_fonte_anime_instalada_buscar),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            termoBuscado.isBlank() -> {
                Spacer(Modifier.height(16.dp))
                Text(
                    text = "Digite o nome e toque em Buscar: o " +
                        "INKVERSE procura em " +
                        estado.fontesCarregadas.size.toString() +
                        " fonte(s) instalada(s) ao mesmo tempo e " +
                        "agrupa o resultado por fonte. Fonte " +
                        "oculta pelo filtro de fontes fica de fora.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            resultados.isEmpty() -> {
                Spacer(Modifier.height(16.dp))
                Text(
                    text = stringResource(
                        if (
                            tipoPlay != null &&
                            tipoPlay !=
                            WatchContentType.ANIME
                        ) {
                            MR.strings
                                .ink_play_sem_fonte_categoria
                        } else {
                            MR.strings
                                .ink_nenhuma_fonte_entrou_nesta_busca
                        },
                    ),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            else -> {
                if (!buscando) {
                    Spacer(Modifier.height(4.dp))
                    Text(
                        text = "\"" + termoBuscado +
                            "\": resultado em " +
                            comResultado.toString() + " de " +
                            resultados.size.toString() +
                            " fonte(s)",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                    )
                }
                LazyColumn(
                    state = estadoBusca.lista,
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(
                        bottom = contentPadding
                            .calculateBottomPadding() + 16.dp,
                    ),
                ) {
                    items(
                        resultadosVisiveis,
                        key = { it.fonte.id },
                    ) { resultado ->
                        GrupoBuscaGlobal(
                            resultado = resultado,
                            onAbrirFonte = {
                                if (!modoAnonimoAtivo(context)) {
                                    estado.ultimaFonteId =
                                        resultado.fonte.id
                                }
                                AnimeFontes.registrarUltimaFonte(
                                    context,
                                    resultado.fonte.id,
                                )
                                navigator.push(
                                    AnimeSourceRoute(
                                        resultado.fonte.id,
                                        buscaInicial = termoBuscado,
                                    ),
                                )
                            },
                            onAbrirAnime = { anime ->
                                abrirAnime(resultado.fonte, anime)
                            },
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun GrupoBuscaGlobal(
    resultado: ResultadoBuscaGlobal,
    onAbrirFonte: () -> Unit,
    onAbrirAnime: (SAnime) -> Unit,
) {
    val fonte = resultado.fonte
    // INKVERSE pacote 342: conferidas junto,
    // pra nao piscar igual a fonte aberta.
    val estadoBiblioteca = estadoBibliotecaAnime(
        fonteId = fonte.id,
        animes = resultado.animes,
    )
    val urlsBiblioteca = estadoBiblioteca.naBiblioteca
    // INKVERSE pacote 192: ocultar o que ja esta na
    // biblioteca tambem na busca global, igual ao manga.
    val ocultarNaBiblioteca = ocultarNaBibliotecaAnime()
    // INKVERSE pacote 207: capas personalizadas do
    // grupo numa consulta so, nao uma por capa.
    val capasPersonalizadas = capasPersonalizadasAnime(
        fonteId = fonte.id,
        animes = resultado.animes,
    )
    val animesVisiveis = if (ocultarNaBiblioteca) {
        resultado.animes.filter {
            it.url in estadoBiblioteca.conferidas &&
                it.url !in urlsBiblioteca
        }
    } else {
        resultado.animes
    }
    Column(modifier = Modifier.fillMaxWidth()) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(top = 16.dp, bottom = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = fonte.nome,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    color = MaterialTheme.colorScheme.onSurface,
                )
                Text(
                    text = rotuloIdiomaBusca(fonte.idioma) +
                        " \u2022 " +
                        rotuloTipoPlay(WatchContentType.ANIME) +
                        if (fonte.adulta) " \u2022 18+" else "",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            IconButton(onClick = onAbrirFonte) {
                Icon(
                    imageVector =
                    MaterialSymbols.AutoMirroredRounded
                        .ArrowForward,
                    contentDescription =
                    stringResource(MR.strings.ink_abrir_fonte),
                )
            }
        }
        when {
            resultado.carregando -> {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 12.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(24.dp),
                    )
                }
            }
            resultado.erro != null -> {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier.padding(vertical = 8.dp),
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Error,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.error,
                        modifier = Modifier.size(20.dp),
                    )
                    Spacer(Modifier.width(8.dp))
                    Text(
                        text = resultado.erro,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.error,
                    )
                }
            }
            animesVisiveis.isEmpty() -> {
                Text(
                    text = when {
                        resultado.ocultosAudio > 0 -> stringResource(
                            MR.strings.ink_nada_audio_nesta_fonte,
                        )
                        resultado.animes.isNotEmpty() ->
                            stringResource(
                                MR.strings.ink_todos_ocultos_contagem,
                                resultado.animes.size,
                            )
                        else -> stringResource(
                            MR.strings.ink_nenhum_resultado_nesta_fonte,
                        )
                    },
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            else -> {
                LazyRow(
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    items(
                        animesVisiveis,
                        key = { it.url },
                    ) { anime ->
                        CapaBuscaGlobal(
                            fonteId = fonte.id,
                            capaPersonalizada =
                            capasPersonalizadas[anime.url],
                            anime = anime,
                            naBiblioteca = anime.url in urlsBiblioteca,
                            onClick = { onAbrirAnime(anime) },
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun CapaBuscaGlobal(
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
            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        val capa = capaPersonalizada ?: anime.thumbnail_url
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                // INKVERSE pacote 340: capa com a fonte
                // junto, nao a URL crua.
                model = CapaFonteAnime(
                    fonteId = fonteId,
                    url = capa,
                    naBiblioteca = naBiblioteca &&
                        capaPersonalizada == null,
                ),
                placeholder = ColorPainter(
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
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(72.dp)
                .align(Alignment.BottomCenter)
                .background(degradeTitulo),
        )
        Text(
            text = TraducaoAutomatica.textoTraduzido(anime.title),
            style = MaterialTheme.typography.bodySmall,
            fontWeight = FontWeight.Bold,
            color = Color.White,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(horizontal = 8.dp, vertical = 8.dp),
        )
        if (naBiblioteca) {
            SeloNaBibliotecaAnime(
                modifier = Modifier.align(Alignment.TopStart),
            )
        }
    }
}

private fun rotuloIdiomaBusca(idioma: String): String = when (idioma) {
    "all" -> "Múltiplos"
    "pt-BR", "pt" -> "Português"
    "en" -> "Inglês"
    "es" -> "Espanhol"
    "ja" -> "Japonês"
    "ko" -> "Coreano"
    "zh" -> "Chinês"
    "" -> "Idioma da fonte"
    else -> idioma.uppercase()
}
