package eu.kanade.tachiyomi.ui.browse

import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.PrimaryTabRow
import androidx.compose.material3.Tab
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.navigation3.runtime.result.ResultEffect
import dev.zacsweers.metrox.viewmodel.metroViewModel
import eu.kanade.presentation.components.TabbedScreen
import eu.kanade.tachiyomi.ui.browse.anime.AnimeCatalogoState
import eu.kanade.tachiyomi.ui.browse.anime.animeExtensionsTab
import eu.kanade.tachiyomi.ui.browse.anime.animeSourcesTab
import eu.kanade.tachiyomi.ui.browse.extension.ExtensionsViewModel
import eu.kanade.tachiyomi.ui.browse.extension.extensionsTab
import eu.kanade.tachiyomi.ui.browse.migration.sources.migrateSourceTab
import eu.kanade.tachiyomi.ui.browse.source.sourcesTab
import eu.kanade.tachiyomi.ui.home.TopLevelRoute
import eu.kanade.tachiyomi.ui.main.MainActivity
import mihon.core.navigation.GlobalSearchRoute
import mihon.core.navigation.LocalNavigator
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.material.TabText

@Composable
fun BrowseTab() {
    val context = LocalContext.current
    val navigator = LocalNavigator.current

    // INKVERSE: divisão Mangás | Animes no topo da aba Navegar,
    // como nos outros apps. Mangás mantém Fontes/Extensões/Migrar;
    // Animes tem Fontes/Extensões próprias (fase 2a).
    var midia by remember { mutableIntStateOf(0) }

    // Hoisted for extensions tab's search bar
    val extensionsViewModel = metroViewModel<ExtensionsViewModel>()
    val extensionsSearchQuery by extensionsViewModel.searchQuery.collectAsStateWithLifecycle()

    val mangaTabs = listOf(
        sourcesTab(),
        extensionsTab(extensionsViewModel),
        migrateSourceTab(),
    )
    val animeEstado = remember { AnimeCatalogoState() }
    val animeTabs = listOf(
        animeSourcesTab(animeEstado),
        animeExtensionsTab(animeEstado),
    )

    val mangaState = rememberPagerState { mangaTabs.size }
    val animeState = rememberPagerState { animeTabs.size }

    TabbedScreen(
        titleRes = MR.strings.browse,
        tabs = if (midia == 0) mangaTabs else animeTabs,
        state = if (midia == 0) mangaState else animeState,
        searchQuery = if (midia == 0) extensionsSearchQuery else null,
        onChangeSearchQuery = extensionsViewModel::search,
        header = {
            PrimaryTabRow(selectedTabIndex = midia) {
                Tab(
                    selected = midia == 0,
                    onClick = { midia = 0 },
                    text = { TabText(text = "Mangás") },
                    unselectedContentColor = MaterialTheme.colorScheme.onSurface,
                )
                Tab(
                    selected = midia == 1,
                    onClick = { midia = 1 },
                    text = { TabText(text = "Animes") },
                    unselectedContentColor = MaterialTheme.colorScheme.onSurface,
                )
            }
        },
    )

    LaunchedEffect(Unit) {
        (context as? MainActivity)?.ready = true
    }

    ResultEffect<BrowseShowExtensionsEvent> {
        midia = 0
        mangaState.scrollToPage(1)
    }

    ResultEffect<Unit>(resultKey = TopLevelRoute.Browse.reselectEventKey) {
        navigator.push(GlobalSearchRoute())
    }
}

data object BrowseShowExtensionsEvent
