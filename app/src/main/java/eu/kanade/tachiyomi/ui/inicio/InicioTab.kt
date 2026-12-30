package eu.kanade.tachiyomi.ui.inicio

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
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
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.navigation3.runtime.result.LocalResultEventBus
import app.inkverse.feature.home.domain.HomeDashboardPolicy
import dev.zacsweers.metrox.viewmodel.metroViewModel
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.presentation.components.AppBar
import eu.kanade.presentation.history.HistoryUiModel
import eu.kanade.presentation.manga.components.MangaCover
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.cantoCartao
import eu.kanade.presentation.util.formatChapterNumber
import eu.kanade.tachiyomi.R
import eu.kanade.tachiyomi.ui.browse.anime.SecaoAnimesTemporada
import eu.kanade.tachiyomi.ui.browse.anime.SecaoContinuarAssistindo
import eu.kanade.tachiyomi.ui.browse.anime.SecaoQueroAssistirDepois
import eu.kanade.tachiyomi.ui.browse.anime.SecaoSortearEpisodio
import eu.kanade.tachiyomi.ui.history.HistoryViewModel
import eu.kanade.tachiyomi.ui.home.TabEvent
import eu.kanade.tachiyomi.ui.inicio.discovery.SecaoDescoberta
import eu.kanade.tachiyomi.ui.main.MainActivity
import eu.kanade.tachiyomi.ui.reader.ReaderActivity
import eu.kanade.tachiyomi.ui.updates.UpdatesViewModel
import kotlinx.coroutines.flow.collectLatest
import mihon.core.navigation.LocalNavigator
import mihon.core.navigation.MangaRoute
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.domain.history.model.HistoryWithRelations
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.material.Scaffold
import tachiyomi.presentation.core.i18n.stringResource
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Locale

