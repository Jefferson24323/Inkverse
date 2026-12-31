package eu.kanade.presentation.history

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.calculateEndPadding
import androidx.compose.foundation.layout.calculateStartPadding
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.platform.LocalLocale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.tooling.preview.PreviewLightDark
import androidx.compose.ui.tooling.preview.PreviewParameter
import androidx.compose.ui.unit.dp
import eu.kanade.domain.ui.UiPreferences
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.presentation.components.AppBar
import eu.kanade.presentation.components.AppBarActions
import eu.kanade.presentation.components.AppBarTitle
import eu.kanade.presentation.components.SearchToolbar
import eu.kanade.presentation.components.relativeDateText
import eu.kanade.presentation.history.components.HistoryItem
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.TachiyomiPreviewTheme
import eu.kanade.presentation.util.rememberIs24HourSystem
import eu.kanade.tachiyomi.ui.history.HistoryViewModel
import kotlinx.datetime.LocalDate
import kotlinx.datetime.toJavaLocalDate
import mihon.app.di.appGraph
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.DeleteSweep
import mihon.icons.materialsymbols.rounded.Schedule
import mihon.icons.materialsymbols.rounded.Search
import tachiyomi.domain.history.model.HistoryWithRelations
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.FastScrollLazyColumn
import tachiyomi.presentation.core.components.ListGroupHeader
import tachiyomi.presentation.core.components.material.Scaffold
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.screens.EmptyScreen
import tachiyomi.presentation.core.screens.LoadingScreen
import tachiyomi.presentation.core.util.collectAsState
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Date
import java.util.Locale

@Composable
fun HistoryScreen(
    state: HistoryViewModel.State,
    snackbarHostState: SnackbarHostState,
    onSearchQueryChange: (String?) -> Unit,
    onClickCover: (mangaId: Long) -> Unit,
    onClickResume: (mangaId: Long, chapterId: Long) -> Unit,
    onClickFavorite: (mangaId: Long) -> Unit,
    onDialogChange: (HistoryViewModel.Dialog?) -> Unit,
) {
    // INKVERSE pacote 184: no layout principal o historico
    // de mangas fica igual ao de animes do print: titulo com
    // icone, busca e lixeira de limpar tudo no topo (a
    // confirmacao e a limpeza sao as que ja existiam).
    val principal = LocalAppLayout.current == AppLayout.INKVERSE
    var buscaAberta by remember { mutableStateOf(false) }
    Scaffold(
        topBar = { scrollBehavior ->
            if (principal) {
                Column(
                    modifier = Modifier.padding(
                        horizontal = 16.dp,
                        vertical = 8.dp,
                    ),
                ) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Schedule,
                            contentDescription = null,
                            tint = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.size(26.dp),
                        )
                        Spacer(Modifier.width(8.dp))
                        Text(
                            text = stringResource(MR.strings.ink_historico),
                            style = MaterialTheme.typography.headlineSmall,
                            fontWeight = FontWeight.Bold,
                            modifier = Modifier.weight(1f),
                        )
                        IconButton(
                            onClick = {
                                buscaAberta = !buscaAberta
                                if (!buscaAberta) {
                                    onSearchQueryChange(null)
                                }
                            },
                        ) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Search,
                                contentDescription = stringResource(
                                    MR.strings.ink_buscar,
                                ),
                            )
                        }
                        IconButton(
                            onClick = {
                                onDialogChange(
                                    HistoryViewModel.Dialog.DeleteAll,
                                )
                            },
                        ) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Delete,
                                contentDescription = stringResource(
                                    MR.strings.pref_clear_history,
                                ),
                            )
                        }
                    }
                    if (buscaAberta) {
                        OutlinedTextField(
                            value = state.searchQuery ?: "",
                            onValueChange = onSearchQueryChange,
                            singleLine = true,
                            placeholder = {
                                Text(
                                    stringResource(MR.strings.ink_buscar),
                                )
                            },
                            modifier = Modifier.fillMaxWidth(),
                        )
                    }
                }
            } else {
                SearchToolbar(
                    titleContent = {
                        AppBarTitle(stringResource(MR.strings.history))
                    },
                    searchQuery = state.searchQuery,
                    onChangeSearchQuery = onSearchQueryChange,
                    actions = {
                        AppBarActions(
                            listOf(
                                AppBar.Action(
                                    title = stringResource(
                                        MR.strings.pref_clear_history,
                                    ),
                                    icon = MaterialSymbols.Rounded
                                        .DeleteSweep,
                                    onClick = {
                                        onDialogChange(
                                            HistoryViewModel.Dialog
                                                .DeleteAll,
                                        )
                                    },
                                ),
                            ),
                        )
                    },
                    scrollBehavior = scrollBehavior,
                )
            }
        },
        snackbarHost = { SnackbarHost(hostState = snackbarHostState) },
    ) { contentPadding ->
        state.list.let {
            if (it == null) {
                LoadingScreen(Modifier.padding(contentPadding))
            } else if (it.isEmpty()) {
                val msg = if (!state.searchQuery.isNullOrEmpty()) {
                    MR.strings.no_results_found
                } else {
                    MR.strings.information_no_recent_manga
                }
                EmptyScreen(
                    stringRes = msg,
                    modifier = Modifier.padding(contentPadding),
                )
            } else {
                HistoryScreenContent(
                    history = it,
                    contentPadding = contentPadding,
                    principal = principal,
                    onClickCover = { history -> onClickCover(history.mangaId) },
                    onClickResume = { history -> onClickResume(history.mangaId, history.chapterId) },
                    onClickDelete = { item -> onDialogChange(HistoryViewModel.Dialog.Delete(item)) },
                    onClickFavorite = { history -> onClickFavorite(history.mangaId) },
                )
            }
        }
    }
}

