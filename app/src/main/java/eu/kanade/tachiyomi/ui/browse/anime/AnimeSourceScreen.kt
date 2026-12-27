package eu.kanade.tachiyomi.ui.browse.anime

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
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.GridItemSpan
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.lazy.grid.rememberLazyGridState
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Checkbox
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FilterChipDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TriStateCheckbox
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.state.ToggleableState
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import coil3.compose.AsyncImage
import eu.kanade.tachiyomi.animesource.model.AnimeFilter
import eu.kanade.tachiyomi.animesource.model.AnimeFilterList
import eu.kanade.tachiyomi.animesource.model.SAnime
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.distinctUntilChanged
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.automirroredrounded.ArrowBack
import mihon.icons.materialsymbols.automirroredroundedfilled.ViewList
import mihon.icons.materialsymbols.rounded.Close
import mihon.icons.materialsymbols.rounded.FilterList
import mihon.icons.materialsymbols.rounded.Refresh
import mihon.icons.materialsymbols.rounded.Schedule
import mihon.icons.materialsymbols.rounded.Search
import mihon.icons.materialsymbols.roundedfilled.Favorite
import mihon.icons.materialsymbols.roundedfilled.ViewModule

/**
 * INKVERSE - Tela da fonte de anime (fase 2b).
 *
 * Populares, Recentes (quando a fonte suporta) e busca com os filtros
 * da própria fonte, em grade de capas. Tocar num anime abre os
 * detalhes (pacote 2b-2). Sem banco: os animes vistos ficam em memória.
 */