@Composable
fun InicioTab() {
    val layout = LocalAppLayout.current
    val navigator = LocalNavigator.current
    val resultEventBus = LocalResultEventBus.current
    val context = LocalContext.current
    val snackbarHostState = remember { SnackbarHostState() }
    val viewModel = metroViewModel<HistoryViewModel>()

    val updatesViewModel = metroViewModel<UpdatesViewModel>()

    val updatesState by updatesViewModel.state.collectAsStateWithLifecycle()

    val novidades = updatesState.items
        .map { it.update }
        .distinctBy { it.mangaId }
        .take(10)

    val capitulosNovos = updatesState.items.filter { !it.update.read }
    val state by viewModel.state.collectAsStateWithLifecycle()

    val recentes = state.list
        ?.filterIsInstance<HistoryUiModel.Item>()
        ?.map { it.item }
        ?.distinctBy { it.mangaId }
        ?.take(12)

    val dashboard = remember(recentes, capitulosNovos) {
        HomeDashboardPolicy.summarize(
            recentWorkIds = recentes.orEmpty().map { it.mangaId },
            newChapterIds = capitulosNovos.map { it.update.chapterId },
        )
    }

    val continuar = { item: HistoryWithRelations ->
        viewModel.getNextChapterForManga(item.mangaId, item.chapterId)
    }

    Scaffold(
        topBar = {
            AppBar(
                titleContent = {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Image(
                            painter = painterResource(R.drawable.ink_icon),
                            contentDescription = null,
                            modifier = Modifier
                                .size(36.dp)
                                .clip(RoundedCornerShape(10.dp)),
                        )
                        Spacer(Modifier.width(10.dp))
                        Text(
                            text = "INKVERSE",
                            style = MaterialTheme.typography.titleLarge,
                            fontWeight = FontWeight.Bold,
                        )
                    }
                },
            )
        },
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
            val agora = remember { Calendar.getInstance() }

            val saudacao = when (agora.get(Calendar.HOUR_OF_DAY)) {
                in 5..11 -> stringResource(MR.strings.ink_bom_dia)
                in 12..17 -> stringResource(MR.strings.ink_boa_tarde)
                else -> stringResource(MR.strings.ink_boa_noite)
            }

            val dataHoje = remember {
                SimpleDateFormat("EEEE, d 'de' MMMM", Locale("pt", "BR"))
                    .format(agora.time)
                    .replaceFirstChar { it.uppercase() }
            }

            Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                SaudacaoTexto(saudacao)
                Text(
                    text = dataHoje,
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }

            LazyRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                item {
                    OutlinedButton(
                        onClick = { resultEventBus.sendResult<TabEvent>(TabEvent.Library()) },
                    ) {
                        Text(stringResource(MR.strings.ink_biblioteca))
                    }
                }
                item {
                    OutlinedButton(
                        onClick = { resultEventBus.sendResult<TabEvent>(TabEvent.History) },
                    ) {
                        Text(stringResource(MR.strings.ink_historico))
                    }
                }
                item {
                    OutlinedButton(
                        onClick = { resultEventBus.sendResult<TabEvent>(TabEvent.Browse()) },
                    ) {
                        Text(stringResource(MR.strings.ink_navegar))
                    }
                }
                item {
                    OutlinedButton(
                        onClick = { resultEventBus.sendResult<TabEvent>(TabEvent.Updates) },
                    ) {
                        Text(stringResource(MR.strings.ink_atualizacoes))
                    }
                }
            }

            SecaoDescoberta()

            SecaoContinuarAssistindo()

            SecaoQueroAssistirDepois()

            SecaoSortearEpisodio()

            SecaoAnimesTemporada(
                onBuscar = { titulo ->
                    resultEventBus.sendResult<TabEvent>(
                        TabEvent.AnimeSearchQuery(titulo),
                    )
                },
            )

            val destaque = recentes?.firstOrNull()
            if (destaque != null) {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(layout.cantoCartao),
                    colors = CardDefaults.cardColors(
                        containerColor = MaterialTheme.colorScheme.surfaceContainerLow,
                    ),
                    border = if (layout == AppLayout.INKVERSE) {
                        BorderStroke(
                            width = 1.dp,
                            brush = Brush.horizontalGradient(
                                listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                            ),
                        )
                    } else {
                        null
                    },
                ) {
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
                                text = stringResource(MR.strings.ink_ultima_leitura),
                                style = MaterialTheme.typography.labelLarge,
                                color = MaterialTheme.colorScheme.primary,
                            )
                            Text(
                                text = destaque.title,
                                style = MaterialTheme.typography.titleLarge,
                                maxLines = 3,
                                overflow = TextOverflow.Ellipsis,
                            )
                            Text(
                                text = "Você parou no capítulo " +
                                    formatChapterNumber(destaque.chapterNumber),
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                            Button(
                                onClick = { continuar(destaque) },
                                colors = ButtonDefaults.buttonColors(
                                    containerColor = Color.Transparent,
                                ),
                                contentPadding = PaddingValues(),
                                modifier = Modifier.background(
                                    brush = Brush.horizontalGradient(
                                        listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                                    ),
                                    shape = RoundedCornerShape(50),
                                ),
                            ) {
                                Text(
                                    text = stringResource(MR.strings.ink_continuar),
                                    color = Color.White,
                                    modifier = Modifier.padding(
                                        horizontal = 20.dp,
                                        vertical = 10.dp,
                                    ),
                                )
                            }
                        }
                    }
                }
                if ((recentes?.size ?: 0) > 1) {
                    Text(stringResource(MR.strings.ink_continue_lendo), style = MaterialTheme.typography.titleMedium)
                    LazyRow(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                        items(recentes.orEmpty().drop(1), key = { it.mangaId }) { item ->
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
                }
            } else if (recentes != null) {
                Text(
                    stringResource(MR.strings.ink_seu_proximo_universo_comeca_aqui),
                    style = MaterialTheme.typography.headlineMedium,
                )
                Text(stringResource(MR.strings.ink_leia_um_quadrinho_e_ele))
                Button(onClick = { resultEventBus.sendResult<TabEvent>(TabEvent.Library()) }) {
                    Text(stringResource(MR.strings.ink_abrir_a_biblioteca))
                }
            }
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    text = stringResource(MR.strings.ink_novidades_pra_voce),
                    style = MaterialTheme.typography.titleMedium,
                    modifier = Modifier.weight(1f),
                )
                TextButton(
                    onClick = { resultEventBus.sendResult<TabEvent>(TabEvent.Updates) },
                ) {
                    Text(stringResource(MR.strings.ink_ver_tudo))
                }
            }

            if (novidades.isEmpty()) {
                Text(
                    text = stringResource(MR.strings.ink_nenhum_capitulo_novo_por_aqui),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            } else {
                LazyRow(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    items(novidades, key = { it.mangaId }) { item ->
                        Column(modifier = Modifier.width(110.dp)) {
                            MangaCover.Book(
                                data = item.coverData,
                                modifier = Modifier.fillMaxWidth(),
                                onClick = { navigator.push(MangaRoute(item.mangaId)) },
                            )
                            Text(
                                text = item.mangaTitle,
                                style = MaterialTheme.typography.bodySmall,
                                maxLines = 2,
                                overflow = TextOverflow.Ellipsis,
                            )
                            Text(
                                text = item.chapterName,
                                style = MaterialTheme.typography.labelSmall,
                                color = MaterialTheme.colorScheme.primary,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                    }
                }
            }

            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(layout.cantoCartao),
                colors = CardDefaults.cardColors(
                    containerColor = MaterialTheme.colorScheme.surfaceContainerLow,
                ),
                border = if (layout == AppLayout.INKVERSE) {
                    BorderStroke(
                        width = 1.dp,
                        brush = Brush.horizontalGradient(
                            listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                        ),
                    )
                } else {
                    null
                },
            ) {
                Column(
                    modifier = Modifier.padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(6.dp),
                ) {
                    Text(
                        text = stringResource(MR.strings.ink_seu_universo),
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.Bold,
                    )
                    Text(
                        text = "${dashboard.recentlyReadWorkCount} obras acessadas recentemente · " +
                            "${dashboard.newChapterCount} capítulos novos esperando",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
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
