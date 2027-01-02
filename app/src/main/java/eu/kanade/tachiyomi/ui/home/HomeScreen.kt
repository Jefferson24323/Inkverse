package eu.kanade.tachiyomi.ui.home

import android.os.SystemClock
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.graphics.res.animatedVectorResource
import androidx.compose.animation.graphics.res.rememberAnimatedVectorPainter
import androidx.compose.animation.graphics.vector.AnimatedImageVector
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Badge
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.adaptive.navigationsuite.NavigationSuiteDefaults
import androidx.compose.material3.adaptive.navigationsuite.NavigationSuiteItem
import androidx.compose.material3.adaptive.navigationsuite.NavigationSuiteScaffold
import androidx.compose.material3.adaptive.navigationsuite.NavigationSuiteType
import androidx.compose.material3.adaptive.navigationsuite.rememberNavigationSuiteScaffoldState
import androidx.compose.material3.surfaceColorAtElevation
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveableStateHolder
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameNanos
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.util.fastForEach
import androidx.navigation3.runtime.NavEntryDecorator
import androidx.navigation3.runtime.NavKey
import androidx.navigation3.runtime.entryProvider
import androidx.navigation3.runtime.result.LocalResultEventBus
import androidx.navigation3.runtime.result.ResultEffect
import app.inkverse.feature.home.navigation.InkverseDestination
import app.inkverse.feature.home.navigation.InkverseSection
import eu.kanade.domain.ui.MenuConfig
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.domain.ui.model.EstiloContainer
import eu.kanade.domain.ui.model.analisarEstilosContainer
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.LocalEstiloContainerAba
import eu.kanade.presentation.theme.barraFlutuante
import eu.kanade.presentation.util.rememberAnimatedVectorPainter
import eu.kanade.tachiyomi.R
import eu.kanade.tachiyomi.data.library.MedicoesDesempenho
import eu.kanade.tachiyomi.ui.browse.BrowseShowExtensionsEvent
import eu.kanade.tachiyomi.ui.browse.BrowseTab
import eu.kanade.tachiyomi.ui.browse.anime.AtualizacoesComAnimes
import eu.kanade.tachiyomi.ui.browse.anime.BibliotecaComAnimes
import eu.kanade.tachiyomi.ui.browse.anime.HistoricoComAnimes
import eu.kanade.tachiyomi.ui.browse.anime.MostrarAnimesBibliotecaEvent
import eu.kanade.tachiyomi.ui.browse.anime.SeloAtualizacoesAnime
import eu.kanade.tachiyomi.ui.browse.anime.SeloExtensoesAnime
import eu.kanade.tachiyomi.ui.inicio.InicioTab
import eu.kanade.tachiyomi.ui.inicio.MiniContinuarFlutuante
import eu.kanade.tachiyomi.ui.library.LibrarySearchEvent
import eu.kanade.tachiyomi.ui.more.MoreTab
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.flow.combine
import kotlinx.serialization.Serializable
import mihon.app.di.appGraph
import mihon.core.navigation.AnimeDownloadsRoute
import mihon.core.navigation.BuscaUnificadaRoute
import mihon.core.navigation.DownloadQueueRoute
import mihon.core.navigation.LocalNavigator
import mihon.core.navigation.MangaRoute
import mihon.core.navigation.Navigator
import mihon.core.navigation.NavigatorDisplay
import mihon.core.navigation.predictiveBackPop
import mihon.core.navigation.rememberNavigator
import mihon.core.navigation.rememberPredictiveBackNavEntryDecorator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Bookmark
import mihon.icons.materialsymbols.rounded.Explore
import mihon.icons.materialsymbols.rounded.Favorite
import mihon.icons.materialsymbols.rounded.Newspaper
import mihon.icons.materialsymbols.rounded.Person
import mihon.icons.materialsymbols.rounded.Schedule
import mihon.icons.materialsymbols.roundedfilled.ViewModule
import mihon.presentation.core.util.isTabletUi
import soup.compose.material.motion.animation.materialFadeThroughIn
import soup.compose.material.motion.animation.materialFadeThroughOut
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.pluralStringResource
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.util.collectAsState

@Serializable
sealed interface TopLevelRoute : NavKey {

    val reselectEventKey: String
        get() = "TabReselectEvent:$this"

    @Composable
    fun options(isSelected: Boolean): TabOptions

