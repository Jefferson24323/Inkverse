package eu.kanade.presentation.library.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.calculateEndPadding
import androidx.compose.foundation.layout.calculateStartPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.PrimaryScrollableTabRow
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Tab
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import app.inkverse.feature.read.ReadContentType
import app.inkverse.feature.read.domain.ReadLibraryOverviewPolicy
import app.inkverse.feature.read.domain.ReadLibrarySection
import app.inkverse.feature.read.domain.ReadLibrarySections
import app.inkverse.feature.read.domain.ReadLibraryStatus
import eu.kanade.core.preference.PreferenceMutableState
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.tachiyomi.ui.library.LibraryItem
import eu.kanade.tachiyomi.ui.library.inkverse.toInkverseReadLibraryEntry
import eu.kanade.tachiyomi.util.TraducaoAutomatica
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Book
import mihon.icons.materialsymbols.rounded.Check
import mihon.icons.materialsymbols.rounded.CollectionsBookmark
import mihon.icons.materialsymbols.rounded.QueryStats
import tachiyomi.domain.category.model.Category
import tachiyomi.domain.library.model.LibraryDisplayMode
import tachiyomi.domain.library.model.LibraryManga
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.material.PullRefresh
import tachiyomi.presentation.core.components.material.TabText
import tachiyomi.presentation.core.i18n.stringResource
import kotlin.time.Duration.Companion.seconds

