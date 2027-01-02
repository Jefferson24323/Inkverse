package eu.kanade.tachiyomi.ui.updates

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation3.runtime.result.LocalResultEventBus
import androidx.navigation3.runtime.result.ResultEffect
import dev.zacsweers.metrox.viewmodel.metroViewModel
import eu.kanade.presentation.updates.UpdateScreen
import eu.kanade.presentation.updates.UpdatesDeleteConfirmationDialog
import eu.kanade.presentation.updates.UpdatesFilterDialog
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco
import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes
import eu.kanade.tachiyomi.ui.browse.anime.AtualizacaoAnimeSalva
import eu.kanade.tachiyomi.ui.browse.anime.AvisoNotificacoesDesligadas
import eu.kanade.tachiyomi.ui.browse.anime.HistoricoAnimeSalvo
import eu.kanade.tachiyomi.ui.browse.anime.SeloAtualizacoesAnime
import eu.kanade.tachiyomi.ui.browse.anime.baixarAtualizacaoAnime
import eu.kanade.tachiyomi.ui.browse.anime.retomarEpisodioSalvo
import eu.kanade.tachiyomi.ui.home.ShowBottomNavEvent
import eu.kanade.tachiyomi.ui.home.TopLevelRoute
import eu.kanade.tachiyomi.ui.main.MainActivity
import eu.kanade.tachiyomi.ui.reader.ReaderActivity
import eu.kanade.tachiyomi.ui.updates.UpdatesViewModel.Event
import eu.kanade.tachiyomi.util.system.toast
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.launch
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.DownloadQueueRoute
import mihon.core.navigation.LocalNavigator
import mihon.core.navigation.MangaRoute
import mihon.core.navigation.UpcomingRoute
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.i18n.MR

