package eu.kanade.tachiyomi.ui.browse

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
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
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
import coil3.compose.AsyncImage
import eu.kanade.presentation.components.SearchToolbar
import eu.kanade.tachiyomi.animesource.model.AnimeFilter
import eu.kanade.tachiyomi.animesource.model.AnimeFilterList
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import eu.kanade.tachiyomi.source.Source
import eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco
import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes
import eu.kanade.tachiyomi.ui.browse.anime.FiltroAudioAnime
import eu.kanade.tachiyomi.ui.browse.anime.FonteAnimeCarregada
import eu.kanade.tachiyomi.ui.browse.anime.SeloNaBibliotecaAnime
import eu.kanade.tachiyomi.ui.browse.anime.buscarAnimesAteVisivel
import eu.kanade.tachiyomi.ui.browse.anime.carregarFixadas
import eu.kanade.tachiyomi.ui.browse.anime.chamarFonte
import eu.kanade.tachiyomi.ui.browse.anime.ehSemResultadosFonte
import eu.kanade.tachiyomi.ui.browse.anime.mensagemErroFonte
import eu.kanade.tachiyomi.ui.browse.anime.modoAnonimoAtivo
import eu.kanade.tachiyomi.ui.browse.anime.ocultarNaBibliotecaAnime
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
import kotlinx.coroutines.withTimeoutOrNull
import mihon.app.di.appGraph
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.AnimeSourceRoute
import mihon.core.navigation.BrowseSourceRoute
import mihon.core.navigation.LocalNavigator
import mihon.core.navigation.MangaRoute
import mihon.domain.manga.model.toDomainManga
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.automirroredrounded.ArrowForward
import mihon.icons.materialsymbols.rounded.DoneAll
import mihon.icons.materialsymbols.rounded.Error
import mihon.icons.materialsymbols.rounded.FilterList
import mihon.icons.materialsymbols.rounded.Keep
import tachiyomi.domain.manga.model.Manga
import tachiyomi.domain.manga.model.asMangaCover
import tachiyomi.domain.source.model.legacyLang
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.material.Scaffold
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.source.local.isLocal

// INKVERSE pacote 171 (item 59 do PDF): busca unica
// manga+anime. E a mesma lupa de sempre, ampliada: um
// texto so procura nas fontes instaladas de manga e de
// anime ao mesmo tempo, reaproveitando a busca global de
// manga (fontes habilitadas, fixadas primeiro) e a de
// anime (pacote 163, 18+ lendo Configuracoes -> Navegar,
// ja ativado). Resultado agrupado por fonte com selo
// Manga/Anime, filtro Todos/Mangas/Animes e o filtro
// dublado/legendado do lado anime. Tocar abre a ficha
// certa de cada lado. Buscas em paralelo com limite
// compartilhado e erro por fonte sem derrubar o resto;
// as telas antigas continuam existindo pros caminhos
// especificos (deeplink, biblioteca, migracao).

private const val MIDIA_TODOS = -1
private const val MIDIA_MANGA = 0
private const val MIDIA_ANIME = 1

// No maximo 4 fontes buscando ao mesmo tempo somando os
// dois lados, igual a busca global de anime.
private const val FONTES_AO_MESMO_TEMPO_UNIFICADA = 4

// Teto por fonte na fileira de capas; o resto fica na
// fonte, pelo botao "Abrir fonte" do grupo.
private const val RESULTADOS_POR_FONTE_UNIFICADA = 30

private data class ItemBuscaUnificada(
    val titulo: String,
    val capa: String?,
    val url: String,
    val naBiblioteca: Boolean,
    val manga: Manga? = null,
    val anime: SAnime? = null,
)

private data class ResultadoBuscaUnificada(
    val midia: Int,
    val fonteId: Long,
    val nome: String,
    val idioma: String,
    val adulta: Boolean = false,
    val itens: List<ItemBuscaUnificada> = emptyList(),
    val erro: String? = null,
    val carregando: Boolean = true,
    val ocultosAudio: Int = 0,
)