    @Serializable
    data object Inicio : TopLevelRoute {
        @Composable
        override fun options(isSelected: Boolean): TabOptions {
            return TabOptions(
                title = "Início",
                icon = painterResource(R.drawable.ic_inicio),
            )
        }
    }

    @Serializable
    data object Library : TopLevelRoute {
        @Composable
        override fun options(isSelected: Boolean): TabOptions {
            val image = AnimatedImageVector.animatedVectorResource(R.drawable.animated_library)
            return TabOptions(
                title = stringResource(MR.strings.label_library),
                icon = rememberAnimatedVectorPainter(image, isSelected),
            )
        }
    }

    @Serializable
    data object Updates : TopLevelRoute {
        @Composable
        override fun options(isSelected: Boolean): TabOptions {
            val image = AnimatedImageVector.animatedVectorResource(R.drawable.animated_updates)
            return TabOptions(
                title = stringResource(MR.strings.label_recent_updates),
                icon = rememberAnimatedVectorPainter(image, isSelected),
            )
        }
    }

    @Serializable
    data object History : TopLevelRoute {
        @Composable
        override fun options(isSelected: Boolean): TabOptions {
            val image = AnimatedImageVector.animatedVectorResource(R.drawable.animated_history)
            return TabOptions(
                title = stringResource(MR.strings.label_recent_manga),
                icon = rememberAnimatedVectorPainter(image, isSelected),
            )
        }
    }

    @Serializable
    data object Browse : TopLevelRoute {
        @Composable
        override fun options(isSelected: Boolean): TabOptions {
            val enter = AnimatedImageVector.animatedVectorResource(R.drawable.animated_browse_enter)
            val exit = AnimatedImageVector.animatedVectorResource(R.drawable.animated_browse_exit)
            return TabOptions(
                title = stringResource(MR.strings.browse),
                icon = rememberAnimatedVectorPainter(enter, exit, isSelected),
            )
        }
    }

    @Serializable
    data object More : TopLevelRoute {
        @Composable
        override fun options(isSelected: Boolean): TabOptions {
            val enter = AnimatedImageVector.animatedVectorResource(R.drawable.animated_more_enter)
            val exit = AnimatedImageVector.animatedVectorResource(R.drawable.animated_more_exit)
            return TabOptions(
                title = stringResource(MR.strings.label_more),
                icon = rememberAnimatedVectorPainter(enter, exit, isSelected),
            )
        }
    }
}

// INKVERSE pacote 366: primeira abertura da
// aba na sessao, da composicao ate o
// primeiro quadro desenhado.
@Composable
private fun MedirAberturaAba366(chave: String) {
    val context = LocalContext.current
    val inicio = remember {
        SystemClock.elapsedRealtime()
    }
    LaunchedEffect(chave) {
        withFrameNanos { }
        MedicoesDesempenho.registrar(
            context,
            chave,
            SystemClock.elapsedRealtime() - inicio,
        )
    }
}