@Composable
private fun HistoryScreenContent(
    history: List<HistoryUiModel>,
    contentPadding: PaddingValues,
    principal: Boolean,
    onClickCover: (HistoryWithRelations) -> Unit,
    onClickResume: (HistoryWithRelations) -> Unit,
    onClickDelete: (HistoryWithRelations) -> Unit,
    onClickFavorite: (HistoryWithRelations) -> Unit,
) {
    val context = LocalContext.current
    val locale = LocalLocale.current
    val is24HourSystem = rememberIs24HourSystem()
    val timeFormat by remember { context.appGraph.uiPreferences.timeFormat }.collectAsState()
    val timeFormatter = remember(timeFormat, locale, is24HourSystem) {
        UiPreferences.timeFormat(timeFormat, locale.platformLocale, is24HourSystem)
    }

    val layoutDirection = LocalLayoutDirection.current
    FastScrollLazyColumn(
        contentPadding = if (principal) {
            PaddingValues(
                start = contentPadding.calculateStartPadding(
                    layoutDirection,
                ) + 12.dp,
                end = contentPadding.calculateEndPadding(
                    layoutDirection,
                ) + 12.dp,
                top = contentPadding.calculateTopPadding() + 4.dp,
                bottom = contentPadding.calculateBottomPadding() + 12.dp,
            )
        } else {
            contentPadding
        },
        verticalArrangement = if (principal) {
            Arrangement.spacedBy(10.dp)
        } else {
            Arrangement.Top
        },
    ) {
        items(
            items = history,
            key = { it.key },
            contentType = {
                when (it) {
                    is HistoryUiModel.Header -> "header"
                    is HistoryUiModel.Item -> "item"
                }
            },
        ) { item ->
            when (item) {
                is HistoryUiModel.Header -> {
                    if (principal) {
                        // Linha do tempo por dia, igual ao
                        // historico de animes do print.
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            modifier = Modifier.animateItem(),
                        ) {
                            Box(
                                modifier = Modifier
                                    .padding(start = 11.dp)
                                    .size(9.dp)
                                    .clip(CircleShape)
                                    .background(
                                        MaterialTheme.colorScheme.primary,
                                    ),
                            )
                            Spacer(Modifier.width(12.dp))
                            Text(
                                text = rotuloDiaHistoricoManga(
                                    item.date,
                                    locale.platformLocale,
                                ),
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                        }
                    } else {
                        ListGroupHeader(
                            modifier = Modifier.animateItem(),
                            text = relativeDateText(item.date),
                        )
                    }
                }
                is HistoryUiModel.Item -> {
                    val value = item.item
                    if (principal) {
                        Row(modifier = Modifier.animateItem()) {
                            Box(
                                modifier = Modifier
                                    .padding(start = 15.dp)
                                    .width(2.dp)
                                    .height(96.dp)
                                    .background(
                                        MaterialTheme.colorScheme
                                            .outlineVariant,
                                    ),
                            )
                            Spacer(Modifier.width(14.dp))
                            HistoryItem(
                                modifier = Modifier.weight(1f),
                                history = value,
                                timeFormatter = timeFormatter,
                                onClickCover = { onClickCover(value) },
                                onClickResume = { onClickResume(value) },
                                onClickDelete = { onClickDelete(value) },
                                onClickFavorite = {
                                    onClickFavorite(value)
                                },
                                principal = true,
                            )
                        }
                    } else {
                        HistoryItem(
                            modifier = Modifier.animateItem(),
                            history = value,
                            timeFormatter = timeFormatter,
                            onClickCover = { onClickCover(value) },
                            onClickResume = { onClickResume(value) },
                            onClickDelete = { onClickDelete(value) },
                            onClickFavorite = { onClickFavorite(value) },
                        )
                    }
                }
            }
        }
    }
}

