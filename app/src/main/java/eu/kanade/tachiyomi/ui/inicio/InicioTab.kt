package eu.kanade.tachiyomi.ui.inicio

import android.graphics.BitmapFactory
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.minimumInteractiveComponentSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.navigation3.runtime.result.LocalResultEventBus
import app.inkverse.feature.home.HomeContentItem
import app.inkverse.feature.home.HomeContentSection
import app.inkverse.feature.home.HomeDestination
import app.inkverse.feature.home.domain.HomeContentState
import app.inkverse.feature.home.domain.HomeDashboardPolicy
import app.inkverse.feature.home.domain.HomeDashboardSummary
import app.inkverse.feature.home.domain.HomePresentationPolicy
import dev.zacsweers.metrox.viewmodel.metroViewModel
import eu.kanade.domain.ui.HomeConfig
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.presentation.components.AppBar
import eu.kanade.presentation.history.HistoryUiModel
import eu.kanade.presentation.manga.components.MangaCover
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.cantoCartao
import eu.kanade.presentation.theme.espacamentoGrade
import eu.kanade.presentation.theme.espacamentoSecoes
import eu.kanade.presentation.theme.gradienteDestaque
import eu.kanade.presentation.theme.gradienteHeroi
import eu.kanade.presentation.theme.larguraCapaFileira
import eu.kanade.presentation.util.formatChapterNumber
import eu.kanade.tachiyomi.R
import eu.kanade.tachiyomi.ui.browse.anime.SecaoAnimesTemporada
import eu.kanade.tachiyomi.ui.browse.anime.SecaoQueroAssistirDepois
import eu.kanade.tachiyomi.ui.browse.anime.SecaoSortearEpisodio
import eu.kanade.tachiyomi.ui.browse.anime.modoAnonimoAtivo
import eu.kanade.tachiyomi.ui.history.HistoryViewModel
import eu.kanade.tachiyomi.ui.home.TabEvent
import eu.kanade.tachiyomi.ui.inicio.continuefeed.SecaoContinuarUnificado
import eu.kanade.tachiyomi.ui.inicio.discovery.LeituraRecenteInicio
import eu.kanade.tachiyomi.ui.inicio.discovery.RecomendacaoInicio
import eu.kanade.tachiyomi.ui.inicio.discovery.RecomendacoesInicioViewModel
import eu.kanade.tachiyomi.ui.inicio.discovery.SecaoDescoberta
import eu.kanade.tachiyomi.ui.main.MainActivity
import eu.kanade.tachiyomi.ui.reader.ReaderActivity
import eu.kanade.tachiyomi.ui.updates.UpdatesViewModel
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.launch
import mihon.app.di.appGraph
import mihon.core.designsystem.utils.LarguraConteudoTablet
import mihon.core.designsystem.utils.isExpandedWidthWindow
import mihon.core.navigation.BuscaUnificadaRoute
import mihon.core.navigation.LocalNavigator
import mihon.core.navigation.MangaRoute
import mihon.core.navigation.UpcomingRoute
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Book
import mihon.icons.materialsymbols.rounded.Bookmark
import mihon.icons.materialsymbols.rounded.CalendarMonth
import mihon.icons.materialsymbols.rounded.Favorite
import mihon.icons.materialsymbols.rounded.KeyboardArrowRight
import mihon.icons.materialsymbols.rounded.Notifications
import mihon.icons.materialsymbols.rounded.RocketLaunch
import mihon.icons.materialsymbols.rounded.Schedule
import mihon.icons.materialsymbols.rounded.Search
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.domain.history.model.HistoryWithRelations
import tachiyomi.domain.updates.model.UpdatesWithRelations
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.material.Scaffold
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.util.collectAsState
import java.io.File
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Locale