@Composable
fun HomeScreen() {
    val tabNavigator = rememberNavigator(TopLevelRoute.Inicio)
    val layout = LocalAppLayout.current
    val navigator = LocalNavigator.current
    val resultEventBus = LocalResultEventBus.current
    val tabletUi = isTabletUi()
    val navigationSuiteType = if (tabletUi) {
        NavigationSuiteType.NavigationRail
    } else {
        NavigationSuiteType.None
    }
    val navigationSuiteState = rememberNavigationSuiteScaffoldState()

    // INKVERSE pacote 236 (Etapa 7, documento do
    // menu): menu inferior personalizavel no layout
    // principal; vazio = padrao dos prints.
    val context = LocalContext.current
    val uiPreferences = remember {
        context.appGraph.uiPreferences
    }
    val menuOrdemSalva by uiPreferences.bottomMenuOrder
        .collectAsState()
    val menuOcultosSalvos by uiPreferences
        .bottomMenuHidden.collectAsState()
    // INKVERSE pacote 351: estilo de container
    // por aba e vidro fosco nas barras, igual
    // ao AniZen. Padrao e desligado nao mudam
    // o visual de antes.
    val estilosContainerSalvos by uiPreferences
        .estiloContainerAbas.collectAsState()
    val estilosContainer = analisarEstilosContainer(
        estilosContainerSalvos,
    )
    val vidroFosco by uiPreferences.vidroFoscoBarra
        .collectAsState()
    val abas = abasDoLayout(
        layout,
        menuOrdemSalva,
        menuOcultosSalvos,
    )

    var barraFlutuanteVisivel by remember { mutableStateOf(true) }
    LaunchedEffect(navigationSuiteState, tabletUi) {
        if (tabletUi) navigationSuiteState.show()
    }

    ResultEffect<ShowBottomNavEvent> {
        barraFlutuanteVisivel = it.visible
        if (tabletUi || it.visible) {
            navigationSuiteState.show()
        } else {
            navigationSuiteState.hide()
        }
    }

    NavigationSuiteScaffold(
        navigationSuiteType = navigationSuiteType,
        state = navigationSuiteState,
        navigationSuiteColors = NavigationSuiteDefaults.colors(
            navigationBarContainerColor = MaterialTheme.colorScheme.surfaceContainer,
            navigationBarContentColor = MaterialTheme.colorScheme.onSurfaceVariant,
            navigationRailContainerColor = if (vidroFosco) {
                MaterialTheme.colorScheme
                    .surfaceColorAtElevation(3.dp)
                    .copy(alpha = 0.72f)
            } else {
                MaterialTheme.colorScheme
                    .surfaceColorAtElevation(3.dp)
            },
        ),
        navigationItemVerticalArrangement = Arrangement.Center,
        navigationItems = {
            abas.fastForEach {
                NavigationSuiteItem(it, tabNavigator, navigationSuiteType, abas)
            }
        },
    ) {
        Box(modifier = Modifier.fillMaxSize()) {
            val tabStateHolder = rememberSaveableStateHolder()
            val respiroBarra = when {
                tabletUi -> 0.dp
                layout.barraFlutuante -> 92.dp
                else -> 72.dp
            }
            Box(modifier = Modifier.padding(bottom = respiroBarra)) {
                NavigatorDisplay(
                    navigator = tabNavigator,
                    entryDecorators = listOf(
                        remember(tabStateHolder) {
                            NavEntryDecorator { entry ->
                                tabStateHolder.SaveableStateProvider(entry.contentKey) { entry.Content() }
                            }
                        },
                        rememberPredictiveBackNavEntryDecorator(tabNavigator),
                    ),
                    transitionSpec = { spec },
                    popTransitionSpec = { spec },
                    predictivePopTransitionSpec = { predictiveBackPop() },
                    entryProvider = entryProvider {
                        entry<TopLevelRoute.Inicio> {
                            AbaComContainer(
                                estilo = estilosContainer["inicio"]
                                    ?: EstiloContainer.PADRAO,
                            ) {
                                MedirAberturaAba366(
                                    MedicoesDesempenho.TELA_INICIO,
                                )
                                InicioTab()
                            }
                        }

                        entry<TopLevelRoute.Library> {
                            AbaComContainer(
                                estilo = estilosContainer["biblioteca"]
                                    ?: EstiloContainer.PADRAO,
                            ) {
                                MedirAberturaAba366(
                                    MedicoesDesempenho.TELA_BIBLIOTECA,
                                )
                                BibliotecaComAnimes()
                            }
                        }

                        entry<TopLevelRoute.Updates> {
                            AbaComContainer(
                                estilo = estilosContainer["atualizacoes"]
                                    ?: EstiloContainer.PADRAO,
                            ) {
                                MedirAberturaAba366(
                                    MedicoesDesempenho.TELA_ATUALIZACOES,
                                )
                                AtualizacoesComAnimes()
                            }
                        }

                        entry<TopLevelRoute.History> {
                            AbaComContainer(
                                estilo = estilosContainer["historico"]
                                    ?: EstiloContainer.PADRAO,
                            ) {
                                MedirAberturaAba366(
                                    MedicoesDesempenho.TELA_HISTORICO,
                                )
                                HistoricoComAnimes()
                            }
                        }

                        entry<TopLevelRoute.Browse> {
                            AbaComContainer(
                                estilo = estilosContainer["navegar"]
                                    ?: EstiloContainer.PADRAO,
                            ) {
                                MedirAberturaAba366(
                                    MedicoesDesempenho.TELA_NAVEGAR,
                                )
                                BrowseTab()
                            }
                        }

                        entry<TopLevelRoute.More> {
                            AbaComContainer(
                                estilo = estilosContainer["mais"]
                                    ?: EstiloContainer.PADRAO,
                            ) {
                                MedirAberturaAba366(
                                    MedicoesDesempenho.TELA_MAIS,
                                )
                                MoreTab()
                            }
                        }
                    },
                )
            }

            if (!tabletUi) {
                AnimatedVisibility(
                    visible = barraFlutuanteVisivel,
                    modifier = Modifier.align(Alignment.BottomCenter),
                    enter = slideInVertically { it } + fadeIn(),
                    exit = slideOutVertically { it } + fadeOut(),
                ) {
                    BarraFlutuanteInkverse(
                        tabNavigator = tabNavigator,
                        abas = abas,
                        vidroFosco = vidroFosco,
                    )
                }
                if (layout == AppLayout.KOTOTORO &&
                    barraFlutuanteVisivel
                ) {
                    Box(
                        modifier = Modifier
                            .align(Alignment.BottomCenter)
                            .padding(
                                start = 16.dp,
                                end = 16.dp,
                                bottom = 100.dp,
                            ),
                    ) {
                        MiniContinuarFlutuante()
                    }
                }
            }
        }
    }

    ResultEffect<TabEvent> {
        val route = when (it) {
            // INKVERSE pacote 215: Inicio resolve pelo
            // adaptador da secao HOME, sem mudar a rota.
            TabEvent.Inicio -> InkverseDestination(
                section = InkverseSection.HOME,
                key = "home",
            ).toTopLevelRoute() ?: TopLevelRoute.Inicio
            is TabEvent.Library -> {
                if (it.query != null) resultEventBus.sendResult(LibrarySearchEvent(it.query))
                if (it.anime) resultEventBus.sendResult(MostrarAnimesBibliotecaEvent)
                // INKVERSE pacotes 221/224: Biblioteca resolve
                // pelo adaptador (READ, ou WATCH quando o pedido
                // e a Biblioteca de Animes), sem mudar a rota.
                InkverseDestination(
                    section = if (it.anime) {
                        InkverseSection.WATCH
                    } else {
                        InkverseSection.READ
                    },
                    key = "library",
                ).toTopLevelRoute() ?: TopLevelRoute.Library
            }
            // INKVERSE pacote 222: Atualizacoes resolve pelo
            // adaptador da secao DISCOVER, sem mudar a rota.
            TabEvent.Updates -> InkverseDestination(
                section = InkverseSection.DISCOVER,
                key = "updates",
            ).toTopLevelRoute() ?: TopLevelRoute.Updates
            // INKVERSE pacote 221: Historico resolve pelo
            // adaptador da secao READ, sem mudar a rota.
            TabEvent.History -> InkverseDestination(
                section = InkverseSection.READ,
                key = "history",
            ).toTopLevelRoute() ?: TopLevelRoute.History
            is TabEvent.Browse -> {
                if (it.toExtensions) resultEventBus.sendResult(BrowseShowExtensionsEvent)
                // INKVERSE pacote 222: Navegar resolve pelo
                // adaptador da secao DISCOVER, sem mudar a rota.
                InkverseDestination(
                    section = InkverseSection.DISCOVER,
                    key = "browse",
                ).toTopLevelRoute() ?: TopLevelRoute.Browse
            }
            // INKVERSE pacote 223: Mais resolve pelo
            // adaptador da secao PROFILE, sem mudar a rota.
            is TabEvent.More -> InkverseDestination(
                section = InkverseSection.PROFILE,
                key = "more",
            ).toTopLevelRoute() ?: TopLevelRoute.More
            TabEvent.AnimeDownloads -> TopLevelRoute.Inicio
            // INKVERSE pacote 163: a busca global de anime e tela
            // propria; abre direto nela, sem trocar de aba nem
            // empilhar outra lupa no Navegar.
            TabEvent.AnimeSearch -> {
                navigator.push(BuscaUnificadaRoute(midia = 1))
                tabNavigator.current
            }
            is TabEvent.AnimeSearchQuery -> {
                navigator.push(BuscaUnificadaRoute(it.titulo, 1))
                tabNavigator.current
            }
        }
        tabNavigator.replaceAll(route)

        if (it is TabEvent.Library && it.mangaIdToOpen != null) {
            navigator.push(MangaRoute(it.mangaIdToOpen))
        }
        if (it is TabEvent.More && it.toDownloads) {
            navigator.push(DownloadQueueRoute)
        }
        if (it is TabEvent.AnimeDownloads) {
            navigator.push(AnimeDownloadsRoute)
        }
    }
}