@Composable
fun LibraryContent(
    categories: List<Category>,
    searchQuery: String?,
    selection: Set<Long>,
    contentPadding: PaddingValues,
    currentPage: Int,
    hasActiveFilters: Boolean,
    showPageTabs: Boolean,
    onChangeCurrentPage: (Int) -> Unit,
    onClickManga: (Long) -> Unit,
    onContinueReadingClicked: ((LibraryManga) -> Unit)?,
    onToggleSelection: (Category, LibraryManga) -> Unit,
    onToggleRangeSelection: (Category, LibraryManga) -> Unit,
    onRefresh: suspend () -> Boolean,
    onGlobalSearchClicked: () -> Unit,
    getItemCountForCategory: (Category) -> Int?,
    getDisplayMode: (Int) -> PreferenceMutableState<LibraryDisplayMode>,
    getColumnsForOrientation: (Boolean) -> PreferenceMutableState<Int>,
    getItemsForCategory: (Category) -> List<LibraryItem>,
    onSetSelectedContentType: (ReadContentType?) -> Unit,
) {
    Column(
        modifier = Modifier.padding(
            top = contentPadding.calculateTopPadding(),
            start = contentPadding.calculateStartPadding(LocalLayoutDirection.current),
            end = contentPadding.calculateEndPadding(LocalLayoutDirection.current),
        ),
    ) {
        val pagerState = rememberPagerState(currentPage) { categories.size }

        val scope = rememberCoroutineScope()
        var isRefreshing by remember(pagerState.currentPage) { mutableStateOf(false) }
        var selectedReadSection by remember { mutableStateOf(ReadLibrarySection.ALL) }
        // INKVERSE pacote 188 (v55): status escolhido nos
        // cartoes de resumo da Biblioteca (layout
        // principal). Null = todos os status.
        var selectedStatus by remember {
            mutableStateOf<ReadLibraryStatus?>(null)
        }
        var showContentTypeDialog by remember { mutableStateOf(false) }

        // INKVERSE: textos fixos em portugues (limite do pacote 75).
        if (selection.isNotEmpty()) {
            Row(
                modifier = Modifier.padding(horizontal = 12.dp, vertical = 4.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                TextButton(onClick = { showContentTypeDialog = true }) {
                    Text("Classificar ${selection.size} selecionada(s)")
                }
            }
        }

        if (showContentTypeDialog) {
            var chosenType by remember { mutableStateOf<ReadContentType?>(ReadContentType.MANGA) }
            AlertDialog(
                onDismissRequest = { showContentTypeDialog = false },
                title = { Text("Formato das obras selecionadas") },
                text = {
                    Column {
                        listOf(
                            ReadContentType.MANGA to "Mangá",
                            ReadContentType.MANHWA to "Manhwa",
                            ReadContentType.MANHUA to "Manhua",
                            ReadContentType.COMIC to "HQ",
                            null to "Automático",
                        ).forEach { (type, label) ->
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                RadioButton(selected = chosenType == type, onClick = { chosenType = type })
                                Text(label)
                            }
                        }
                    }
                },
                confirmButton = {
                    TextButton(
                        onClick = {
                            onSetSelectedContentType(chosenType)
                            showContentTypeDialog = false
                        },
                    ) { Text("Salvar") }
                },
                dismissButton = {
                    TextButton(onClick = { showContentTypeDialog = false }) { Text("Cancelar") }
                },
            )
        }

        if (showPageTabs && categories.isNotEmpty() && (categories.size > 1 || !categories.first().isSystemCategory)) {
            LaunchedEffect(categories) {
                if (categories.size <= pagerState.currentPage) {
                    pagerState.scrollToPage(categories.size - 1)
                }
            }
            LibraryTabs(
                categories = categories,
                pagerState = pagerState,
                getItemCountForCategory = getItemCountForCategory,
                onTabItemClick = {
                    scope.launch {
                        pagerState.animateScrollToPage(it)
                    }
                },
            )
        }

        // INKVERSE overview and format filters are scoped to the selected existing category.
        if (categories.isNotEmpty()) {
            val currentCategory =
                categories[pagerState.currentPage.coerceIn(0, categories.lastIndex)]
            val currentCategoryItems = getItemsForCategory(currentCategory)
            // getItemsForCategory devolve lista nova a cada chamada; chavear pelo
            // conteudo evita remapear a biblioteca inteira a cada recomposicao.
            val entries = remember(currentCategoryItems.size, currentCategoryItems.hashCode()) {
                currentCategoryItems.map {
                    it.libraryManga.toInkverseReadLibraryEntry(ultimoCapitulo = it.ultimoCapitulo)
                }
            }
            // INKVERSE pacote 305: primeiros titulos
            // da categoria aberta traduzem em lote
            // em segundo plano, pelo mesmo tradutor
            // das outras telas.
            TraducaoAutomatica.TraduzirTitulosDaBiblioteca(
                currentCategoryItems.take(160).map {
                    it.libraryManga.manga.title
                },
            )
            // Resumo reutiliza os entries ja memorizados acima; textos fixos
            // em portugues por enquanto (limite do pacote 75).
            val overview = remember(entries) { ReadLibraryOverviewPolicy.summarize(entries) }
            // INKVERSE pacote 188 (v55): contagens de
            // formato e de nao iniciadas memorizadas por
            // categoria; antes cada recomposicao refiltrava
            // a categoria inteira cinco vezes.
            val contagensFormato = remember(entries) {
                ReadLibrarySections.summarize(entries)
                    .associate { it.section to it.itemCount }
            }
            val naoIniciadas = remember(entries) {
                entries.count {
                    it.status == ReadLibraryStatus.NOT_STARTED
                }
            }
            if (entries.isNotEmpty()) {
                Row(
                    modifier = Modifier
                        .horizontalScroll(rememberScrollState())
                        .padding(horizontal = 12.dp, vertical = 8.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    val principal =
                        LocalAppLayout.current == AppLayout.INKVERSE
                    val cartoes: List<Triple<String, String, ImageVector>> =
                        listOf(
                            Triple(
                                "Obras",
                                overview.workCount.toString(),
                                MaterialSymbols.Rounded.Book,
                            ),
                            Triple(
                                "Em andamento",
                                overview.inProgressCount.toString(),
                                MaterialSymbols.Rounded.QueryStats,
                            ),
                            Triple(
                                "Concluídas",
                                overview.completedCount.toString(),
                                MaterialSymbols.Rounded.Check,
                            ),
                            Triple(
                                stringResource(
                                    MR.strings.ink_nao_iniciadas,
                                ),
                                naoIniciadas.toString(),
                                MaterialSymbols.Rounded.Book,
                            ),
                            Triple(
                                "Capítulos",
                                "${overview.readChapterCount}/" +
                                    overview.totalChapterCount,
                                MaterialSymbols.Rounded
                                    .CollectionsBookmark,
                            ),
                            Triple(
                                "Progresso geral",
                                overview.progressPercent
                                    ?.let { "$it%" } ?: "—",
                                MaterialSymbols.Rounded.QueryStats,
                            ),
                        )
                    cartoes.forEachIndexed { indice, (label, value, icone) ->
                        // INKVERSE pacote 183: no layout
                        // principal os cartoes de resumo tem
                        // borda em gradiente e icone, igual
                        // ao print. Pacote 188 (v55): os
                        // quatro primeiros cartoes filtram a
                        // grade de verdade (Obras limpa,
                        // Em andamento, Concluidas e Nao
                        // iniciadas); tocar de novo desfaz.
                        val statusCartao = when (indice) {
                            1 -> ReadLibraryStatus.IN_PROGRESS
                            2 -> ReadLibraryStatus.COMPLETED
                            3 -> ReadLibraryStatus.NOT_STARTED
                            else -> null
                        }
                        val cartaoAtivo = principal && (
                            (
                                indice == 0 &&
                                    selectedStatus == null &&
                                    selectedReadSection ==
                                    ReadLibrarySection.ALL
                                ) ||
                                (
                                    statusCartao != null &&
                                        selectedStatus == statusCartao
                                    )
                            )
                        Surface(
                            modifier = if (principal && indice <= 3) {
                                Modifier.clickable {
                                    if (indice == 0) {
                                        selectedStatus = null
                                        selectedReadSection =
                                            ReadLibrarySection.ALL
                                    } else {
                                        selectedStatus =
                                            if (selectedStatus ==
                                                statusCartao
                                            ) {
                                                null
                                            } else {
                                                statusCartao
                                            }
                                    }
                                }
                            } else {
                                Modifier
                            },
                            shape = MaterialTheme.shapes.large,
                            color = MaterialTheme.colorScheme
                                .surfaceContainerLow,
                            border = if (principal) {
                                BorderStroke(
                                    width = if (cartaoAtivo) {
                                        2.dp
                                    } else {
                                        1.dp
                                    },
                                    brush = Brush.horizontalGradient(
                                        listOf(
                                            Color(0xFF7C3AED),
                                            Color(0xFF06B6D4),
                                        ),
                                    ),
                                )
                            } else {
                                null
                            },
                        ) {
                            // INKVERSE pacote 185 (v53):
                            // icone em circulo neon a
                            // esquerda do numero, igual ao
                            // conceito da Biblioteca.
                            Row(
                                verticalAlignment =
                                Alignment.CenterVertically,
                                modifier = Modifier.padding(
                                    horizontal = 12.dp,
                                    vertical = 10.dp,
                                ),
                            ) {
                                if (principal) {
                                    Box(
                                        modifier = Modifier
                                            .size(40.dp)
                                            .clip(CircleShape)
                                            .background(
                                                brush = Brush
                                                    .horizontalGradient(
                                                        listOf(
                                                            Color(
                                                                0xFF7C3AED,
                                                            ),
                                                            Color(
                                                                0xFF06B6D4,
                                                            ),
                                                        ),
                                                    ),
                                            ),
                                        contentAlignment =
                                        Alignment.Center,
                                    ) {
                                        Icon(
                                            imageVector = icone,
                                            contentDescription = null,
                                            modifier = Modifier
                                                .size(20.dp),
                                            tint = Color.White,
                                        )
                                    }
                                    Spacer(Modifier.width(10.dp))
                                }
                                Column {
                                    Row(
                                        verticalAlignment =
                                        Alignment.CenterVertically,
                                        horizontalArrangement =
                                        Arrangement.spacedBy(6.dp),
                                    ) {
                                        Text(
                                            text = value,
                                            style = MaterialTheme
                                                .typography.titleMedium,
                                            fontWeight = FontWeight.Bold,
                                        )
                                        if (!principal) {
                                            Icon(
                                                imageVector = icone,
                                                contentDescription = null,
                                                modifier = Modifier
                                                    .size(16.dp),
                                                tint = MaterialTheme
                                                    .colorScheme.primary,
                                            )
                                        }
                                    }
                                    Text(
                                        text = label,
                                        style = MaterialTheme
                                            .typography.labelSmall,
                                        color = MaterialTheme
                                            .colorScheme
                                            .onSurfaceVariant,
                                    )
                                }
                            }
                        }
                    }
                }
            }
            if (LocalAppLayout.current == AppLayout.INKVERSE) {
                // INKVERSE pacote 183: formatos em pilula,
                // selecionado em gradiente, igual ao print.
                Row(
                    modifier = Modifier
                        .horizontalScroll(rememberScrollState())
                        .padding(horizontal = 12.dp, vertical = 4.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    ReadLibrarySection.values().forEach { section ->
                        val count = contagensFormato[section] ?: 0
                        val ativo = selectedReadSection == section
                        Box(
                            modifier = Modifier
                                .clip(RoundedCornerShape(50))
                                .then(
                                    if (ativo) {
                                        Modifier.background(
                                            brush = Brush
                                                .horizontalGradient(
                                                    listOf(
                                                        Color(0xFF7C3AED),
                                                        Color(0xFF06B6D4),
                                                    ),
                                                ),
                                        )
                                    } else {
                                        Modifier.background(
                                            MaterialTheme.colorScheme
                                                .surfaceContainerHigh,
                                        )
                                    },
                                )
                                .clickable {
                                    selectedReadSection = section
                                }
                                .padding(
                                    horizontal = 14.dp,
                                    vertical = 8.dp,
                                ),
                        ) {
                            Row(
                                horizontalArrangement =
                                Arrangement.spacedBy(6.dp),
                                verticalAlignment =
                                Alignment.CenterVertically,
                            ) {
                                Text(
                                    text = section.displayName,
                                    style = MaterialTheme
                                        .typography.labelLarge,
                                    fontWeight = if (ativo) {
                                        FontWeight.Bold
                                    } else {
                                        FontWeight.Normal
                                    },
                                    color = if (ativo) {
                                        Color.White
                                    } else {
                                        MaterialTheme.colorScheme
                                            .onSurfaceVariant
                                    },
                                )
                                Text(
                                    text = count.toString(),
                                    style = MaterialTheme
                                        .typography.labelSmall,
                                    color = if (ativo) {
                                        Color.White.copy(alpha = 0.85f)
                                    } else {
                                        MaterialTheme.colorScheme
                                            .onSurfaceVariant
                                    },
                                )
                            }
                        }
                    }
                }
            } else {
                PrimaryScrollableTabRow(
                    selectedTabIndex = ReadLibrarySection.values()
                        .indexOf(selectedReadSection).coerceAtLeast(0),
                    edgePadding = 0.dp,
                ) {
                    ReadLibrarySection.values().forEach { section ->
                        val count = contagensFormato[section] ?: 0
                        Tab(
                            selected = selectedReadSection == section,
                            onClick = { selectedReadSection = section },
                            text = {
                                TabText(
                                    text = section.displayName,
                                    badgeCount = count,
                                )
                            },
                            unselectedContentColor =
                            MaterialTheme.colorScheme.onSurface,
                        )
                    }
                }
            }
        }

        PullRefresh(
            refreshing = isRefreshing,
            enabled = selection.isEmpty(),
            onRefresh = {
                scope.launch {
                    if (!onRefresh()) return@launch
                    // Fake refresh status but hide it after a second as it's a long running task
                    isRefreshing = true
                    delay(1.seconds)
                    isRefreshing = false
                }
            },
        ) {
            LibraryPager(
                state = pagerState,
                contentPadding = PaddingValues(bottom = contentPadding.calculateBottomPadding()),
                hasActiveFilters = hasActiveFilters ||
                    selectedStatus != null ||
                    selectedReadSection != ReadLibrarySection.ALL,
                selection = selection,
                searchQuery = searchQuery,
                onGlobalSearchClicked = onGlobalSearchClicked,
                getCategoryForPage = { page -> categories[page] },
                getDisplayMode = getDisplayMode,
                getColumnsForOrientation = getColumnsForOrientation,
                getItemsForCategory = { category ->
                    val items = getItemsForCategory(category)
                    if (selectedReadSection == ReadLibrarySection.ALL &&
                        selectedStatus == null
                    ) {
                        items
                    } else {
                        // INKVERSE pacote 188 (v55): formato
                        // e status filtram numa passada so,
                        // sem montar lista intermediaria da
                        // categoria inteira.
                        val tipo = selectedReadSection.contentType
                        items.filter { item ->
                            val entry = item.libraryManga
                                .toInkverseReadLibraryEntry(ultimoCapitulo = item.ultimoCapitulo)
                            (
                                tipo == null ||
                                    entry.contentType == tipo
                                ) &&
                                (
                                    selectedStatus == null ||
                                        entry.status == selectedStatus
                                    )
                        }
                    }
                },
                onClickManga = { category, manga ->
                    if (selection.isNotEmpty()) {
                        onToggleSelection(category, manga)
                    } else {
                        onClickManga(manga.manga.id)
                    }
                },
                onLongClickManga = onToggleRangeSelection,
                onClickContinueReading = onContinueReadingClicked,
            )
        }

        LaunchedEffect(pagerState.currentPage) {
            onChangeCurrentPage(pagerState.currentPage)
        }
    }
}

// Textos fixos em portugues por enquanto (limite do pacote 75).
private val ReadLibrarySection.displayName: String
    get() = when (this) {
        ReadLibrarySection.ALL -> "Todos"
        ReadLibrarySection.MANGA -> "Mangás"
        ReadLibrarySection.MANHWA -> "Manhwas"
        ReadLibrarySection.MANHUA -> "Manhuas"
        ReadLibrarySection.COMICS -> "HQs"
    }