@Composable
fun InicioTab() {
    val layout = LocalAppLayout.current
    // INKVERSE pacote 167: tablet/celular deitado aproveita a
    // largura com secoes lado a lado; celular em pe fica igual.
    val telaLarga = isExpandedWidthWindow()
    val navigator = LocalNavigator.current
    val resultEventBus = LocalResultEventBus.current
    val context = LocalContext.current
    val snackbarHostState = remember { SnackbarHostState() }
    val viewModel = metroViewModel<HistoryViewModel>()

    val updatesViewModel = metroViewModel<UpdatesViewModel>()

    val updatesState by updatesViewModel.state.collectAsStateWithLifecycle()

    // INKVERSE pacote 271: derivacoes memorizadas
    // pela lista de origem; sem isso, cada
    // recomposicao refiltrava e gerava lista nova,
    // redisparando o efeito das recomendacoes.
    val novidades = remember(updatesState.items) {
        updatesState.items
            .map { it.update }
            .distinctBy { it.mangaId }
            .take(10)
    }

    val capitulosNovos = remember(updatesState.items) {
        updatesState.items.filter { !it.update.read }
    }
    val state by viewModel.state.collectAsStateWithLifecycle()

    val recentes = remember(state.list) {
        state.list
            ?.filterIsInstance<HistoryUiModel.Item>()
            ?.map { it.item }
            ?.distinctBy { it.mangaId }
            ?.take(12)
    }

    val dashboard = remember(recentes, capitulosNovos) {
        HomeDashboardPolicy.summarize(
            recentWorkIds = recentes.orEmpty().map { it.mangaId },
            newChapterIds = capitulosNovos.map { it.update.chapterId },
        )
    }

    // INKVERSE pacote 187 (v54): recomendacoes inteligentes
    // no layout principal. O perfil vem do historico real
    // dele (leitura e anime assistido) e ranqueia as
    // novidades da secao Para voce, sem repetir o Continuar.
    val recomendacoesViewModel =
        metroViewModel<RecomendacoesInicioViewModel>()
    val recomendacoesState by recomendacoesViewModel.state
        .collectAsStateWithLifecycle()
    val idsNovidades = remember(novidades) {
        novidades.map { it.mangaId }
    }
    val leiturasRecentes = remember(recentes) {
        recentes.orEmpty().map { item ->
            LeituraRecenteInicio(
                mangaId = item.mangaId,
                lidoEmMs = item.readAt
                    ?.toEpochMilliseconds() ?: 0L,
            )
        }
    }
    LaunchedEffect(idsNovidades, leiturasRecentes, layout) {
        if (layout == AppLayout.INKVERSE) {
            recomendacoesViewModel.atualizar(
                candidatosIds = idsNovidades,
                recentes = leiturasRecentes,
                anonimo = modoAnonimoAtivo(context),
            )
        }
    }

    Scaffold(
        topBar = {
            if (layout == AppLayout.INKVERSE || telaLarga) {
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
                            // INKVERSE pacote 186: cabecalho
                            // so com o nome, sem lema.
                            Text(
                                text = "INKVERSE",
                                style = MaterialTheme
                                    .typography.titleLarge,
                                fontWeight = FontWeight.Bold,
                                fontStyle = FontStyle.Italic,
                            )
                        }
                    },
                    // INKVERSE pacote 183: topo do layout
                    // principal igual ao print: avatar,
                    // sino de atualizacoes e lupa.
                    actions = {
                        if (layout == AppLayout.INKVERSE) {
                            val fotoPerfil = remember {
                                val arquivo = File(
                                    context.filesDir,
                                    "avatar_inkverse.jpg",
                                )
                                if (arquivo.exists()) {
                                    // INKVERSE pacote 271:
                                    // decodifica ja reduzido
                                    // pro tamanho de exibicao
                                    // (34dp), nao a foto
                                    // inteira na thread da
                                    // tela.
                                    runCatching {
                                        val limites =
                                            BitmapFactory.Options()
                                                .apply {
                                                    inJustDecodeBounds =
                                                        true
                                                }
                                        BitmapFactory.decodeFile(
                                            arquivo.absolutePath,
                                            limites,
                                        )
                                        var amostra = 1
                                        while (
                                            limites.outWidth /
                                            (amostra * 2) >= 128 &&
                                            limites.outHeight /
                                            (amostra * 2) >= 128
                                        ) {
                                            amostra *= 2
                                        }
                                        BitmapFactory.decodeFile(
                                            arquivo.absolutePath,
                                            BitmapFactory.Options()
                                                .apply {
                                                    inSampleSize =
                                                        amostra
                                                },
                                        )
                                    }.getOrNull()
                                } else {
                                    null
                                }
                            }
                            val nomePerfil = stringResource(
                                MR.strings.ink_a11y_perfil,
                            )
                            val modificadorAvatar = Modifier
                                .minimumInteractiveComponentSize()
                                .semantics {
                                    role = Role.Button
                                    contentDescription = nomePerfil
                                }
                                .size(34.dp)
                                .clip(CircleShape)
                                .border(
                                    width = 2.dp,
                                    brush = Brush.horizontalGradient(
                                        layout.gradienteDestaque,
                                    ),
                                    shape = CircleShape,
                                )
                                .clickable {
                                    resultEventBus.sendResult<TabEvent>(
                                        TabEvent.More(false),
                                    )
                                }
                            if (fotoPerfil != null) {
                                Image(
                                    bitmap = fotoPerfil.asImageBitmap(),
                                    contentDescription = null,
                                    contentScale = ContentScale.Crop,
                                    modifier = modificadorAvatar,
                                )
                            } else {
                                Image(
                                    painter = painterResource(
                                        R.drawable.ink_icon,
                                    ),
                                    contentDescription = null,
                                    modifier = modificadorAvatar,
                                )
                            }
                            IconButton(
                                onClick = {
                                    resultEventBus.sendResult<TabEvent>(
                                        TabEvent.Updates,
                                    )
                                },
                            ) {
                                Icon(
                                    imageVector =
                                    MaterialSymbols.Rounded.Notifications,
                                    contentDescription = stringResource(
                                        MR.strings.ink_atualizacoes,
                                    ),
                                )
                            }
                            IconButton(
                                onClick = {
                                    navigator.push(BuscaUnificadaRoute())
                                },
                            ) {
                                Icon(
                                    imageVector =
                                    MaterialSymbols.Rounded.Search,
                                    contentDescription = stringResource(
                                        MR.strings.ink_buscar,
                                    ),
                                )
                            }
                        }
                    },
                )
            }
        },
        snackbarHost = { SnackbarHost(snackbarHostState) },
    ) { contentPadding ->
        Box(
            modifier = Modifier
                .fillMaxSize()
                .background(Brush.verticalGradient(layout.gradienteHeroi))
                .padding(contentPadding),
            contentAlignment = Alignment.TopCenter,
        ) {
            if (!telaLarga && layout == AppLayout.KOTOTORO) {
                InicioKototoro(
                    onBuscar = { titulo ->
                        navigator.push(BuscaUnificadaRoute(titulo, 1))
                    },
                    onPesquisar = {
                        navigator.push(BuscaUnificadaRoute())
                    },
                    onExplorar = {
                        resultEventBus.sendResult<TabEvent>(
                            TabEvent.Browse(),
                        )
                    },
                    onMais = {
                        resultEventBus.sendResult<TabEvent>(
                            TabEvent.More(false),
                        )
                    },
                    onHistorico = {
                        resultEventBus.sendResult<TabEvent>(
                            TabEvent.History,
                        )
                    },
                    onBiblioteca = {
                        resultEventBus.sendResult<TabEvent>(
                            TabEvent.Library(),
                        )
                    },
                    rodape = {
                        SecaoNovidadesInicio(
                            novidades = novidades,
                            layout = layout,
                            onVerTudo = {
                                resultEventBus.sendResult<TabEvent>(
                                    TabEvent.Updates,
                                )
                            },
                            onAbrirManga = { mangaId ->
                                navigator.push(MangaRoute(mangaId))
                            },
                        )
                        CartaoSeuUniversoInicio(
                            dashboard = dashboard,
                            layout = layout,
                        )
                    },
                )
            } else if (!telaLarga && layout != AppLayout.INKVERSE) {
                InicioStreaming(
                    layout = layout,
                    onBuscar = { titulo ->
                        navigator.push(BuscaUnificadaRoute(titulo, 1))
                    },
                    onPesquisar = {
                        navigator.push(BuscaUnificadaRoute())
                    },
                    rodape = {
                        SecaoNovidadesInicio(
                            novidades = novidades,
                            layout = layout,
                            onVerTudo = {
                                resultEventBus.sendResult<TabEvent>(
                                    TabEvent.Updates,
                                )
                            },
                            onAbrirManga = { mangaId ->
                                navigator.push(MangaRoute(mangaId))
                            },
                        )
                        CartaoSeuUniversoInicio(
                            dashboard = dashboard,
                            layout = layout,
                        )
                    },
                )
            } else {
                Column(
                    modifier = Modifier
                        .widthIn(
                            max = if (telaLarga) {
                                LarguraConteudoTablet
                            } else {
                                Dp.Unspecified
                            },
                        )
                        .fillMaxSize()
                        .verticalScroll(rememberScrollState())
                        .padding(
                            horizontal = if (telaLarga) 24.dp else 12.dp,
                            vertical = 8.dp,
                        ),
                    verticalArrangement = Arrangement.spacedBy(layout.espacamentoSecoes),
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

                    Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        SaudacaoTexto(saudacao)
                        Text(
                            text = dataHoje,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }

                    if (telaLarga) {
                        Row(
                            horizontalArrangement = Arrangement.spacedBy(20.dp),
                            verticalAlignment = Alignment.Top,
                        ) {
                            Column(
                                modifier = Modifier.weight(1.35f),
                                verticalArrangement = Arrangement.spacedBy(
                                    layout.espacamentoSecoes,
                                ),
                            ) {
                                SecaoDescoberta(
                                    estiloPrincipal =
                                    layout == AppLayout.INKVERSE,
                                )
                                SecaoContinuarUnificado(
                                    onVerTudo =
                                    if (layout == AppLayout.INKVERSE) {
                                        {
                                            resultEventBus
                                                .sendResult<TabEvent>(
                                                    TabEvent.History,
                                                )
                                        }
                                    } else {
                                        null
                                    },
                                )
                                SecaoAnimesTemporada(
                                    onBuscar = { titulo ->
                                        navigator.push(
                                            BuscaUnificadaRoute(titulo, 1),
                                        )
                                    },
                                )
                            }
                            Column(
                                modifier = Modifier.weight(1f),
                                verticalArrangement = Arrangement.spacedBy(
                                    layout.espacamentoSecoes,
                                ),
                            ) {
                                SecaoQueroAssistirDepois()
                                SecaoSortearEpisodio()
                                if (recentes != null && recentes.isEmpty() &&
                                    novidades.isEmpty()
                                ) {
                                    BlocoComecarAqui(
                                        onAbrirBiblioteca = {
                                            resultEventBus.sendResult<TabEvent>(
                                                TabEvent.Library(),
                                            )
                                        },
                                    )
                                }
                                SecaoNovidadesInicio(
                                    novidades = novidades,
                                    layout = layout,
                                    recomendacoes =
                                    recomendacoesState.recomendacoes,
                                    generosTop =
                                    recomendacoesState.generosTop,
                                    excluirIds = leiturasRecentes
                                        .map { it.mangaId }.toSet(),
                                    onVerTudo = {
                                        resultEventBus.sendResult<TabEvent>(
                                            TabEvent.Updates,
                                        )
                                    },
                                    onAbrirManga = { mangaId ->
                                        navigator.push(MangaRoute(mangaId))
                                    },
                                )
                                CartaoSeuUniversoInicio(
                                    dashboard = dashboard,
                                    layout = layout,
                                )
                            }
                        }
                    } else {
                        // INKVERSE pacote 183: chips do print
                        // (Todos/Mangas/Quadrinhos/Animes/
                        // Favoritos/Novidades) filtrando as
                        // secoes do Inicio no layout principal.
                        var filtroInicio by remember {
                            mutableIntStateOf(0)
                        }
                        val principal = layout == AppLayout.INKVERSE
                        val mostrarBusca = !principal ||
                            filtroInicio in listOf(0, 1, 2)
                        val mostrarContinuar = !principal ||
                            filtroInicio != 5
                        val mostrarTemporada = !principal ||
                            filtroInicio in listOf(0, 3, 5)
                        val mostrarDepois = !principal ||
                            filtroInicio in listOf(0, 3, 4)
                        val mostrarSortear = !principal ||
                            filtroInicio in listOf(0, 3)
                        val mostrarNovidades = !principal ||
                            filtroInicio in listOf(0, 1, 2, 5)
                        // INKVERSE pacote 232 (Etapa 7):
                        // Home configuravel no layout
                        // principal; padrao = prints.
                        val uiPrefsInicio = remember {
                            context.appGraph.uiPreferences
                        }
                        val ordemSecoesSalva by uiPrefsInicio
                            .homeSectionsOrder.collectAsState()
                        val ocultasSecoesSalva by uiPrefsInicio
                            .homeSectionsHidden.collectAsState()
                        val ordemAtalhosSalva by uiPrefsInicio
                            .homeShortcutsOrder.collectAsState()
                        val ocultosAtalhosSalva by uiPrefsInicio
                            .homeShortcutsHidden.collectAsState()
                        val ordemSecoes = if (principal) {
                            HomeConfig.ordem(
                                ordemSecoesSalva,
                                HomeConfig.secoesPadrao,
                            )
                        } else {
                            HomeConfig.secoesPadrao
                        }
                        val ocultasSecoes = if (principal) {
                            HomeConfig.ocultos(
                                ocultasSecoesSalva,
                                HomeConfig.secoesPadrao,
                            )
                        } else {
                            emptySet()
                        }
                        val ordemAtalhos = HomeConfig.ordem(
                            ordemAtalhosSalva,
                            HomeConfig.atalhosPadrao,
                        )
                        val ocultosAtalhos = HomeConfig.ocultos(
                            ocultosAtalhosSalva,
                            HomeConfig.atalhosPadrao,
                        )
                        ordemSecoes
                            .filter { it !in ocultasSecoes }
                            .forEach { secaoInicio ->
                                when (secaoInicio) {
                                    "banner" -> {
                                        if (principal && filtroInicio == 0) {
                                            BannerEmAltaInicio(
                                                recentes = recentes.orEmpty(),
                                                destaques = novidades,
                                                onContinuarLendo = { mangaId, chapterId ->
                                                    context.startActivity(
                                                        ReaderActivity.newIntent(
                                                            context,
                                                            mangaId,
                                                            chapterId,
                                                        ),
                                                    )
                                                },
                                            )
                                        }
                                    }
                                    "atalhos" -> {
                                        if (principal && filtroInicio == 0) {
                                            AtalhosInicio(
                                                ordem = ordemAtalhos,
                                                ocultos = ocultosAtalhos,
                                                onMangas = {
                                                    resultEventBus
                                                        .sendResult<TabEvent>(
                                                            TabEvent.Library(),
                                                        )
                                                },
                                                onAnimes = {
                                                    resultEventBus
                                                        .sendResult<TabEvent>(
                                                            TabEvent.Browse(),
                                                        )
                                                },
                                                onFavoritos = {
                                                    resultEventBus
                                                        .sendResult<TabEvent>(
                                                            TabEvent.Library(),
                                                        )
                                                },
                                                onHistorico = {
                                                    resultEventBus
                                                        .sendResult<TabEvent>(
                                                            TabEvent.History,
                                                        )
                                                },
                                                onCalendario = {
                                                    navigator.push(UpcomingRoute)
                                                },
                                            )
                                        }
                                    }
                                    "descoberta" -> {
                                        SecaoDescoberta(
                                            mostrarBusca = mostrarBusca,
                                            estiloPrincipal = principal,
                                            abaixoDoCampo = {
                                                if (principal) {
                                                    ChipsFiltroInicio(
                                                        selecionado = filtroInicio,
                                                        onSelecionar = {
                                                            filtroInicio = it
                                                        },
                                                    )
                                                }
                                            },
                                        )
                                    }
                                    "continuar" -> {
                                        if (mostrarContinuar) {
                                            SecaoContinuarUnificado(
                                                filtroMidia = when {
                                                    !principal -> null
                                                    filtroInicio in listOf(1, 2) -> 0
                                                    filtroInicio == 3 -> 1
                                                    else -> null
                                                },
                                                onVerTudo = if (principal) {
                                                    {
                                                        resultEventBus
                                                            .sendResult<TabEvent>(
                                                                TabEvent.History,
                                                            )
                                                    }
                                                } else {
                                                    null
                                                },
                                            )
                                        }
                                    }
                                    "temporada" -> {
                                        if (mostrarTemporada) {
                                            SecaoAnimesTemporada(
                                                onBuscar = { titulo ->
                                                    navigator.push(
                                                        BuscaUnificadaRoute(titulo, 1),
                                                    )
                                                },
                                            )
                                        }
                                    }
                                    "depois" -> {
                                        if (mostrarDepois) {
                                            SecaoQueroAssistirDepois()
                                        }
                                    }
                                    "sortear" -> {
                                        if (mostrarSortear) {
                                            SecaoSortearEpisodio()
                                        }
                                    }
                                    "novidades" -> {
                                        if (recentes != null && recentes.isEmpty() &&
                                            novidades.isEmpty()
                                        ) {
                                            BlocoComecarAqui(
                                                onAbrirBiblioteca = {
                                                    resultEventBus.sendResult<TabEvent>(
                                                        TabEvent.Library(),
                                                    )
                                                },
                                            )
                                        }

                                        if (mostrarNovidades) {
                                            SecaoNovidadesInicio(
                                                novidades = novidades,
                                                layout = layout,
                                                recomendacoes =
                                                recomendacoesState.recomendacoes,
                                                generosTop =
                                                recomendacoesState.generosTop,
                                                excluirIds = leiturasRecentes
                                                    .map { it.mangaId }.toSet(),
                                                onVerTudo = {
                                                    resultEventBus
                                                        .sendResult<TabEvent>(
                                                            TabEvent.Updates,
                                                        )
                                                },
                                                onAbrirManga = { mangaId ->
                                                    navigator.push(
                                                        MangaRoute(mangaId),
                                                    )
                                                },
                                            )
                                        }
                                    }
                                    "universo" -> {
                                        CartaoSeuUniversoInicio(
                                            dashboard = dashboard,
                                            layout = layout,
                                        )
                                    }
                                    "descubra" -> {
                                        if (principal) {
                                            CartaoDescubraInicio(
                                                onExplorar = {
                                                    resultEventBus
                                                        .sendResult<TabEvent>(
                                                            TabEvent.Browse(),
                                                        )
                                                },
                                            )
                                        }
                                    }
                                }
                            }
                    }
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

// INKVERSE pacote 167: blocos do Inicio extraidos pra serem
// usados na coluna unica do celular e lado a lado no tablet,
// sem duplicar o desenho.
@Composable
private fun BlocoComecarAqui(onAbrirBiblioteca: () -> Unit) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Column(modifier = Modifier.weight(1f)) {
            Text(
                stringResource(
                    MR.strings.ink_seu_proximo_universo_comeca_aqui,
                ),
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.Bold,
            )
            Text(
                stringResource(MR.strings.ink_leia_um_quadrinho_e_ele),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        TextButton(onClick = onAbrirBiblioteca) {
            Text(stringResource(MR.strings.ink_abrir_a_biblioteca))
        }
    }
}

@Composable
private fun SecaoNovidadesInicio(
    novidades: List<UpdatesWithRelations>,
    layout: AppLayout,
    onVerTudo: () -> Unit,
    onAbrirManga: (Long) -> Unit,
    recomendacoes: List<RecomendacaoInicio> = emptyList(),
    generosTop: List<String> = emptyList(),
    excluirIds: Set<Long> = emptySet(),
) {
    // INKVERSE pacote 187 (v54): no layout principal, a
    // secao Para voce mostra primeiro as novidades
    // ranqueadas pelo perfil de generos dele e depois o
    // resto, sem repetir o que ja esta no Continuar. Sem
    // perfil (primeiro uso ou modo anonimo), ordem normal.
    val principal = layout == AppLayout.INKVERSE
    val generosPorManga = recomendacoes.associate {
        it.mangaId to it.generosCombinados
    }
    val ordenadas = if (principal && recomendacoes.isNotEmpty()) {
        val porId = novidades.associateBy { it.mangaId }
        val ranqueadas = recomendacoes.mapNotNull { porId[it.mangaId] }
        val resto = novidades.filter {
            it.mangaId !in generosPorManga && it.mangaId !in excluirIds
        }
        (ranqueadas + resto).ifEmpty { novidades }
    } else {
        novidades
    }
    // INKVERSE pacote 218: a secao consome a
    // HomePresentation (pacote 149) de verdade. A
    // politica so normaliza o que ja ia pra tela (sem
    // duplicado, sem titulo em branco, limite por
    // secao); ordem, ranking, visual e toques sao os
    // mesmos, e o estado vazio vem da apresentacao.
    val apresentacao = remember(ordenadas) {
        HomePresentationPolicy.prepare(
            listOf(
                HomeContentSection(
                    id = "para-voce",
                    title = "Para voce",
                    items = ordenadas.map { item ->
                        HomeContentItem(
                            id = item.mangaId.toString(),
                            title = item.mangaTitle,
                            subtitle = item.chapterName,
                            destination = HomeDestination.READ,
                        )
                    },
                ),
            ),
        )
    }
    val exibidas = remember(ordenadas, apresentacao) {
        val porId = ordenadas.associateBy { it.mangaId }
        apresentacao.sections.firstOrNull()?.items
            .orEmpty()
            .mapNotNull { porId[it.id.toLongOrNull()] }
    }
    Column(
        verticalArrangement = Arrangement.spacedBy(
            layout.espacamentoSecoes,
        ),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(
                text = if (layout == AppLayout.INKVERSE) {
                    stringResource(MR.strings.ink_para_voce)
                } else {
                    stringResource(MR.strings.ink_novidades_pra_voce)
                },
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                modifier = Modifier.weight(1f),
            )
            TextButton(onClick = onVerTudo) {
                Text(
                    stringResource(
                        if (layout == AppLayout.INKVERSE) {
                            MR.strings.ink_ver_mais
                        } else {
                            MR.strings.ink_ver_tudo
                        },
                    ),
                )
                if (layout == AppLayout.INKVERSE) {
                    Icon(
                        imageVector = MaterialSymbols
                            .Rounded.KeyboardArrowRight,
                        contentDescription = null,
                        modifier = Modifier.size(18.dp),
                    )
                }
            }
        }
        if (principal && generosTop.isNotEmpty()) {
            Text(
                text = stringResource(
                    MR.strings.ink_baseado_no_que_voce_le,
                ) + " " + generosTop.joinToString(", "),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        if (apresentacao.state == HomeContentState.EMPTY) {
            Text(
                text = stringResource(
                    MR.strings.ink_nenhum_capitulo_novo_por_aqui,
                ),
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        } else {
            LazyRow(
                horizontalArrangement = Arrangement.spacedBy(
                    layout.espacamentoGrade,
                ),
            ) {
                items(exibidas, key = { it.mangaId }) { item ->
                    Column(
                        modifier = Modifier.width(
                            layout.larguraCapaFileira,
                        ),
                    ) {
                        Box {
                            MangaCover.Book(
                                data = item.coverData,
                                modifier = Modifier.fillMaxWidth(),
                                onClick = {
                                    onAbrirManga(item.mangaId)
                                },
                            )
                            if (layout == AppLayout.INKVERSE) {
                                Box(
                                    modifier = Modifier
                                        .align(Alignment.TopEnd)
                                        .padding(6.dp)
                                        .size(28.dp)
                                        .clip(RoundedCornerShape(8.dp))
                                        .background(
                                            Color.Black
                                                .copy(alpha = 0.55f),
                                        ),
                                    contentAlignment =
                                    Alignment.Center,
                                ) {
                                    Icon(
                                        imageVector = MaterialSymbols
                                            .Rounded.Bookmark,
                                        contentDescription = null,
                                        tint = Color.White,
                                        modifier = Modifier.size(16.dp),
                                    )
                                }
                            }
                        }
                        Text(
                            text = item.mangaTitle,
                            style = MaterialTheme.typography.bodySmall,
                            maxLines = 2,
                            overflow = TextOverflow.Ellipsis,
                        )
                        Text(
                            text = generosPorManga[item.mangaId]
                                ?.takeIf { it.isNotEmpty() }
                                ?.joinToString(" \u00b7 ")
                                ?: item.chapterName,
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.primary,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun CartaoSeuUniversoInicio(
    dashboard: HomeDashboardSummary,
    layout: AppLayout,
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(layout.cantoCartao),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceContainerLow,
        ),
        border = BorderStroke(
            width = 1.dp,
            brush = Brush.horizontalGradient(layout.gradienteDestaque),
        ),
    ) {
        Column(
            modifier = Modifier.padding(12.dp),
            verticalArrangement = Arrangement.spacedBy(4.dp),
        ) {
            Text(
                text = stringResource(MR.strings.ink_seu_universo),
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.Bold,
            )
            Text(
                text = "${dashboard.recentlyReadWorkCount} obras " +
                    "acessadas recentemente \u00b7 " +
                    "${dashboard.newChapterCount} capítulos novos " +
                    "esperando",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }
}

// INKVERSE pacote 183: chips de filtro do Inicio no layout
// principal, selecionado em gradiente roxo/ciano como no print.
@Composable
private fun ChipsFiltroInicio(
    selecionado: Int,
    onSelecionar: (Int) -> Unit,
) {
    val rotulos = listOf(
        stringResource(MR.strings.ink_todos),
        stringResource(MR.strings.ink_mangas),
        stringResource(MR.strings.ink_quadrinhos),
        stringResource(MR.strings.ink_animes),
        stringResource(MR.strings.ink_favoritos),
        stringResource(MR.strings.ink_novidades),
    )
    LazyRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        items(rotulos.size) { indice ->
            val ativo = indice == selecionado
            Box(
                modifier = Modifier
                    .clip(RoundedCornerShape(50))
                    .then(
                        if (ativo) {
                            Modifier.background(
                                brush = Brush.horizontalGradient(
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
                    .semantics(mergeDescendants = true) {
                        role = Role.Tab
                        selected = ativo
                    }
                    .clickable { onSelecionar(indice) }
                    .padding(horizontal = 16.dp, vertical = 8.dp),
            ) {
                Text(
                    text = rotulos[indice],
                    style = MaterialTheme.typography.labelLarge,
                    fontWeight = if (ativo) {
                        FontWeight.Bold
                    } else {
                        FontWeight.Normal
                    },
                    color = if (ativo) {
                        Color.White
                    } else {
                        MaterialTheme.colorScheme.onSurfaceVariant
                    },
                )
            }
        }
    }
}

private data class ItemBannerInicio(
    val chave: String,
    val mangaId: Long,
    val chapterId: Long,
    val titulo: String,
    val capitulo: Double,
    val coverData: tachiyomi.domain.manga.model.MangaCover,
)

// INKVERSE pacote 185 (v53): banner Em alta do conceito,
// com capa e titulo reais do manga que ele esta lendo.
// A lista vem do historico reativo: leu um manga novo,
// o banner troca sozinho pro mais recente ao voltar pro
// Inicio, sem reiniciar o app (a chave do remember
// volta o carrossel pro primeiro item). Os pontinhos
// trocam entre os recentes de verdade e o botao abre o
// capitulo de onde ele parou. Sem arte de terceiros
// embutida no app.
@Composable
private fun BannerEmAltaInicio(
    recentes: List<HistoryWithRelations>,
    destaques: List<UpdatesWithRelations>,
    onContinuarLendo: (Long, Long) -> Unit,
) {
    // Sem leitura em andamento, o banner cai pras
    // novidades reais da biblioteca dele; sem nenhuma
    // das duas, ele simplesmente nao aparece.
    val itens = if (recentes.isNotEmpty()) {
        recentes.take(5).map { item ->
            ItemBannerInicio(
                chave = "h" + item.id + item.readAt,
                mangaId = item.mangaId,
                chapterId = item.chapterId,
                titulo = item.title,
                capitulo = item.chapterNumber,
                coverData = item.coverData,
            )
        }
    } else {
        destaques.take(5).map { item ->
            ItemBannerInicio(
                chave = "u" + item.chapterId + item.dateFetch,
                mangaId = item.mangaId,
                chapterId = item.chapterId,
                titulo = item.mangaTitle,
                capitulo = -1.0,
                coverData = item.coverData,
            )
        }
    }
    if (itens.isEmpty()) return
    // INKVERSE pacote 248: banner com arrastar pro lado
    // e rotacao automatica entre os recentes, o mais
    // recente primeiro como ja era. Leu um manga novo,
    // volta pro primeiro sozinho. A rotacao pausa
    // enquanto ele arrasta/troca na mao e nao roda com
    // "Reduzir animacoes" ligado; o arrastar continua.
    val contextBanner = LocalContext.current
    val reduzirAnimacoes by remember {
        contextBanner.appGraph.uiPreferences.reduceAnimations
    }.collectAsState()
    val pagerState = rememberPagerState { itens.size }
    val escopoBanner = rememberCoroutineScope()
    val indice = pagerState.currentPage
        .coerceIn(0, itens.lastIndex)
    LaunchedEffect(itens.first().chave) {
        if (pagerState.currentPage != 0) {
            pagerState.scrollToPage(0)
        }
    }
    LaunchedEffect(
        itens.first().chave,
        itens.size,
        reduzirAnimacoes,
    ) {
        if (itens.size > 1 && !reduzirAnimacoes) {
            var paginaEsperada = pagerState.currentPage
            while (true) {
                delay(5000)
                if (pagerState.isScrollInProgress) continue
                if (pagerState.currentPage != paginaEsperada) {
                    // Ele trocou na mao: espera outro ciclo
                    // inteiro antes de rodar sozinho.
                    paginaEsperada = pagerState.currentPage
                    continue
                }
                paginaEsperada =
                    (pagerState.currentPage + 1) % itens.size
                pagerState.animateScrollToPage(paginaEsperada)
            }
        }
    }
    Box(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(24.dp))
            .background(
                brush = Brush.horizontalGradient(
                    listOf(Color(0xFF2A1065), Color(0xFF05070F)),
                ),
            )
            .border(
                width = 1.dp,
                brush = Brush.horizontalGradient(
                    listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                ),
                shape = RoundedCornerShape(24.dp),
            )
            .padding(16.dp),
    ) {
        HorizontalPager(
            state = pagerState,
            modifier = Modifier
                .fillMaxWidth()
                .height(196.dp),
        ) { pagina ->
            val atual = itens[pagina.coerceIn(0, itens.lastIndex)]
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxSize()
                    .clickable {
                        onContinuarLendo(
                            atual.mangaId,
                            atual.chapterId,
                        )
                    },
            ) {
                Column(modifier = Modifier.weight(1f)) {
                    Box(
                        modifier = Modifier
                            .clip(RoundedCornerShape(50))
                            .background(
                                brush = Brush.horizontalGradient(
                                    listOf(
                                        Color(0xFF7C3AED),
                                        Color(0xFF06B6D4),
                                    ),
                                ),
                            )
                            .padding(horizontal = 12.dp, vertical = 4.dp),
                    ) {
                        Text(
                            text = stringResource(MR.strings.ink_em_alta),
                            color = Color.White,
                            style = MaterialTheme.typography.labelLarge,
                            fontWeight = FontWeight.Bold,
                        )
                    }
                    Spacer(Modifier.height(10.dp))
                    Text(
                        text = atual.titulo,
                        style = MaterialTheme.typography.headlineSmall,
                        fontWeight = FontWeight.Bold,
                        fontStyle = FontStyle.Italic,
                        color = Color.White,
                        maxLines = 2,
                        overflow = TextOverflow.Ellipsis,
                    )
                    if (atual.capitulo > -1) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_capitulo,
                            ) + " " + formatChapterNumber(
                                atual.capitulo,
                            ),
                            style = MaterialTheme.typography.bodyMedium,
                            color = Color.White.copy(alpha = 0.8f),
                        )
                    }
                    Spacer(Modifier.height(12.dp))
                    Box(
                        modifier = Modifier
                            .clip(RoundedCornerShape(50))
                            .background(
                                brush = Brush.horizontalGradient(
                                    listOf(
                                        Color(0xFF7C3AED),
                                        Color(0xFF06B6D4),
                                    ),
                                ),
                            )
                            .clickable { onContinuarLendo(atual.mangaId, atual.chapterId) }
                            .padding(horizontal = 16.dp, vertical = 10.dp),
                    ) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Icon(
                                imageVector =
                                MaterialSymbols.RoundedFilled.PlayArrow,
                                contentDescription = null,
                                tint = Color.White,
                                modifier = Modifier.size(20.dp),
                            )
                            Spacer(Modifier.width(6.dp))
                            Text(
                                text = stringResource(
                                    MR.strings.ink_continuar_lendo,
                                ),
                                color = Color.White,
                                fontWeight = FontWeight.Bold,
                                style = MaterialTheme.typography.labelLarge,
                            )
                        }
                    }
                    if (itens.size > 1) {
                        Spacer(Modifier.height(12.dp))
                        Row(
                            horizontalArrangement =
                            Arrangement.spacedBy(6.dp),
                        ) {
                            itens.forEachIndexed { i, _ ->
                                Box(
                                    modifier = Modifier
                                        .size(
                                            width = if (i == indice) {
                                                18.dp
                                            } else {
                                                8.dp
                                            },
                                            height = 8.dp,
                                        )
                                        .clip(RoundedCornerShape(50))
                                        .background(
                                            if (i == indice) {
                                                Color(0xFF06B6D4)
                                            } else {
                                                Color.White
                                                    .copy(alpha = 0.35f)
                                            },
                                        )
                                        .clickable {
                                            escopoBanner.launch {
                                                pagerState
                                                    .animateScrollToPage(i)
                                            }
                                        },
                                )
                            }
                        }
                    }
                }
                Spacer(Modifier.width(12.dp))
                MangaCover.Book(
                    data = atual.coverData,
                    modifier = Modifier.width(104.dp),
                    onClick = { onContinuarLendo(atual.mangaId, atual.chapterId) },
                )
            }
        }
    }
}

// INKVERSE pacote 185 (v53): atalhos do conceito
// (Mangas, Animes, Favoritos, Historico, Calendario),
// todos abrindo telas que ja existem.
@Composable
private fun AtalhosInicio(
    ordem: List<String>,
    ocultos: Set<String>,
    onMangas: () -> Unit,
    onAnimes: () -> Unit,
    onFavoritos: () -> Unit,
    onHistorico: () -> Unit,
    onCalendario: () -> Unit,
) {
    val atalhosPorChave = mapOf(
        "mangas" to Triple(
            MaterialSymbols.Rounded.Book,
            stringResource(MR.strings.ink_mangas),
            onMangas,
        ),
        "animes" to Triple(
            MaterialSymbols.RoundedFilled.PlayArrow,
            stringResource(MR.strings.ink_animes),
            onAnimes,
        ),
        "favoritos" to Triple(
            MaterialSymbols.Rounded.Favorite,
            stringResource(MR.strings.ink_favoritos),
            onFavoritos,
        ),
        "historico" to Triple(
            MaterialSymbols.Rounded.Schedule,
            stringResource(MR.strings.ink_historico),
            onHistorico,
        ),
        "calendario" to Triple(
            MaterialSymbols.Rounded.CalendarMonth,
            stringResource(MR.strings.ink_calendario_de_lancamentos),
            onCalendario,
        ),
    )
    val atalhos = ordem
        .filter { it !in ocultos }
        .mapNotNull { atalhosPorChave[it] }
    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        atalhos.forEach { (icone, rotulo, acao) ->
            Column(
                modifier = Modifier
                    .weight(1f)
                    .clip(RoundedCornerShape(16.dp))
                    .background(
                        MaterialTheme.colorScheme.surfaceContainerLow,
                    )
                    .border(
                        width = 1.dp,
                        brush = Brush.horizontalGradient(
                            listOf(
                                Color(0xFF7C3AED),
                                Color(0xFF06B6D4),
                            ),
                        ),
                        shape = RoundedCornerShape(16.dp),
                    )
                    .clickable(onClick = acao)
                    .padding(vertical = 12.dp, horizontal = 4.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Icon(
                    imageVector = icone,
                    contentDescription = null,
                    tint = Color(0xFF06B6D4),
                    modifier = Modifier.size(26.dp),
                )
                Spacer(Modifier.height(6.dp))
                Text(
                    text = rotulo,
                    style = MaterialTheme.typography.labelSmall,
                    fontWeight = FontWeight.Bold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
        }
    }
}

// INKVERSE pacote 185 (v53): cartao Descubra ainda mais
// do conceito, abrindo o Navegar que ja existe.
@Composable
private fun CartaoDescubraInicio(onExplorar: () -> Unit) {
    Box(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(20.dp))
            .background(
                brush = Brush.horizontalGradient(
                    listOf(Color(0xFF4C1D95), Color(0xFF0E7490)),
                ),
            )
            .border(
                width = 1.dp,
                brush = Brush.horizontalGradient(
                    listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                ),
                shape = RoundedCornerShape(20.dp),
            )
            .padding(16.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Icon(
                imageVector = MaterialSymbols.Rounded.RocketLaunch,
                contentDescription = null,
                tint = Color(0xFFFACC15),
                modifier = Modifier.size(32.dp),
            )
            Spacer(Modifier.width(12.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = stringResource(
                        MR.strings.ink_descubra_ainda_mais,
                    ),
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                    color = Color.White,
                )
                Text(
                    text = stringResource(
                        MR.strings.ink_descubra_mais_sub,
                    ),
                    style = MaterialTheme.typography.bodySmall,
                    color = Color.White.copy(alpha = 0.85f),
                )
            }
            Box(
                modifier = Modifier
                    .clip(RoundedCornerShape(50))
                    .background(Color.White.copy(alpha = 0.18f))
                    .clickable(onClick = onExplorar)
                    .padding(horizontal = 14.dp, vertical = 10.dp),
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        text = stringResource(MR.strings.ink_explorar),
                        color = Color.White,
                        fontWeight = FontWeight.Bold,
                        style = MaterialTheme.typography.labelLarge,
                    )
                    Icon(
                        imageVector = MaterialSymbols
                            .Rounded.KeyboardArrowRight,
                        contentDescription = null,
                        tint = Color.White,
                        modifier = Modifier.size(18.dp),
                    )
                }
            }
        }
    }
}
