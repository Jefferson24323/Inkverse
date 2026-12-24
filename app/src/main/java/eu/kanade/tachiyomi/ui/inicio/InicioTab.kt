package eu.kanade.tachiyomi.ui.inicio

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.navigation3.runtime.result.LocalResultEventBus
import dev.zacsweers.metrox.viewmodel.metroViewModel
import eu.kanade.presentation.components.AppBar
import eu.kanade.presentation.history.HistoryUiModel
import eu.kanade.presentation.manga.components.MangaCover
import eu.kanade.tachiyomi.ui.history.HistoryViewModel
import eu.kanade.tachiyomi.ui.home.TabEvent
import eu.kanade.tachiyomi.ui.main.MainActivity
import eu.kanade.tachiyomi.ui.reader.ReaderActivity
import kotlinx.coroutines.flow.collectLatest
import mihon.core.navigation.LocalNavigator
import mihon.core.navigation.MangaRoute
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.domain.history.model.HistoryWithRelations
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.material.Scaffold

@Composable
fun InicioTab() {
    val navigator = LocalNavigator.current
    val resultEventBus = LocalResultEventBus.current
    val context = LocalContext.current
    val snackbarHostState = remember { SnackbarHostState() }
    val viewModel = metroViewModel<HistoryViewModel>()
    val state by viewModel.state.collectAsStateWithLifecycle()

    val recentes = state.list
        ?.filterIsInstance<HistoryUiModel.Item>()
        ?.map { it.item }
        ?.distinctBy { it.mangaId }
        ?.take(12)

    val continuar = { item: HistoryWithRelations ->
        viewModel.getNextChapterForManga(item.mangaId, item.chapterId)
    }

    Scaffold(
        topBar = { AppBar(title = "INKVERSE") },
        snackbarHost = { SnackbarHost(snackbarHostState) },
    ) { contentPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(contentPadding)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp),
        ) {
            val destaque = recentes?.firstOrNull()
            if (destaque != null) {
                Card(modifier = Modifier.fillMaxWidth()) {
                    Row(
                        modifier = Modifier.padding(16.dp),
                        horizontalArrangement = Arrangement.spacedBy(16.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        MangaCover.Book(
                            data = destaque.coverData,
                            modifier = Modifier.width(120.dp),
                            onClick = { navigator.push(MangaRoute(destaque.mangaId)) },
                        )
                        Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            Text(
                                text = destaque.title,
                                style = MaterialTheme.typography.titleLarge,
                                maxLines = 3,
                                overflow = TextOverflow.Ellipsis,
                            )
                            Button(onClick = { continuar(destaque) }) {
                                Text("Continuar")
                            }
                        }
                    }
                }
                Text("Continue lendo", style = MaterialTheme.typography.titleMedium)
                LazyRow(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    items(recentes.orEmpty(), key = { it.mangaId }) { item ->
                        Column(modifier = Modifier.width(110.dp)) {
                            MangaCover.Book(
                                data = item.coverData,
                                modifier = Modifier.fillMaxWidth(),
                                onClick = { continuar(item) },
                            )
                            Text(
                                text = item.title,
                                style = MaterialTheme.typography.bodySmall,
                                maxLines = 2,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                    }
                }
            } else if (recentes != null) {
                Text("Seu próximo universo começa aqui", style = MaterialTheme.typography.headlineMedium)
                Text("Leia um quadrinho e ele aparece nesta tela.")
                Button(onClick = { resultEventBus.sendResult<TabEvent>(TabEvent.Library()) }) {
                    Text("Abrir a Biblioteca")
                }
            }
            TextButton(onClick = { resultEventBus.sendResult<TabEvent>(TabEvent.Updates) }) {
                Text("Ver atualizações")
            }
        }
    }

    LaunchedEffect(state.list) {
        if (state.list != null) {
            (context as? MainActivity)?.ready = true
        }
    }

    LaunchedEffect(Unit) {
        viewModel.events.collectLatest { e ->
            if (e is HistoryViewModel.Event.OpenChapter) {
                val chapter = e.chapter
                if (chapter != null) {
                    context.startActivity(ReaderActivity.newIntent(context, chapter.mangaId, chapter.id))
                } else {
                    snackbarHostState.showSnackbar(context.stringResource(MR.strings.no_next_chapter))
                }
            }
        }
    }
}