@Composable
fun UpdatesTab() {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val resultBus = LocalResultEventBus.current
    val viewModel = metroViewModel<UpdatesViewModel>()
    val settingsViewModel = metroViewModel<UpdatesSettingsViewModel>()
    val state by viewModel.state.collectAsStateWithLifecycle()
    // INKVERSE pacote 330: episodio de anime
    // na mesma tela das atualizacoes de manga,
    // sem mandar pra outro lugar. Ver zera o
    // numero dos dois lados.
    val escopo = rememberCoroutineScope()
    // INKVERSE pacote 344: lista de anime
    // guardada fora da tela. Trocar de
    // chip destruia a lista, que voltava
    // vazia e os cartoes altos entravam
    // depois por cima das linhas de
    // manga, piscando. Guardada, ela
    // aparece na hora e a recarga so
    // troca o conteudo no lugar.
    val animeVm: AtualizacoesAnimeListaViewModel = viewModel()
    var animeItems by animeVm.itens
    var recarregarAnime by remember { mutableIntStateOf(0) }
    LaunchedEffect(recarregarAnime) {
        animeItems = runCatching {
            AnimeBanco.atualizações(context)
        }.getOrDefault(emptyList())
        SeloAtualizacoesAnime.limpar(context)
    }

    Column(modifier = Modifier.fillMaxSize()) {
        // INKVERSE pacote 325: sem a permissao
        // de notificacao, o progresso da
        // atualizacao nao aparece fora do app.
        AvisoNotificacoesDesligadas()
        UpdateScreen(
            state = state,
            snackbarHostState = viewModel.snackbarHostState,
            lastUpdated = viewModel.lastUpdated,
            onClickCover = { item -> navigator.push(MangaRoute(item.update.mangaId)) },
            onSelectAll = viewModel::toggleAllSelection,
            onInvertSelection = viewModel::invertSelection,
            onUpdateLibrary = viewModel::updateLibrary,
            onDownloadChapter = viewModel::downloadChapters,
            onMultiBookmarkClicked = viewModel::bookmarkUpdates,
            onMultiMarkAsReadClicked = viewModel::markUpdatesRead,
            onMultiDeleteClicked = viewModel::showConfirmDeleteChapters,
            onUpdateSelected = viewModel::toggleSelection,
            onOpenChapter = {
                val intent = ReaderActivity.newIntent(context, it.update.mangaId, it.update.chapterId)
                context.startActivity(intent)
            },
            onCalendarClicked = { navigator.push(UpcomingRoute) },
            onFilterClicked = viewModel::showFilterDialog,
            hasActiveFilters = state.hasActiveFilters,
            onClearFilters = settingsViewModel::clearFilters,
            animeItems = animeItems,
            onAbrirAnime = { item ->
                AnimeFontes.lembrarAnime(
                    item.fonteId,
                    SAnime.create().apply {
                        url = item.animeUrl
                        title = item.animeTitulo
                        thumbnail_url = item.capa
                    },
                )
                navigator.push(
                    AnimeDetailsRoute(item.fonteId, item.animeUrl),
                )
            },
            onAssistirAnime = { item ->
                escopo.launch {
                    val erro = retomarEpisodioSalvo(
                        context,
                        HistoricoAnimeSalvo(
                            animeId = item.animeId,
                            fonteId = item.fonteId,
                            animeUrl = item.animeUrl,
                            animeTitulo = item.animeTitulo,
                            capa = item.capa,
                            episodioId = item.episodioId,
                            episodioUrl = item.episodioUrl,
                            episodioNome = item.episodioNome,
                            episodioNumero = item.episodioNumero,
                            episodioMiniatura = null,
                            posicaoMs = 0L,
                            duracaoMs = 0L,
                            assistidoEm = 0L,
                        ),
                    )
                    if (erro != null) context.toast(erro)
                    recarregarAnime++
                }
            },
            onBaixarAnime = { item ->
                escopo.launch {
                    val erro = baixarAtualizacaoAnime(context, item)
                    if (erro != null) context.toast(erro)
                    recarregarAnime++
                }
            },
            onMarcarAnime = { item ->
                escopo.launch {
                    runCatching {
                        AnimeBanco.marcarAssistido(
                            context,
                            item.episodioId,
                            true,
                        )
                        AnimeBanco.removerAtualizacao(
                            context,
                            item.episodioId,
                        )
                    }
                    recarregarAnime++
                }
            },
            onRemoverAnime = { item ->
                escopo.launch {
                    runCatching {
                        AnimeBanco.removerAtualizacao(
                            context,
                            item.episodioId,
                        )
                    }
                    recarregarAnime++
                }
            },
        )
    }

    val onDismissDialog = { viewModel.setDialog(null) }
    when (val dialog = state.dialog) {
        is UpdatesViewModel.Dialog.DeleteConfirmation -> {
            UpdatesDeleteConfirmationDialog(
                onDismissRequest = onDismissDialog,
                onConfirm = { viewModel.deleteChapters(dialog.toDelete) },
            )
        }
        is UpdatesViewModel.Dialog.FilterSheet -> {
            UpdatesFilterDialog(
                onDismissRequest = onDismissDialog,
                viewModel = settingsViewModel,
            )
        }
        null -> {}
    }

    LaunchedEffect(Unit) {
        viewModel.events.collectLatest { event ->
            when (event) {
                Event.InternalError -> viewModel.snackbarHostState.showSnackbar(
                    context.stringResource(MR.strings.internal_error),
                )
                is Event.LibraryUpdateTriggered -> {
                    val msg = if (event.started) {
                        MR.strings.updating_library
                    } else {
                        MR.strings.update_already_running
                    }
                    viewModel.snackbarHostState.showSnackbar(context.stringResource(msg))
                }
            }
        }
    }

    LaunchedEffect(state.selectionMode) {
        resultBus.sendResult(
            result = ShowBottomNavEvent(!state.selectionMode),
        )
    }

    LaunchedEffect(state.isLoading) {
        if (!state.isLoading) {
            (context as? MainActivity)?.ready = true
        }
    }

    ResultEffect<Unit>(resultKey = TopLevelRoute.Updates.reselectEventKey) {
        navigator.push(DownloadQueueRoute)
    }

    DisposableEffect(Unit) {
        viewModel.resetNewUpdatesCount()

        onDispose {
            viewModel.resetNewUpdatesCount()
        }
    }
}

// INKVERSE pacote 344: guarda a lista de
// anime da tela de manga fora da
// composicao, pra trocar de chip nao
// voltar com a lista vazia e encher por
// cima das linhas de manga.
private class AtualizacoesAnimeListaViewModel : ViewModel() {
    val itens = mutableStateOf<List<AtualizacaoAnimeSalva>>(emptyList())
}