// INKVERSE pacote 276: estado da busca unica
// fora do composable, segurado pelo ViewModel
// da entrada (padrao do 266): voltar dos
// detalhes mantem busca, filtros, resultados e
// posicao, igual a busca global de anime.
private class BuscaUnificadaEstado(
    termoInicial: String,
    midiaInicial: Int,
    filtroAudioInicial: Int,
    somenteFixadasInicial: Boolean,
    somenteComResultadoInicial: Boolean,
) {
    val busca = mutableStateOf(termoInicial)
    val termoBuscado = mutableStateOf("")
    val midia = mutableIntStateOf(midiaInicial)
    val filtroAudio = mutableIntStateOf(filtroAudioInicial)
    val somenteFixadas = mutableStateOf(somenteFixadasInicial)
    val somenteComResultado =
        mutableStateOf(somenteComResultadoInicial)
    val resultados =
        mutableStateOf<List<ResultadoBuscaUnificada>>(emptyList())
    val buscando = mutableStateOf(false)
    val carregandoFontes = mutableStateOf(true)
    val totalFontes = mutableIntStateOf(0)
    val totalManga = mutableIntStateOf(0)
    val totalAnime = mutableIntStateOf(0)
    val tarefa = mutableStateOf<Job?>(null)
    val geracao = mutableIntStateOf(0)
    val iniciado = mutableStateOf(false)
    val lista = LazyListState()
}

private class BuscaUnificadaEstadoViewModel(
    val estado: BuscaUnificadaEstado,
) : ViewModel()