@Composable
private fun NavigationSuiteItem(
    tab: TopLevelRoute,
    tabNavigator: Navigator,
    navigationSuiteType: NavigationSuiteType,
    abas: List<TopLevelRoute>,
) {
    val resultEventBus = LocalResultEventBus.current
    val selected = tabNavigator.current == tab
    val options = tab.options(selected)

    NavigationSuiteItem(
        navigationSuiteType = navigationSuiteType,
        selected = selected,
        onClick = {
            if (!selected) {
                tabNavigator.replaceAll(tab)
            } else {
                resultEventBus.sendResult(
                    resultKey = tab.reselectEventKey,
                    result = Unit,
                )
            }
        },
        icon = {
            Icon(
                painter = options.icon,
                contentDescription = options.title,
            )
        },
        label = {
            Text(
                text = options.title,
                style = MaterialTheme.typography.labelLarge,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        },
        badge = tabBadge(tab, abas),
    )
}

@Composable
private fun tabBadge(
    tab: TopLevelRoute,
    abas: List<TopLevelRoute>,
): (@Composable () -> Unit)? {
    val context = LocalContext.current
    // INKVERSE pacote 321: o contador de coisas
    // novas da barra soma capitulo novo de manga
    // e episodio novo de anime, os dois nao
    // vistos. Mora na aba Atualizacoes, que o
    // pacote 335 pos em toda barra, separada do
    // Historico, sem duplicar.
    val abaNovidades = TopLevelRoute.Updates
    val count by produceState(initialValue = 0, tab, abas) {
        val graph = context.appGraph
        when (tab) {
            abaNovidades -> {
                SeloAtualizacoesAnime.carregar(context)
                combine(
                    graph.libraryPreferences.newShowUpdatesCount.changes(),
                    graph.libraryPreferences.newUpdatesCount.changes(),
                    SeloAtualizacoesAnime.contagem,
                ) { show, mangas, animes ->
                    if (show) mangas + animes else 0
                }
                    .collectLatest { value = it }
            }

            is TopLevelRoute.Browse -> {
                // INKVERSE pacote 363: selo do Explorar
                // soma atualizacao de extensao de manga
                // e de anime; antes contava so manga.
                SeloExtensoesAnime.carregar(context)
                combine(
                    graph.sourcePreferences
                        .extensionUpdatesCount.changes(),
                    SeloExtensoesAnime.contagem,
                ) { mangas, animes -> mangas + animes }
                    .collectLatest { value = it }
            }

            else -> value = 0
        }
    }
    if (count <= 0) return null
    return {
        Badge {
            val desc = when (tab) {
                abaNovidades -> pluralStringResource(
                    MR.plurals.ink_novidades_contagem,
                    count = count,
                    count,
                )

                is TopLevelRoute.Browse -> pluralStringResource(
                    MR.plurals.update_check_notification_ext_updates,
                    count = count,
                    count,
                )

                else -> null
            }
            Text(
                text = if (count > 999) "999+" else count.toString(),
                modifier = Modifier.semantics {
                    if (desc != null) contentDescription = desc
                },
            )
        }
    }
}

sealed interface TabEvent {
    data object Inicio : TabEvent
    data class Library(
        val mangaIdToOpen: Long? = null,
        val query: String? = null,
        val anime: Boolean = false,
    ) : TabEvent
    data object Updates : TabEvent
    data object History : TabEvent
    data class Browse(val toExtensions: Boolean = false) : TabEvent
    data class More(val toDownloads: Boolean) : TabEvent
    data object AnimeDownloads : TabEvent
    data object AnimeSearch : TabEvent
    data class AnimeSearchQuery(val titulo: String) : TabEvent
}

@Suppress("ConstPropertyName")
private const val TabFadeDuration = 200

data class ShowBottomNavEvent(val visible: Boolean)

data class TabOptions(
    val title: String,
    val icon: Painter,
)

private val spec = materialFadeThroughIn(
    initialScale = 1f,
    durationMillis = TabFadeDuration,
) togetherWith materialFadeThroughOut(durationMillis = TabFadeDuration)

private val TABS: List<TopLevelRoute> = listOf(
    TopLevelRoute.Inicio,
    TopLevelRoute.Library,
    TopLevelRoute.Updates,
    TopLevelRoute.History,
    TopLevelRoute.Browse,
    TopLevelRoute.More,
)

// INKVERSE pacote 175: a barra de baixo tambem muda de
// estrutura com o layout, como nos prints de referencia
// (Crunchyroll: Inicio/Minhas Listas/Explorar/Simulcasts/
// Conta; Kototoro: Inicio/Historico/Favoritos/Explorar/
// Fluxo). Sao as mesmas telas do app com os nomes e a
// ordem de cada layout; o que sai da barra continua
// acessivel pelo Inicio (historico e Mais no Kototoro
// pelo acesso rapido, historico nos streamings pelo
// continuar). INKVERSE fica como sempre foi.
// INKVERSE pacote 236 (Etapa 7, documento do
// menu): no layout principal a barra segue a
// personalizacao salva (essenciais travados,
// maximo de 5); os outros layouts mantem a
// estrutura propria do pacote 175.
private fun destinoMenu(chave: String): TopLevelRoute =
    when (chave) {
        "biblioteca" -> TopLevelRoute.Library
        "historico" -> TopLevelRoute.History
        "navegar" -> TopLevelRoute.Browse
        "atualizacoes" -> TopLevelRoute.Updates
        "mais" -> TopLevelRoute.More
        else -> TopLevelRoute.Inicio
    }

private fun abasDoLayout(
    layout: AppLayout,
    menuOrdemSalva: String = "",
    menuOcultosSalvos: String = "",
): List<TopLevelRoute> =
    when (layout) {
        AppLayout.INKVERSE -> if (
            menuOrdemSalva.isBlank() &&
            menuOcultosSalvos.isBlank()
        ) {
            TABS
        } else {
            MenuConfig.visiveis(
                menuOrdemSalva,
                menuOcultosSalvos,
            ).map { destinoMenu(it) }
        }
        AppLayout.CRUNCHYROLL -> listOf(
            TopLevelRoute.Inicio,
            TopLevelRoute.Library,
            TopLevelRoute.Updates,
            TopLevelRoute.History,
            TopLevelRoute.Browse,
            TopLevelRoute.More,
        )
        AppLayout.KOTOTORO -> listOf(
            TopLevelRoute.Inicio,
            TopLevelRoute.History,
            TopLevelRoute.Library,
            TopLevelRoute.Browse,
            TopLevelRoute.Updates,
        )
        AppLayout.NETFLIX -> listOf(
            TopLevelRoute.Inicio,
            TopLevelRoute.Library,
            TopLevelRoute.Updates,
            TopLevelRoute.History,
            TopLevelRoute.Browse,
            TopLevelRoute.More,
        )
        AppLayout.PRIME_VIDEO, AppLayout.DISNEY -> listOf(
            TopLevelRoute.Inicio,
            TopLevelRoute.Library,
            TopLevelRoute.Updates,
            TopLevelRoute.History,
            TopLevelRoute.Browse,
            TopLevelRoute.More,
        )
    }

@Composable
private fun rotuloAba(
    layout: AppLayout,
    tab: TopLevelRoute,
    apertado: Boolean = false,
): String {
    // INKVERSE pacote 341: com 6 abas o rotulo
    // longo corta e sobrepoe o vizinho; na
    // barra apertada ele encurta, sem tirar
    // aba nenhuma.
    if (apertado && tab == TopLevelRoute.Updates) {
        return stringResource(MR.strings.ink_atualizacoes_curto)
    }
    if (apertado &&
        tab == TopLevelRoute.Library &&
        layout != AppLayout.INKVERSE
    ) {
        return stringResource(MR.strings.ink_lista_curto)
    }
    if (layout == AppLayout.INKVERSE) {
        return tab.options(false).title
    }
    return stringResource(
        when (tab) {
            TopLevelRoute.Inicio -> MR.strings.ink_inicio
            TopLevelRoute.Library -> when (layout) {
                AppLayout.CRUNCHYROLL -> MR.strings.ink_minhas_listas
                AppLayout.KOTOTORO -> MR.strings.ink_favoritos
                AppLayout.PRIME_VIDEO -> MR.strings.ink_minhas_coisas
                else -> MR.strings.ink_minha_lista
            }
            TopLevelRoute.History -> MR.strings.ink_historico
            TopLevelRoute.Updates -> MR.strings.ink_atualizacoes
            TopLevelRoute.Browse -> MR.strings.ink_explorar
            TopLevelRoute.More -> if (layout == AppLayout.DISNEY) {
                MR.strings.ink_perfil
            } else {
                MR.strings.ink_conta
            }
        },
    )
}

private fun vetorAba(
    layout: AppLayout,
    tab: TopLevelRoute,
): ImageVector? {
    if (layout == AppLayout.INKVERSE) return null
    return when (tab) {
        TopLevelRoute.Inicio -> null
        TopLevelRoute.Library -> when (layout) {
            AppLayout.KOTOTORO -> MaterialSymbols.Rounded.Favorite
            else -> MaterialSymbols.Rounded.Bookmark
        }
        TopLevelRoute.History -> MaterialSymbols.Rounded.Schedule
        TopLevelRoute.Updates -> when (layout) {
            AppLayout.CRUNCHYROLL -> MaterialSymbols.Rounded.Schedule
            else -> MaterialSymbols.Rounded.Newspaper
        }
        TopLevelRoute.Browse -> when (layout) {
            AppLayout.CRUNCHYROLL ->
                MaterialSymbols.RoundedFilled.ViewModule
            else -> MaterialSymbols.Rounded.Explore
        }
        TopLevelRoute.More -> MaterialSymbols.Rounded.Person
    }
}

// INKVERSE pacote 351: aba no estilo de
// container que ele escolheu, igual ao
// container do AniZen (cartao arredondado
// em surfaceContainerLow). Padrao e
// Simples nao poe painel: o visual fica o
// de antes, e na Mais o Simples tambem
// tira o cartao neon dos itens.
@Composable
private fun AbaComContainer(
    estilo: EstiloContainer,
    content: @Composable () -> Unit,
) {
    CompositionLocalProvider(
        LocalEstiloContainerAba provides estilo,
    ) {
        if (estilo == EstiloContainer.CONTAINER) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(horizontal = 12.dp, vertical = 8.dp)
                    .clip(RoundedCornerShape(24.dp))
                    .background(
                        MaterialTheme.colorScheme
                            .surfaceContainerLow,
                    )
                    .border(
                        width = 1.dp,
                        brush = Brush.horizontalGradient(
                            listOf(
                                Color(0xFF7C3AED),
                                Color(0xFF06B6D4),
                            ),
                        ),
                        shape = RoundedCornerShape(24.dp),
                    ),
            ) {
                content()
            }
        } else {
            content()
        }
    }
}

