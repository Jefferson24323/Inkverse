package eu.kanade.tachiyomi.ui.browse

import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.navigation3.runtime.result.ResultEffect
import dev.zacsweers.metrox.viewmodel.metroViewModel
import eu.kanade.presentation.components.TabbedScreen
import eu.kanade.tachiyomi.ui.browse.anime.AnimeCatalogoState
import eu.kanade.tachiyomi.ui.browse.anime.BuscarAnimeTemporadaEvent
import eu.kanade.tachiyomi.ui.browse.anime.DivisaoMangasAnimes
import eu.kanade.tachiyomi.ui.browse.anime.MostrarBuscaGlobalAnimeEvent
import eu.kanade.tachiyomi.ui.browse.anime.animeExtensionsTab
import eu.kanade.tachiyomi.ui.browse.anime.animeMigrateTab
import eu.kanade.tachiyomi.ui.browse.anime.animeSourcesTab
import eu.kanade.tachiyomi.ui.browse.anime.lembrarMidiaDivisao
import eu.kanade.tachiyomi.ui.browse.extension.ExtensionsViewModel
import eu.kanade.tachiyomi.ui.browse.extension.extensionsTab
import eu.kanade.tachiyomi.ui.browse.migration.sources.migrateSourceTab
import eu.kanade.tachiyomi.ui.browse.source.sourcesTab
import eu.kanade.tachiyomi.ui.home.TopLevelRoute
import eu.kanade.tachiyomi.ui.main.MainActivity
import mihon.core.navigation.GlobalSearchRoute
import mihon.core.navigation.LocalNavigator
import tachiyomi.i18n.MR

@Composable
fun BrowseTab() {
    val context = LocalContext.current
    val navigator = LocalNavigator.current

    // INKVERSE: divisão Mangás | Animes no topo da aba Navegar,
    // como nos outros apps. Mangás mantém Fontes/Extensões/Migrar;
    // Animes tem Fontes/Extensões próprias (fase 2a).
    var midia by lembrarMidiaDivisao("navegar")

    // Hoisted for extensions tab's search bar
    val extensionsViewModel = metroViewModel<ExtensionsViewModel>()
    val extensionsSearchQuery by extensionsViewModel.searchQuery.collectAsStateWithLifecycle()

    val mangaTabs = listOf(
        sourcesTab(),
        extensionsTab(extensionsViewModel),
        migrateSourceTab(),
    )
    val animeEstado = remember { AnimeCatalogoState() }
    // INKVERSE (auditoria 62): Animes ganha a aba
    // Migrar, igual ao lado manga e ao print de
    // referencia (Fontes | Extensoes | Migrar).
    val animeTabs = listOf(
        animeSourcesTab(animeEstado),
        animeExtensionsTab(animeEstado),
        animeMigrateTab(animeEstado),
    )

    val mangaState = rememberPagerState { mangaTabs.size }
    val animeState = rememberPagerState { animeTabs.size }

    TabbedScreen(
        titleRes = MR.strings.browse,
        tabs = if (midia == 0) mangaTabs else animeTabs,
        state = if (midia == 0) mangaState else animeState,
        searchQuery = when {
            midia == 0 -> extensionsSearchQuery
            animeState.currentPage == 0 -> animeEstado.buscaFontes
            animeState.currentPage == 2 -> animeEstado.buscaMigrar
            else -> animeEstado.busca
        },
        onChangeSearchQuery = { consulta ->
            when {
                midia == 0 -> extensionsViewModel.search(consulta)
                animeState.currentPage == 0 -> animeEstado.buscaFontes = consulta
                animeState.currentPage == 2 -> animeEstado.buscaMigrar = consulta
                else -> animeEstado.busca = consulta
            }
        },
        header = {
            DivisaoMangasAnimes(midia = midia, onMudar = { midia = it })
        },
    )

    LaunchedEffect(Unit) {
        (context as? MainActivity)?.ready = true
    }

    ResultEffect<BrowseShowExtensionsEvent> {
        midia = 0
        mangaState.scrollToPage(1)
    }

    // INKVERSE pacote 97: atalho Buscar anime abre
    // a busca global de anime, em Animes -> Fontes.
    ResultEffect<MostrarBuscaGlobalAnimeEvent> {
        midia = 1
        animeEstado.mostrarBuscaGlobal = true
        animeState.scrollToPage(0)
    }

    // INKVERSE pacote 98: anime da temporada abre a
    // busca global ja com o titulo, buscando nas
    // fontes instaladas.
    ResultEffect<BuscarAnimeTemporadaEvent> {
        midia = 1
        animeEstado.termoBuscaGlobalPendente = it.titulo
        animeEstado.mostrarBuscaGlobal = true
        animeState.scrollToPage(0)
    }

    ResultEffect<Unit>(resultKey = TopLevelRoute.Browse.reselectEventKey) {
        navigator.push(GlobalSearchRoute())
    }
}

data object BrowseShowExtensionsEvent