@Composable
fun BuscaUnificadaScreen(
    termoInicial: String = "",
    midiaInicial: Int = MIDIA_TODOS,
) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    // INKVERSE pacote 276: estado segurado pelo
    // ViewModel da entrada; o escopo e o dele.
    val estadoVm: BuscaUnificadaEstadoViewModel = viewModel(
        factory = viewModelFactory {
            initializer {
                val appContext = context.applicationContext
                BuscaUnificadaEstadoViewModel(
                    BuscaUnificadaEstado(
                        termoInicial = termoInicial,
                        midiaInicial = midiaInicial,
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
    var midia by estadoBusca.midia
    val incluirAdultas = remember {
        BuscaAnimePreferencias.incluirFontes18(context)
    }
    var filtroAudio by estadoBusca.filtroAudio
    var somenteFixadas by estadoBusca.somenteFixadas
    var somenteComResultado by estadoBusca.somenteComResultado
    var resultados by estadoBusca.resultados
    var buscando by estadoBusca.buscando
    var carregandoFontes by estadoBusca.carregandoFontes
    var totalFontes by estadoBusca.totalFontes
    var totalManga by estadoBusca.totalManga
    var totalAnime by estadoBusca.totalAnime
    var tarefa by estadoBusca.tarefa
    var geracao by estadoBusca.geracao

    suspend fun fontesManga(): List<Source> {
        val preferencias = context.appGraph.sourcePreferences
        val idiomas = preferencias.enabledLanguages.get()
        val desativadas = preferencias.disabledSources.get()
        val fixadas = preferencias.pinnedSources.get()
        return context.appGraph.sourceManager.getAll()
            .filter { fonte ->
                (fonte.legacyLang in idiomas || fonte.isLocal()) &&
                    "${fonte.id}" !in desativadas &&
                    (!somenteFixadas || "${fonte.id}" in fixadas)
            }
            .sortedWith(
                compareBy(
                    { "${it.id}" !in fixadas },
                    { "${it.name.lowercase()} (${it.legacyLang})" },
                ),
            )
    }

    fun fontesAnime(): List<FonteAnimeCarregada> {
        val desativadas = context
            .getSharedPreferences(AnimeFontes.PREFS_ANIME, Context.MODE_PRIVATE)
            .getStringSet("fontes_desativadas", emptySet())
            .orEmpty()
        val fixadas = carregarFixadas(context)
        return AnimeFontes.fontes.filter { carregada ->
            "fonte:" + carregada.id !in desativadas &&
                carregada.pacote !in desativadas &&
                (incluirAdultas || !carregada.adulta) &&
                (
                    !somenteFixadas ||
                        "fonte:" + carregada.id in fixadas ||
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
    }

    fun executarBusca(
        textoAlvo: String,
        midiaAlvo: Int = midia,
    ) {
        val texto = textoAlvo.trim()
        if (texto.isBlank()) return
        geracao++
        val minhaGeracao = geracao
        tarefa?.cancel()
        termoBuscado = texto
        tarefa = escopo.launch {
            try {
                // INKVERSE pacote 304: so o lado do
                // chip e consultado e contado. Antes
                // os dois lados buscavam sempre e o
                // chip so escondia grupo na tela, entao
                // pesquisar anime contava centenas de
                // fontes de manga no progresso.
                val mangas = if (midiaAlvo == MIDIA_ANIME) {
                    emptyList()
                } else {
                    fontesManga()
                }
                val animes = if (midiaAlvo == MIDIA_MANGA) {
                    emptyList()
                } else {
                    fontesAnime()
                }
                val iniciais = mangas.map { fonte ->
                    ResultadoBuscaUnificada(
                        midia = MIDIA_MANGA,
                        fonteId = fonte.id,
                        nome = fonte.name,
                        idioma = fonte.legacyLang,
                    )
                } + animes.map { carregada ->
                    ResultadoBuscaUnificada(
                        midia = MIDIA_ANIME,
                        fonteId = carregada.id,
                        nome = carregada.nome,
                        idioma = carregada.idioma,
                        adulta = carregada.adulta,
                    )
                }
                resultados = iniciais
                buscando = iniciais.isNotEmpty()
                if (iniciais.isEmpty()) return@launch

                fun publicar(resultado: ResultadoBuscaUnificada) {
                    if (minhaGeracao != geracao) return
                    resultados = resultados.map { atual ->
                        if (atual.midia == resultado.midia &&
                            atual.fonteId == resultado.fonteId
                        ) {
                            resultado
                        } else {
                            atual
                        }
                    }
                }

                val permissoes = Semaphore(FONTES_AO_MESMO_TEMPO_UNIFICADA)
                coroutineScope {
                    val buscasManga = mangas.map { fonte ->
                        async {
                            permissoes.withPermit {
                                publicar(buscarNaFonteManga(context, fonte, texto))
                            }
                        }
                    }
                    val buscasAnime = animes.map { carregada ->
                        async {
                            permissoes.withPermit {
                                publicar(buscarNaFonteAnime(context, carregada, texto))
                            }
                        }
                    }
                    (buscasManga + buscasAnime).awaitAll()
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
        if (AnimeFontes.fontes.isEmpty()) {
            AnimeFontes.carregar(context)
        }
        totalManga = fontesManga().size
        totalAnime = fontesAnime().size
        totalFontes = when (midia) {
            MIDIA_MANGA -> totalManga
            MIDIA_ANIME -> totalAnime
            else -> totalManga + totalAnime
        }
        carregandoFontes = false
        if (termoInicial.isNotBlank()) {
            executarBusca(termoInicial)
        }
    }

    // INKVERSE pacote 276: sair pros detalhes nao
    // cancela a busca; cancela ao voltar de vez
    // ou no Cancelar do progresso.

    BackHandler {
        tarefa?.cancel()
        navigator.pop()
    }

    val resultadosFiltrados = remember(resultados, midia, filtroAudio) {
        resultados
            .filter { midia == MIDIA_TODOS || it.midia == midia }
            .map { resultado ->
                if (resultado.midia != MIDIA_ANIME ||
                    filtroAudio == FiltroAudioAnime.TODOS
                ) {
                    resultado
                } else {
                    val visiveis = resultado.itens.filter { item ->
                        FiltroAudioAnime.corresponde(
                            filtroAudio,
                            item.titulo,
                            item.anime?.genre,
                        )
                    }
                    resultado.copy(
                        itens = visiveis,
                        ocultosAudio = resultado.itens.size - visiveis.size,
                    )
                }
            }
    }
    val prontas = resultados.count { !it.carregando }
    val comResultado = resultadosFiltrados.count { it.itens.isNotEmpty() }
    // INKVERSE pacote 201: Com resultado esconde grupo
    // pronto sem item visivel, igual ao manga; grupo
    // ainda buscando continua aparecendo.
    val resultadosVisiveis = if (somenteComResultado) {
        resultadosFiltrados.filter { it.carregando || it.itens.isNotEmpty() }
    } else {
        resultadosFiltrados
    }

    Scaffold { contentPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(top = contentPadding.calculateTopPadding())
                .padding(horizontal = 16.dp),
        ) {
            // INKVERSE pacote 276: topo igual ao
            // da busca de manga (print dele).
            SearchToolbar(
                searchQuery = busca,
                onChangeSearchQuery = { busca = it.orEmpty() },
                onSearch = { executarBusca(it) },
                onClickCloseSearch = {
                    tarefa?.cancel()
                    navigator.pop()
                },
                navigateUp = {
                    tarefa?.cancel()
                    navigator.pop()
                },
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
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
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
                        Text(
                            stringResource(MR.strings.ink_cancelar),
                        )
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
                            executarBusca(termoBuscado)
                        }
                    },
                    label = {
                        Text(
                            stringResource(
                                MR.strings.pinned_sources,
                            ),
                        )
                    },
                    leadingIcon = {
                        Icon(
                            imageVector =
                            MaterialSymbols.Rounded.Keep,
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
                            executarBusca(termoBuscado)
                        }
                    },
                    label = {
                        Text(stringResource(MR.strings.all))
                    },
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
                        somenteComResultado =
                            !somenteComResultado
                        context.appGraph.sourcePreferences
                            .globalSearchFilterState
                            .set(somenteComResultado)
                    },
                    label = {
                        Text(
                            stringResource(
                                MR.strings.has_results,
                            ),
                        )
                    },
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
            HorizontalDivider(
                modifier = Modifier.padding(top = 4.dp),
            )
            Row(
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                modifier = Modifier.padding(top = 4.dp),
            ) {
                listOf(
                    MIDIA_TODOS to MR.strings.ink_todos,
                    MIDIA_MANGA to MR.strings.ink_mangas,
                    MIDIA_ANIME to MR.strings.ink_animes,
                ).forEach { (valor, rotulo) ->
                    FilterChip(
                        selected = midia == valor,
                        onClick = {
                            midia = valor
                            totalFontes = when (valor) {
                                MIDIA_MANGA -> totalManga
                                MIDIA_ANIME -> totalAnime
                                else -> totalManga + totalAnime
                            }
                            if (termoBuscado.isNotBlank()) {
                                executarBusca(
                                    termoBuscado,
                                    valor,
                                )
                            }
                        },
                        label = {
                            Text(stringResource(rotulo))
                        },
                    )
                }
            }
            if (midia != MIDIA_MANGA) {
                Row(
                    horizontalArrangement =
                    Arrangement.spacedBy(8.dp),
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
                                FiltroAudioAnime
                                    .salvar(context, indice)
                            },
                            label = {
                                Text(stringResource(rotulo))
                            },
                        )
                    }
                }
                Text(
                    text = stringResource(
                        MR.strings.ink_filtro_audio_explicacao,
                    ),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme
                        .onSurfaceVariant,
                    modifier = Modifier.padding(top = 4.dp),
                )
            }
            when {
                carregandoFontes -> {
                    Spacer(Modifier.height(16.dp))
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        CircularProgressIndicator(
                            modifier = Modifier.size(20.dp),
                        )
                        Spacer(Modifier.width(12.dp))
                        Text(
                            text = stringResource(
                                MR.strings.ink_carregando_fontes_instaladas,
                            ),
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
                totalFontes == 0 -> {
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_nenhuma_fonte_instalada_buscar,
                        ),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                termoBuscado.isBlank() -> {
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = "Digite o nome e toque em Buscar: o " +
                            "INKVERSE procura em " +
                            totalFontes.toString() +
                            " fonte(s) de mangá e anime ao mesmo " +
                            "tempo e agrupa o resultado por fonte, " +
                            "com selo Mangá ou Anime. Fonte oculta " +
                            "pelo filtro de fontes fica de fora.",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                resultados.isEmpty() -> {
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_nenhuma_fonte_entrou_nesta_busca,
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
                                comResultado.toString() +
                                " de " +
                                resultadosFiltrados.size
                                    .toString() + " fonte(s)",
                            style = MaterialTheme.typography
                                .bodySmall,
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
                            key = { it.midia.toString() + ":" + it.fonteId },
                        ) { resultado ->
                            GrupoBuscaUnificada(
                                resultado = resultado,
                                onAbrirFonte = {
                                    if (resultado.midia == MIDIA_MANGA) {
                                        navigator.push(
                                            BrowseSourceRoute(
                                                resultado.fonteId,
                                                termoBuscado,
                                            ),
                                        )
                                    } else {
                                        if (!modoAnonimoAtivo(context)) {
                                            AnimeFontes.registrarUltimaFonte(
                                                context,
                                                resultado.fonteId,
                                            )
                                        }
                                        navigator.push(
                                            AnimeSourceRoute(
                                                resultado.fonteId,
                                                buscaInicial = termoBuscado,
                                            ),
                                        )
                                    }
                                },
                                onAbrirItem = { item ->
                                    val manga = item.manga
                                    val anime = item.anime
                                    if (manga != null) {
                                        navigator.push(
                                            MangaRoute(manga.id, true),
                                        )
                                    } else if (anime != null) {
                                        AnimeFontes.lembrarAnime(
                                            resultado.fonteId,
                                            anime,
                                        )
                                        navigator.push(
                                            AnimeDetailsRoute(
                                                resultado.fonteId,
                                                anime.url,
                                            ),
                                        )
                                    }
                                },
                            )
                        }
                    }
                }
            }
        }
    }
}

private suspend fun buscarNaFonteManga(
    context: Context,
    fonte: Source,
    texto: String,
): ResultadoBuscaUnificada {
    val base = ResultadoBuscaUnificada(
        midia = MIDIA_MANGA,
        fonteId = fonte.id,
        nome = fonte.name,
        idioma = fonte.legacyLang,
    )
    return try {
        // INKVERSE pacote 265: com ocultar ligado,
        // pagina toda ja salva carrega a proxima
        // sozinha ate achar titulo de fora ou a
        // fonte acabar, igual ao anime (318).
        val ocultar = context.appGraph.sourcePreferences
            .hideInLibraryItems.get()
        val filtros = withContext(Dispatchers.IO) {
            fonte.getFilterList()
        }
        val acumuladas = mutableListOf<Manga>()
        var paginaAlvo = 1
        var temProxima = true
        while (temProxima) {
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
            val novosLocais = locais.filter { it.url !in urlsVistas }
            acumuladas += novosLocais
            // INKVERSE pacote 269: pagina repetida ou
            // vazia com hasNextPage verdadeiro para o
            // laco, igual ao lado anime.
            temProxima = pagina.hasNextPage && novosLocais.isNotEmpty()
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
                .let { lista ->
                    if (ocultar &&
                        lista.none { it.favoriteAt == null }
                    ) {
                        lista
                    } else {
                        lista.take(RESULTADOS_POR_FONTE_UNIFICADA)
                    }
                }
                .map { manga ->
                    ItemBuscaUnificada(
                        titulo = manga.title,
                        capa = manga.thumbnailUrl,
                        url = manga.url,
                        naBiblioteca = manga.favoriteAt != null,
                        manga = manga,
                    )
                },
            carregando = false,
        )
    } catch (e: CancellationException) {
        throw e
    } catch (e: Throwable) {
        base.copy(
            // INKVERSE pacote 276: mesma mensagem
            // em portugues do lado anime, sem o
            // erro tecnico cru em ingles na tela.
            // INKVERSE pacote 297: sem resultados
            // e vazio, nao erro.
            erro = if (ehSemResultadosFonte(e)) {
                null
            } else {
                mensagemErroFonte(e).substringBefore("\n")
            },
            carregando = false,
        )
    }
}

private suspend fun buscarNaFonteAnime(
    context: Context,
    carregada: FonteAnimeCarregada,
    texto: String,
): ResultadoBuscaUnificada {
    val base = ResultadoBuscaUnificada(
        midia = MIDIA_ANIME,
        fonteId = carregada.id,
        nome = carregada.nome,
        idioma = carregada.idioma,
        adulta = carregada.adulta,
    )
    return try {
        val filtros = try {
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
        val naBiblioteca = try {
            AnimeBanco.urlsNaBiblioteca(
                context,
                carregada.id,
                animes.map { it.url },
            )
        } catch (e: CancellationException) {
            throw e
        } catch (e: Throwable) {
            emptySet()
        }
        base.copy(
            itens = animes.map { anime ->
                ItemBuscaUnificada(
                    titulo = anime.title,
                    capa = anime.thumbnail_url,
                    url = anime.url,
                    naBiblioteca = anime.url in naBiblioteca,
                    anime = anime,
                )
            },
            carregando = false,
        )
    } catch (e: CancellationException) {
        throw e
    } catch (e: Throwable) {
        base.copy(
            erro = mensagemErroFonte(e).substringBefore("\n"),
            carregando = false,
        )
    }
}

@Composable
private fun GrupoBuscaUnificada(
    resultado: ResultadoBuscaUnificada,
    onAbrirFonte: () -> Unit,
    onAbrirItem: (ItemBuscaUnificada) -> Unit,
) {
    // INKVERSE pacote 192: a opcao de ocultar o que ja
    // esta na biblioteca vale tambem aqui, nos dois lados
    // do grupo (o selo ja vinha calculado na busca).
    val ocultarNaBiblioteca = ocultarNaBibliotecaAnime()
    val itensVisiveis = if (ocultarNaBiblioteca) {
        resultado.itens.filter { !it.naBiblioteca }
    } else {
        resultado.itens
    }
    Column(modifier = Modifier.fillMaxWidth()) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(top = 16.dp, bottom = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(modifier = Modifier.weight(1f)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        text = resultado.nome,
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.SemiBold,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        color = MaterialTheme.colorScheme.onSurface,
                        modifier = Modifier.weight(1f, fill = false),
                    )
                    Spacer(Modifier.width(8.dp))
                    SeloMidiaBuscaUnificada(resultado.midia)
                }
                Text(
                    text = rotuloIdiomaBuscaUnificada(resultado.idioma) +
                        if (resultado.adulta) " \u2022 18+" else "",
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
            itensVisiveis.isEmpty() -> {
                Text(
                    text = when {
                        resultado.ocultosAudio > 0 -> stringResource(
                            MR.strings.ink_nada_audio_nesta_fonte,
                        )
                        resultado.itens.isNotEmpty() ->
                            stringResource(
                                MR.strings.ink_todos_ocultos_contagem,
                                resultado.itens.size,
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
                        itensVisiveis,
                        key = { it.url },
                    ) { item ->
                        CapaBuscaUnificada(
                            midia = resultado.midia,
                            fonteId = resultado.fonteId,
                            item = item,
                            onClick = { onAbrirItem(item) },
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun SeloMidiaBuscaUnificada(midia: Int) {
    Surface(
        shape = RoundedCornerShape(50),
        color = if (midia == MIDIA_ANIME) {
            MaterialTheme.colorScheme.primaryContainer
        } else {
            MaterialTheme.colorScheme.secondaryContainer
        },
    ) {
        Text(
            text = stringResource(
                if (midia == MIDIA_ANIME) {
                    MR.strings.ink_anime
                } else {
                    MR.strings.ink_manga
                },
            ),
            style = MaterialTheme.typography.labelSmall,
            fontWeight = FontWeight.Bold,
            color = if (midia == MIDIA_ANIME) {
                MaterialTheme.colorScheme.onPrimaryContainer
            } else {
                MaterialTheme.colorScheme.onSecondaryContainer
            },
            modifier = Modifier.padding(horizontal = 8.dp, vertical = 2.dp),
        )
    }
}

@Composable
private fun CapaBuscaUnificada(
    midia: Int,
    fonteId: Long,
    item: ItemBuscaUnificada,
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
            .width(96.dp)
            .aspectRatio(0.68f)
            .clip(RoundedCornerShape(14.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        if (!item.capa.isNullOrBlank()) {
            AsyncImage(
                // INKVERSE pacote 340: capa com a fonte
                // junto dos dois lados, nao a URL crua.
                model = if (midia == MIDIA_ANIME) {
                    CapaFonteAnime(
                        fonteId = fonteId,
                        url = item.capa,
                        naBiblioteca = item.naBiblioteca,
                    )
                } else {
                    item.manga?.asMangaCover() ?: item.capa
                },
                placeholder = ColorPainter(
                    MaterialTheme.colorScheme.surfaceVariant,
                ),
                error = ColorPainter(
                    MaterialTheme.colorScheme.surfaceVariant,
                ),
                contentDescription = item.titulo,
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .fillMaxSize()
                    .alpha(if (item.naBiblioteca) 0.34f else 1f),
            )
        } else {
            Text(
                text = item.titulo.take(1).uppercase(),
                style = MaterialTheme.typography.headlineLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(64.dp)
                .align(Alignment.BottomCenter)
                .background(degradeTitulo),
        )
        Text(
            text = TraducaoAutomatica.textoTraduzido(item.titulo),
            style = MaterialTheme.typography.bodySmall,
            fontWeight = FontWeight.Bold,
            color = Color.White,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(horizontal = 8.dp, vertical = 8.dp),
        )
        Box(
            modifier = Modifier
                .align(Alignment.TopEnd)
                .padding(6.dp),
        ) {
            SeloMidiaBuscaUnificada(midia)
        }
        if (item.naBiblioteca && midia == MIDIA_ANIME) {
            SeloNaBibliotecaAnime(
                modifier = Modifier.align(Alignment.TopStart),
            )
        }
    }
}

private fun rotuloIdiomaBuscaUnificada(idioma: String): String =
    when (idioma) {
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