@Composable
private fun BarraFlutuanteInkverse(
    tabNavigator: Navigator,
    abas: List<TopLevelRoute>,
    modifier: Modifier = Modifier,
    vidroFosco: Boolean = false,
) {
    val resultEventBus = LocalResultEventBus.current
    val layout = LocalAppLayout.current
    val gradiente = Brush.horizontalGradient(
        listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
    )
    val flutuante = layout.barraFlutuante
    // INKVERSE pacote 341: 6 abas na barra
    // apertam; margem, icone e rotulo
    // encolhem pra caber sem cortar nem
    // sobrepor, em todos os layouts.
    val apertado = abas.size >= 6
    val formaBarra = when (layout) {
        AppLayout.INKVERSE -> RoundedCornerShape(28.dp)
        AppLayout.KOTOTORO -> RoundedCornerShape(32.dp)
        AppLayout.DISNEY -> RoundedCornerShape(24.dp)
        else -> RoundedCornerShape(0.dp)
    }
    val formaAba = when (layout) {
        AppLayout.INKVERSE -> RoundedCornerShape(20.dp)
        AppLayout.KOTOTORO -> RoundedCornerShape(24.dp)
        AppLayout.DISNEY, AppLayout.PRIME_VIDEO -> RoundedCornerShape(50)
        AppLayout.CRUNCHYROLL -> RoundedCornerShape(12.dp)
        AppLayout.NETFLIX -> RoundedCornerShape(0.dp)
    }

    Surface(
        modifier = modifier
            .fillMaxWidth()
            .navigationBarsPadding()
            .padding(
                horizontal = when {
                    !flutuante -> 0.dp
                    apertado -> 8.dp
                    else -> 16.dp
                },
                vertical = if (flutuante) 12.dp else 0.dp,
            )
            .then(
                if (flutuante) {
                    Modifier.shadow(elevation = 12.dp, shape = formaBarra)
                } else {
                    Modifier
                },
            )
            .then(
                if (layout == AppLayout.INKVERSE) {
                    Modifier.border(width = 1.dp, brush = gradiente, shape = formaBarra)
                } else {
                    Modifier
                },
            ),
        shape = formaBarra,
        // INKVERSE pacote 351: vidro fosco
        // ligado, a barra fica translucida
        // com brilho de vidro por cima, sem
        // apagar icone nem rotulo. Desligado,
        // a cor e exatamente a de antes.
        color = when {
            vidroFosco && layout == AppLayout.NETFLIX ->
                Color.Black.copy(alpha = 0.72f)
            vidroFosco ->
                MaterialTheme.colorScheme
                    .surfaceContainer.copy(alpha = 0.72f)
            layout == AppLayout.NETFLIX -> Color.Black
            layout == AppLayout.KOTOTORO ->
                MaterialTheme.colorScheme.surfaceContainerHigh
            else ->
                MaterialTheme.colorScheme
                    .surfaceContainer.copy(alpha = 0.95f)
        },
    ) {
        Row(
            modifier = Modifier
                .then(
                    if (vidroFosco) {
                        Modifier.background(
                            Brush.verticalGradient(
                                listOf(
                                    Color.White.copy(alpha = 0.10f),
                                    Color.Transparent,
                                ),
                            ),
                        )
                    } else {
                        Modifier
                    },
                )
                .padding(
                    horizontal = if (apertado) 2.dp else 8.dp,
                    vertical = if (flutuante) 8.dp else 6.dp,
                ),
            horizontalArrangement = Arrangement.SpaceEvenly,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            abas.fastForEach { tab ->
                val selected = tabNavigator.current == tab
                val options = tab.options(selected)
                val badge = tabBadge(tab, abas)
                val corEscolhida = when (layout) {
                    AppLayout.INKVERSE, AppLayout.PRIME_VIDEO, AppLayout.DISNEY -> Color.White
                    AppLayout.NETFLIX -> Color.White
                    AppLayout.CRUNCHYROLL -> MaterialTheme.colorScheme.primary
                    AppLayout.KOTOTORO -> MaterialTheme.colorScheme.onPrimaryContainer
                }
                val corNormal = if (layout == AppLayout.NETFLIX) {
                    Color(0xFFB3B3B3)
                } else {
                    MaterialTheme.colorScheme.onSurfaceVariant
                }

                Column(
                    modifier = Modifier
                        .weight(1f)
                        .clip(formaAba)
                        .then(
                            when {
                                !selected -> Modifier
                                layout == AppLayout.INKVERSE -> Modifier.background(brush = gradiente)
                                layout == AppLayout.KOTOTORO -> Modifier.background(
                                    MaterialTheme.colorScheme.primaryContainer,
                                )
                                layout == AppLayout.PRIME_VIDEO || layout == AppLayout.DISNEY ->
                                    Modifier.background(MaterialTheme.colorScheme.primary)
                                else -> Modifier
                            },
                        )
                        .clickable {
                            if (!selected) {
                                tabNavigator.replaceAll(tab)
                            } else {
                                resultEventBus.sendResult(
                                    resultKey = tab.reselectEventKey,
                                    result = Unit,
                                )
                            }
                        }
                        .padding(
                            horizontal = if (apertado) 1.dp else 0.dp,
                            vertical = 6.dp,
                        ),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(2.dp),
                ) {
                    if (layout == AppLayout.CRUNCHYROLL) {
                        Box(
                            modifier = Modifier
                                .width(24.dp)
                                .height(3.dp)
                                .clip(RoundedCornerShape(50))
                                .background(
                                    if (selected) {
                                        MaterialTheme.colorScheme.primary
                                    } else {
                                        Color.Transparent
                                    },
                                ),
                        )
                    }
                    Box(contentAlignment = Alignment.TopEnd) {
                        val vetor = vetorAba(layout, tab)
                        if (vetor != null) {
                            Icon(
                                imageVector = vetor,
                                contentDescription = options.title,
                                modifier = Modifier.size(
                                    if (apertado) 22.dp else 24.dp,
                                ),
                                tint = if (selected) {
                                    corEscolhida
                                } else {
                                    corNormal
                                },
                            )
                        } else {
                            Icon(
                                painter = options.icon,
                                contentDescription = options.title,
                                modifier = Modifier.size(
                                    if (apertado) 22.dp else 24.dp,
                                ),
                                tint = if (selected) {
                                    corEscolhida
                                } else {
                                    corNormal
                                },
                            )
                        }
                        badge?.invoke()
                    }
                    Text(
                        text = rotuloAba(layout, tab, apertado),
                        style = if (apertado) {
                            MaterialTheme.typography.labelSmall.copy(
                                fontSize = 10.sp,
                                lineHeight = 12.sp,
                                letterSpacing = 0.sp,
                            )
                        } else {
                            MaterialTheme.typography.labelSmall
                        },
                        color = if (selected) corEscolhida else corNormal,
                        maxLines = 1,
                        softWrap = false,
                        textAlign = TextAlign.Center,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
            }
        }
    }
}