// INKVERSE pacote 184: rotulo do dia na linha do tempo,
// no mesmo desenho do historico de animes ("Hoje · 28 de
// dezembro"); o nome do mes segue o idioma do aparelho.
@Composable
private fun rotuloDiaHistoricoManga(
    data: LocalDate,
    locale: Locale,
): String {
    val javaData = data.toJavaLocalDate()
    val hoje = Calendar.getInstance()
    val mesmoDia = javaData.year == hoje.get(Calendar.YEAR) &&
        javaData.dayOfYear == hoje.get(Calendar.DAY_OF_YEAR)
    val calendario = Calendar.getInstance().apply {
        set(Calendar.YEAR, javaData.year)
        set(Calendar.MONTH, javaData.monthValue - 1)
        set(Calendar.DAY_OF_MONTH, javaData.dayOfMonth)
    }
    val formato = if (javaData.year == hoje.get(Calendar.YEAR)) {
        "d 'de' MMMM"
    } else {
        "d 'de' MMMM 'de' yyyy"
    }
    val texto = SimpleDateFormat(formato, locale)
        .format(Date(calendario.timeInMillis))
    return if (mesmoDia) {
        stringResource(MR.strings.ink_hoje) + " · " + texto
    } else {
        texto
    }
}

sealed interface HistoryUiModel {
    val key: String

    data class Header(val date: LocalDate) : HistoryUiModel {
        override val key: String get() = "history-header-$date"
    }

    data class Item(val item: HistoryWithRelations) : HistoryUiModel {
        override val key: String get() = "history-${item.id}"
    }
}

@PreviewLightDark
@Composable
internal fun HistoryScreenPreviews(
    @PreviewParameter(HistoryviewModelStateProvider::class)
    historyState: HistoryViewModel.State,
) {
    TachiyomiPreviewTheme {
        HistoryScreen(
            state = historyState,
            snackbarHostState = SnackbarHostState(),
            onSearchQueryChange = {},
            onClickCover = {},
            onClickResume = { _, _ -> run {} },
            onDialogChange = {},
            onClickFavorite = {},
        )
    }
}
