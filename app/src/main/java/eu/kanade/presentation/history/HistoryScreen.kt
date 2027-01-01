package eu.kanade.presentation.history

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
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
import androidx.compose.foundation.shape.RoundedCornerShape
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
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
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
import java.util.Calendar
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
    // INKVERSE pacote 310: o texto ja ficava no
    // ViewModel, mas o campo nascia fechado na
    // volta dos detalhes; agora abre com ele.
    var buscaAberta by rememberSaveable {
        mutableStateOf(!state.searchQuery.isNullOrEmpty())
    }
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
                        Column(modifier = Modifier.weight(1f)) {
                            Text(
                                text = stringResource(
                                    MR.strings.ink_historico,
                                ),
                                style = MaterialTheme
                                    .typography.headlineSmall,
                                fontWeight = FontWeight.Bold,
                            )
                            // INKVERSE pacote 185 (v53):
                            // subtitulo do conceito.
                            Text(
                                text = stringResource(
                                    MR.strings
                                        .ink_continue_onde_parou,
                                ),
                                style = MaterialTheme
                                    .typography.bodySmall,
                                color = MaterialTheme
                                    .colorScheme.onSurfaceVariant,
                            )
                        }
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
                        // INKVERSE pacote 185 (v53): Limpar
                        // em pilula neon, igual ao conceito;
                        // a confirmacao e a que ja existia.
                        Box(
                            modifier = Modifier
                                .clip(RoundedCornerShape(50))
                                .border(
                                    width = 1.dp,
                                    brush = Brush.horizontalGradient(
                                        listOf(
                                            Color(0xFF7C3AED),
                                            Color(0xFF06B6D4),
                                        ),
                                    ),
                                    shape = RoundedCornerShape(50),
                                )
                                .clickable {
                                    onDialogChange(
                                        HistoryViewModel.Dialog
                                            .DeleteAll,
                                    )
                                }
                                .padding(
                                    horizontal = 12.dp,
                                    vertical = 6.dp,
                                ),
                        ) {
                            Row(
                                verticalAlignment =
                                Alignment.CenterVertically,
                            ) {
                                Icon(
                                    imageVector = MaterialSymbols
                                        .Rounded.Delete,
                                    contentDescription = null,
                                    modifier = Modifier.size(18.dp),
                                    tint = MaterialTheme
                                        .colorScheme.primary,
                                )
                                Spacer(Modifier.width(6.dp))
                                Text(
                                    text = stringResource(
                                        MR.strings.ink_limpar,
                                    ),
                                    style = MaterialTheme
                                        .typography.labelLarge,
                                    fontWeight = FontWeight.Bold,
                                )
                            }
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

    // INKVERSE pacote 185 (v53): contagem real de itens
    // de cada grupo da linha do tempo.
    val contagens = remember(history) {
        val mapa = mutableMapOf<String, Int>()
        var atual: String? = null
        history.forEach { modelo ->
            when (modelo) {
                is HistoryUiModel.Header -> {
                    atual = modelo.key
                    mapa[modelo.key] = 0
                }
                is HistoryUiModel.Item -> {
                    val chave = atual
                    if (chave != null) {
                        mapa[chave] = (mapa[chave] ?: 0) + 1
                    }
                }
            }
        }
        mapa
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
                                style = MaterialTheme
                                    .typography.titleMedium,
                                fontWeight = FontWeight.Bold,
                            )
                            Spacer(Modifier.width(8.dp))
                            Box(
                                modifier = Modifier
                                    .clip(CircleShape)
                                    .background(
                                        brush = Brush
                                            .horizontalGradient(
                                                listOf(
                                                    Color(0xFF7C3AED),
                                                    Color(0xFF06B6D4),
                                                ),
                                            ),
                                    )
                                    .padding(
                                        horizontal = 8.dp,
                                        vertical = 2.dp,
                                    ),
                            ) {
                                Text(
                                    text = (contagens[item.key] ?: 0)
                                        .toString(),
                                    color = Color.White,
                                    style = MaterialTheme
                                        .typography.labelMedium,
                                    fontWeight = FontWeight.Bold,
                                )
                            }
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
    @Suppress("UNUSED_PARAMETER") locale: Locale,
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
    // INKVERSE pacote 185 (v53): grupos relativos do
    // conceito (Hoje, Ontem, N dias atras, Mais antigo);
    // a data completa continua no item.
    val hojeCal = Calendar.getInstance().apply {
        set(Calendar.HOUR_OF_DAY, 0)
        set(Calendar.MINUTE, 0)
        set(Calendar.SECOND, 0)
        set(Calendar.MILLISECOND, 0)
    }
    val diaCal = (calendario.clone() as Calendar).apply {
        set(Calendar.HOUR_OF_DAY, 0)
        set(Calendar.MINUTE, 0)
        set(Calendar.SECOND, 0)
        set(Calendar.MILLISECOND, 0)
    }
    val dias = (
        (hojeCal.timeInMillis - diaCal.timeInMillis) /
            (24L * 60 * 60 * 1000)
        ).toInt()
    return when {
        mesmoDia || dias <= 0 -> stringResource(MR.strings.ink_hoje)
        dias == 1 -> stringResource(MR.strings.ink_ontem)
        dias <= 30 -> dias.toString() + " " +
            stringResource(MR.strings.ink_dias_atras)
        else -> stringResource(MR.strings.ink_mais_antigo)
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