private enum class ListagemAnime { POPULARES, RECENTES, BUSCA }

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AnimeSourceScreen(fonteId: Long, recentesInicial: Boolean = false) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val escopo = rememberCoroutineScope()

    var carregada by remember { mutableStateOf(AnimeFontes.fonte(fonteId)) }
    var listagem by remember {
        mutableStateOf(
            if (recentesInicial) ListagemAnime.RECENTES else ListagemAnime.POPULARES,
        )
    }
    var mostrarBusca by remember { mutableStateOf(false) }
    var modoLista by remember { mutableStateOf(false) }
    val focoBusca = remember { FocusRequester() }
    var busca by remember { mutableStateOf("") }
    var filtros by remember { mutableStateOf<AnimeFilterList?>(null) }
    var mostrarFiltros by remember { mutableStateOf(false) }
    // Estados dos filtros antes de abrir a folha: cancelar
    // restaura, em vez de aplicar sem querer.
    var estadosFiltrosAntes by remember {
        mutableStateOf<List<Pair<AnimeFilter<*>, Any?>>?>(null)
    }
    var animes by remember { mutableStateOf<List<SAnime>>(emptyList()) }
    var pagina by remember { mutableStateOf(0) }
    var temProxima by remember { mutableStateOf(false) }
    var carregando by remember { mutableStateOf(true) }
    var carregandoMais by remember { mutableStateOf(false) }
    var erro by remember { mutableStateOf<String?>(null) }
    var erroPaginacao by remember { mutableStateOf<String?>(null) }
    // Geracao + Job: resposta velha (busca anterior, pagina antiga)
    // nunca sobrescreve a listagem atual.
    var geracao by remember { mutableStateOf(0) }
    var tarefa by remember { mutableStateOf<Job?>(null) }
    val grade = rememberLazyGridState()
    val lista = rememberLazyListState()

    fun carregarPagina(proxima: Boolean) {
        val atual = carregada ?: return
        if (proxima) {
            if (carregandoMais || !temProxima) return
            carregandoMais = true
            erroPaginacao = null
        } else {
            // Listagem nova cancela a anterior: a resposta velha
            // nao pode sobrescrever esta.
            geracao++
            tarefa?.cancel()
            carregando = true
            erro = null
            erroPaginacao = null
        }
        val minhaGeracao = geracao
        val paginaAlvo = if (proxima) pagina + 1 else 1
        val modo = listagem
        val texto = busca.trim()
        val filtrosAtuais = filtros
        tarefa = escopo.launch {
            try {
                val (resultado, filtrosObtidos) = chamarFonte {
                    withContext(Dispatchers.IO) {
                        val fonte = atual.fonte
                        when (modo) {
                            ListagemAnime.POPULARES ->
                                fonte.getPopularAnime(paginaAlvo) to null
                            ListagemAnime.RECENTES ->
                                fonte.getLatestUpdates(paginaAlvo) to null
                            ListagemAnime.BUSCA -> {
                                val lista = filtrosAtuais ?: fonte.getFilterList()
                                // Com texto, filtro placeholder (só
                                // Header/Separator) é descartado,
                                // como no AniZen.
                                val uteis = if (texto.isNotBlank()) {
                                    AnimeFilterList(
                                        lista.filter {
                                            it !is AnimeFilter.Header &&
                                                it !is AnimeFilter.Separator
                                        },
                                    )
                                } else {
                                    lista
                                }
                                fonte.getSearchAnime(paginaAlvo, texto, uteis) to lista
                            }
                        }
                    }
                }
                if (minhaGeracao != geracao) return@launch
                if (filtros == null && filtrosObtidos != null) {
                    filtros = filtrosObtidos
                }
                val novos = sanitizarAnimes(resultado.animes)
                animes = if (proxima) {
                    (animes + novos).distinctBy { it.url }
                } else {
                    novos
                }
                pagina = paginaAlvo
                temProxima = resultado.hasNextPage && novos.isNotEmpty()
                erro = null
                erroPaginacao = null
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                if (minhaGeracao != geracao) return@launch
                if (proxima) {
                    // Erro de paginacao aparece, com tentar de novo,
                    // em vez de a lista simplesmente parar.
                    erroPaginacao = mensagemErroFonte(e)
                } else {
                    animes = emptyList()
                    erro = mensagemErroFonte(e)
                }
            } finally {
                if (minhaGeracao == geracao) {
                    carregando = false
                    carregandoMais = false
                }
            }
        }
    }

    fun executarBusca() {
        listagem = ListagemAnime.BUSCA
        carregarPagina(proxima = false)
    }

    fun abrirFiltros() {
        escopo.launch {
            if (filtros == null) {
                filtros = try {
                    chamarFonte {
                        withContext(Dispatchers.IO) {
                            carregada?.fonte?.getFilterList()
                        }
                    }
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Throwable) {
                    AnimeFilterList()
                }
            }
            estadosFiltrosAntes = filtros?.let { fotografarFiltros(it) }
            mostrarFiltros = true
        }
    }

    LaunchedEffect(mostrarBusca) {
        if (mostrarBusca) focoBusca.requestFocus()
    }

    LaunchedEffect(fonteId) {
        if (carregada == null) {
            AnimeFontes.carregar(context)
            carregada = AnimeFontes.fonte(fonteId)
        }
        // "Recentes" da aba Fontes cai pra Populares se a fonte nao
        // suportar listagem de recentes.
        if (listagem == ListagemAnime.RECENTES &&
            carregada?.suportaRecentes != true
        ) {
            listagem = ListagemAnime.POPULARES
        }
        if (carregada != null && animes.isEmpty()) carregarPagina(proxima = false)
    }

    // Paginação ao chegar perto do fim da grade.
    LaunchedEffect(grade, temProxima) {
        snapshotFlow {
            val info = grade.layoutInfo
            val ultimo = info.visibleItemsInfo.lastOrNull()?.index ?: 0
            ultimo >= info.totalItemsCount - 6 && info.totalItemsCount > 0
        }.distinctUntilChanged().collect { pertoDoFim ->
            if (pertoDoFim && temProxima && !carregando) carregarPagina(proxima = true)
        }
    }

    LaunchedEffect(lista, temProxima) {
        snapshotFlow {
            val info = lista.layoutInfo
            val ultimo = info.visibleItemsInfo.lastOrNull()?.index ?: 0
            ultimo >= info.totalItemsCount - 4 && info.totalItemsCount > 0
        }.distinctUntilChanged().collect { pertoDoFim ->
            if (pertoDoFim && temProxima && !carregando) carregarPagina(proxima = true)
        }
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .statusBarsPadding(),
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 4.dp, vertical = 4.dp),
        ) {
            IconButton(onClick = { navigator.pop() }) {
                Icon(
                    imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,
                    contentDescription = "Voltar",
                )
            }
            Text(
                text = carregada?.nome ?: "Fonte de anime",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f),
            )
            IconButton(onClick = { mostrarBusca = !mostrarBusca }) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Search,
                    contentDescription = if (mostrarBusca) {
                        "Fechar busca"
                    } else {
                        "Buscar nesta fonte"
                    },
                    tint = if (mostrarBusca || listagem == ListagemAnime.BUSCA) {
                        MaterialTheme.colorScheme.primary
                    } else {
                        MaterialTheme.colorScheme.onSurface
                    },
                )
            }
            IconButton(onClick = { modoLista = !modoLista }) {
                Icon(
                    imageVector = if (modoLista) {
                        MaterialSymbols.RoundedFilled.ViewModule
                    } else {
                        MaterialSymbols.AutoMirroredRoundedFilled.ViewList
                    },
                    contentDescription = if (modoLista) {
                        "Ver em grade"
                    } else {
                        "Ver em lista"
                    },
                )
            }
            IconButton(onClick = { carregarPagina(proxima = false) }) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Refresh,
                    contentDescription = "Atualizar",
                )
            }
        }

        if (carregada == null && !carregando) {
            Text(
                text = "Esta fonte não está mais carregada. Volte e abra de novo " +
                    "pela aba Fontes.",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(16.dp),
            )
            return@Column
        }

        if (mostrarBusca) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                OutlinedTextField(
                    value = busca,
                    onValueChange = { busca = it },
                    placeholder = { Text("Buscar nesta fonte...") },
                    leadingIcon = {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Search,
                            contentDescription = null,
                        )
                    },
                    trailingIcon = {
                        if (busca.isNotEmpty()) {
                            IconButton(onClick = { busca = "" }) {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.Close,
                                    contentDescription = "Limpar busca",
                                )
                            }
                        }
                    },
                    singleLine = true,
                    shape = RoundedCornerShape(50),
                    keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
                    keyboardActions = KeyboardActions(onSearch = { executarBusca() }),
                    modifier = Modifier
                        .weight(1f)
                        .focusRequester(focoBusca),
                )
                Spacer(Modifier.width(8.dp))
                Button(onClick = { executarBusca() }) {
                    Text("Buscar")
                }
            }
            Spacer(Modifier.height(8.dp))
        }

        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState())
                .padding(horizontal = 16.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            ChipListagemAnime(
                rotulo = "Popular",
                icone = MaterialSymbols.RoundedFilled.Favorite,
                selecionado = listagem == ListagemAnime.POPULARES,
                onClick = {
                    listagem = ListagemAnime.POPULARES
                    carregarPagina(proxima = false)
                },
            )
            if (carregada?.suportaRecentes == true) {
                ChipListagemAnime(
                    rotulo = "Recentes",
                    icone = MaterialSymbols.Rounded.Schedule,
                    selecionado = listagem == ListagemAnime.RECENTES,
                    onClick = {
                        listagem = ListagemAnime.RECENTES
                        carregarPagina(proxima = false)
                    },
                )
            }
            ChipListagemAnime(
                rotulo = "Filtrar",
                icone = MaterialSymbols.Rounded.FilterList,
                selecionado = listagem == ListagemAnime.BUSCA,
                onClick = { abrirFiltros() },
            )
        }
        Spacer(Modifier.height(8.dp))

        when {
            carregando && animes.isEmpty() -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator()
                }
            }
            erro != null && animes.isEmpty() -> {
                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(24.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.Center,
                ) {
                    Text(
                        text = erro.orEmpty(),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.error,
                    )
                    Spacer(Modifier.height(16.dp))
                    Button(onClick = { carregarPagina(proxima = false) }) {
                        Text("Tentar de novo")
                    }
                }
            }
            animes.isEmpty() -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    Text(
                        text = if (listagem == ListagemAnime.BUSCA) {
                            "Nenhum anime encontrado com essa busca."
                        } else {
                            "A fonte não devolveu nenhum anime."
                        },
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.padding(24.dp),
                    )
                }
            }
            else -> {
                if (modoLista) {
                    LazyColumn(
                        state = lista,
                        contentPadding = PaddingValues(
                            start = 16.dp,
                            end = 16.dp,
                            top = 8.dp,
                            bottom = 24.dp,
                        ),
                        verticalArrangement = Arrangement.spacedBy(10.dp),
                        modifier = Modifier.fillMaxSize(),
                    ) {
                        animes.forEach { anime ->
                            item(key = anime.url) {
                                ItemAnimeLista(anime = anime) {
                                    AnimeFontes.lembrarAnime(fonteId, anime)
                                    navigator.push(AnimeDetailsRoute(fonteId, anime.url))
                                }
                            }
                        }
                        if (carregandoMais) {
                            item(key = "carregando-mais") {
                                Box(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    contentAlignment = Alignment.Center,
                                ) {
                                    CircularProgressIndicator()
                                }
                            }
                        }
                        erroPaginacao?.let { mensagem ->
                            item(key = "erro-paginacao") {
                                Column(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    horizontalAlignment = Alignment.CenterHorizontally,
                                ) {
                                    Text(
                                        text = mensagem,
                                        style = MaterialTheme.typography.bodySmall,
                                        color = MaterialTheme.colorScheme.error,
                                    )
                                    Spacer(Modifier.height(8.dp))
                                    Button(
                                        onClick = { carregarPagina(proxima = true) },
                                    ) {
                                        Text("Tentar de novo")
                                    }
                                }
                            }
                        }
                    }
                } else {
                    LazyVerticalGrid(
                        columns = GridCells.Adaptive(minSize = 150.dp),
                        state = grade,
                        contentPadding = PaddingValues(
                            start = 16.dp,
                            end = 16.dp,
                            top = 8.dp,
                            bottom = 24.dp,
                        ),
                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp),
                        modifier = Modifier.fillMaxSize(),
                    ) {
                        items(animes, key = { it.url }) { anime ->
                            ItemAnimeGrade(anime = anime) {
                                AnimeFontes.lembrarAnime(fonteId, anime)
                                navigator.push(AnimeDetailsRoute(fonteId, anime.url))
                            }
                        }
                        if (carregandoMais) {
                            item(span = { GridItemSpan(maxLineSpan) }) {
                                Box(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    contentAlignment = Alignment.Center,
                                ) {
                                    CircularProgressIndicator()
                                }
                            }
                        }
                        erroPaginacao?.let { mensagem ->
                            item(
                                key = "erro-paginacao",
                                span = { GridItemSpan(maxLineSpan) },
                            ) {
                                Column(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(16.dp),
                                    horizontalAlignment = Alignment.CenterHorizontally,
                                ) {
                                    Text(
                                        text = mensagem,
                                        style = MaterialTheme.typography.bodySmall,
                                        color = MaterialTheme.colorScheme.error,
                                    )
                                    Spacer(Modifier.height(8.dp))
                                    Button(
                                        onClick = { carregarPagina(proxima = true) },
                                    ) {
                                        Text("Tentar de novo")
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    if (mostrarFiltros) {
        ModalBottomSheet(onDismissRequest = { mostrarFiltros = false }) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .verticalScroll(rememberScrollState())
                    .padding(horizontal = 16.dp, vertical = 8.dp),
            ) {
                Text(
                    text = "Filtros da fonte",
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                )
                Spacer(Modifier.height(8.dp))
                val lista = filtros
                if (lista.isNullOrEmpty()) {
                    Text(
                        text = "Esta fonte não oferece filtros.",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                } else {
                    lista.forEach { filtro -> LinhaFiltro(filtro) }
                }
                Spacer(Modifier.height(16.dp))
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.End,
                ) {
                    TextButton(
                        onClick = {
                            estadosFiltrosAntes?.let { restaurarFiltros(it) }
                            estadosFiltrosAntes = null
                            mostrarFiltros = false
                        },
                    ) {
                        Text("Cancelar")
                    }
                    Spacer(Modifier.width(8.dp))
                    Button(
                        onClick = {
                            estadosFiltrosAntes = null
                            mostrarFiltros = false
                            listagem = ListagemAnime.BUSCA
                            carregarPagina(proxima = false)
                        },
                    ) {
                        Text("Filtrar")
                    }
                }
                Spacer(Modifier.height(24.dp))
            }
        }
    }
}

@Composable
private fun ChipListagemAnime(
    rotulo: String,
    icone: ImageVector,
    selecionado: Boolean,
    onClick: () -> Unit,
) {
    FilterChip(
        selected = selecionado,
        onClick = onClick,
        leadingIcon = {
            Icon(
                imageVector = icone,
                contentDescription = null,
                modifier = Modifier.size(FilterChipDefaults.IconSize),
            )
        },
        label = { Text(rotulo) },
    )
}

/** Capa arredondada com o titulo por cima, sobre degrade. */
@Composable
private fun ItemAnimeGrade(anime: SAnime, onClick: () -> Unit) {
    val degradeTitulo = Brush.verticalGradient(
        colors = listOf(
            Color.Transparent,
            Color.Black.copy(alpha = 0.85f),
        ),
    )
    Box(
        modifier = Modifier
            .fillMaxWidth()
            .aspectRatio(0.68f)
            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        val capa = anime.thumbnail_url
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                model = capa,
                contentDescription = anime.title,
                contentScale = ContentScale.Crop,
                modifier = Modifier.fillMaxSize(),
            )
        } else {
            Text(
                text = anime.title.take(1).uppercase(),
                style = MaterialTheme.typography.headlineLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(88.dp)
                .align(Alignment.BottomCenter)
                .background(degradeTitulo),
        )
        Text(
            text = anime.title,
            style = MaterialTheme.typography.bodyMedium,
            fontWeight = FontWeight.Bold,
            color = Color.White,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(horizontal = 10.dp, vertical = 10.dp),
        )
    }
}

/** Mesmo anime em lista: cartao com capa pequena e titulo ao lado. */
@Composable
private fun ItemAnimeLista(anime: SAnime, onClick: () -> Unit) {
    Surface(
        shape = RoundedCornerShape(16.dp),
        color = MaterialTheme.colorScheme.surfaceContainerLow,
        border = BorderStroke(
            width = 1.dp,
            color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.5f),
        ),
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick),
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.padding(10.dp),
        ) {
            Box(
                modifier = Modifier
                    .size(width = 56.dp, height = 80.dp)
                    .clip(RoundedCornerShape(10.dp))
                    .background(MaterialTheme.colorScheme.surfaceVariant),
                contentAlignment = Alignment.Center,
            ) {
                val capa = anime.thumbnail_url
                if (!capa.isNullOrBlank()) {
                    AsyncImage(
                        model = capa,
                        contentDescription = anime.title,
                        contentScale = ContentScale.Crop,
                        modifier = Modifier.fillMaxSize(),
                    )
                } else {
                    Text(
                        text = anime.title.take(1).uppercase(),
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            Spacer(Modifier.width(12.dp))
            Text(
                text = anime.title,
                style = MaterialTheme.typography.bodyLarge,
                fontWeight = FontWeight.SemiBold,
                maxLines = 3,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f),
            )
        }
    }
}

/**
 * Fotografa o estado de cada filtro (inclusive filhos de Group),
 * pra folha de filtros poder cancelar sem aplicar. Copiar os
 * filtros em si nao da: sao subclasses abstratas da extensao.
 */
private fun fotografarFiltros(
    filtros: List<AnimeFilter<*>>,
): List<Pair<AnimeFilter<*>, Any?>> {
    val foto = mutableListOf<Pair<AnimeFilter<*>, Any?>>()
    for (filtro in filtros) {
        foto += filtro to filtro.state
        val filhos = (filtro as? AnimeFilter.Group<*>)?.state
        @Suppress("UNCHECKED_CAST")
        (filhos as? List<AnimeFilter<*>>)?.let { foto += fotografarFiltros(it) }
    }
    return foto
}

private fun restaurarFiltros(foto: List<Pair<AnimeFilter<*>, Any?>>) {
    for ((filtro, estado) in foto) {
        @Suppress("UNCHECKED_CAST")
        (filtro as AnimeFilter<Any?>).state = estado
    }
}

/** Um filtro da fonte, nos 8 tipos que a API define. */
@Composable
private fun LinhaFiltro(filtro: AnimeFilter<*>) {
    when (filtro) {
        is AnimeFilter.Header -> {
            Spacer(Modifier.height(12.dp))
            Text(
                text = filtro.name,
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.Bold,
            )
        }
        is AnimeFilter.Separator -> {
            Spacer(Modifier.height(8.dp))
            HorizontalDivider()
            Spacer(Modifier.height(8.dp))
        }
        is AnimeFilter.Text -> {
            var texto by remember(filtro) { mutableStateOf(filtro.state) }
            OutlinedTextField(
                value = texto,
                onValueChange = {
                    texto = it
                    filtro.state = it
                },
                label = { Text(filtro.name) },
                singleLine = true,
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = 4.dp),
            )
        }
        is AnimeFilter.CheckBox -> {
            var marcado by remember(filtro) { mutableStateOf(filtro.state) }
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable {
                        marcado = !marcado
                        filtro.state = marcado
                    }
                    .padding(vertical = 4.dp),
            ) {
                Checkbox(checked = marcado, onCheckedChange = null)
                Spacer(Modifier.width(8.dp))
                Text(filtro.name, style = MaterialTheme.typography.bodyMedium)
            }
        }
        is AnimeFilter.TriState -> {
            var estado by remember(filtro) { mutableStateOf(filtro.state) }
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable {
                        estado = when (estado) {
                            AnimeFilter.TriState.STATE_IGNORE ->
                                AnimeFilter.TriState.STATE_INCLUDE
                            AnimeFilter.TriState.STATE_INCLUDE ->
                                AnimeFilter.TriState.STATE_EXCLUDE
                            else -> AnimeFilter.TriState.STATE_IGNORE
                        }
                        filtro.state = estado
                    }
                    .padding(vertical = 4.dp),
            ) {
                TriStateCheckbox(
                    state = when (estado) {
                        AnimeFilter.TriState.STATE_INCLUDE -> ToggleableState.On
                        AnimeFilter.TriState.STATE_EXCLUDE -> ToggleableState.Indeterminate
                        else -> ToggleableState.Off
                    },
                    onClick = null,
                )
                Spacer(Modifier.width(8.dp))
                Text(
                    text = filtro.name + when (estado) {
                        AnimeFilter.TriState.STATE_INCLUDE -> " (incluir)"
                        AnimeFilter.TriState.STATE_EXCLUDE -> " (excluir)"
                        else -> ""
                    },
                    style = MaterialTheme.typography.bodyMedium,
                )
            }
        }
        is AnimeFilter.Select<*> -> {
            var selecionado by remember(filtro) { mutableStateOf(filtro.state) }
            Column(modifier = Modifier.padding(vertical = 4.dp)) {
                Text(
                    text = filtro.name,
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.Bold,
                )
                filtro.values.forEachIndexed { indice, valor ->
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable {
                                selecionado = indice
                                filtro.state = indice
                            }
                            .padding(vertical = 2.dp),
                    ) {
                        RadioButton(selected = selecionado == indice, onClick = null)
                        Spacer(Modifier.width(8.dp))
                        Text(valor.toString(), style = MaterialTheme.typography.bodyMedium)
                    }
                }
            }
        }
        is AnimeFilter.Sort -> {
            var selecao by remember(filtro) { mutableStateOf(filtro.state) }
            Column(modifier = Modifier.padding(vertical = 4.dp)) {
                Text(
                    text = filtro.name,
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.Bold,
                )
                filtro.values.forEachIndexed { indice, valor ->
                    val atual = selecao
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable {
                                val nova = if (atual?.index == indice) {
                                    AnimeFilter.Sort.Selection(indice, !atual.ascending)
                                } else {
                                    AnimeFilter.Sort.Selection(indice, true)
                                }
                                selecao = nova
                                filtro.state = nova
                            }
                            .padding(vertical = 2.dp),
                    ) {
                        RadioButton(selected = atual?.index == indice, onClick = null)
                        Spacer(Modifier.width(8.dp))
                        Text(
                            text = valor + if (atual?.index == indice) {
                                if (atual.ascending) " ↑" else " ↓"
                            } else {
                                ""
                            },
                            style = MaterialTheme.typography.bodyMedium,
                        )
                    }
                }
            }
        }
        is AnimeFilter.Group<*> -> {
            Spacer(Modifier.height(8.dp))
            Text(
                text = filtro.name,
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.Bold,
            )
            @Suppress("UNCHECKED_CAST")
            (filtro.state as? List<AnimeFilter<*>>)?.forEach { filho ->
                LinhaFiltro(filho)
            }
        }
        else -> {
            Text(
                text = filtro.name,
                style = MaterialTheme.typography.bodyMedium,
                modifier = Modifier.padding(vertical = 4.dp),
            )
        }
    }
}
