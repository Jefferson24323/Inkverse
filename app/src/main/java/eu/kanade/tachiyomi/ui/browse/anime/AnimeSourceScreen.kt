package eu.kanade.tachiyomi.ui.browse.anime

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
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
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.GridItemSpan
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.lazy.grid.rememberLazyGridState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Checkbox
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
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
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.state.ToggleableState
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import coil3.compose.AsyncImage
import eu.kanade.tachiyomi.animesource.model.AnimeFilter
import eu.kanade.tachiyomi.animesource.model.AnimeFilterList
import eu.kanade.tachiyomi.animesource.model.SAnime
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.distinctUntilChanged
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.automirroredrounded.ArrowBack
import mihon.icons.materialsymbols.rounded.FilterList
import mihon.icons.materialsymbols.rounded.Refresh
import mihon.icons.materialsymbols.rounded.Search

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
fun AnimeSourceScreen(fonteId: Long) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val escopo = rememberCoroutineScope()

    var carregada by remember { mutableStateOf(AnimeFontes.fonte(fonteId)) }
    var listagem by remember { mutableStateOf(ListagemAnime.POPULARES) }
    var busca by remember { mutableStateOf("") }
    var filtros by remember { mutableStateOf<AnimeFilterList?>(null) }
    var mostrarFiltros by remember { mutableStateOf(false) }
    var animes by remember { mutableStateOf<List<SAnime>>(emptyList()) }
    var pagina by remember { mutableStateOf(0) }
    var temProxima by remember { mutableStateOf(false) }
    var carregando by remember { mutableStateOf(true) }
    var carregandoMais by remember { mutableStateOf(false) }
    var erro by remember { mutableStateOf<String?>(null) }
    val grade = rememberLazyGridState()

    fun carregarPagina(proxima: Boolean) {
        val atual = carregada ?: return
        if (proxima) {
            if (carregandoMais || !temProxima) return
            carregandoMais = true
        } else {
            carregando = true
            erro = null
        }
        val paginaAlvo = if (proxima) pagina + 1 else 1
        val modo = listagem
        val texto = busca.trim()
        escopo.launch {
            try {
                val resultado = withContext(Dispatchers.IO) {
                    val fonte = atual.fonte
                    when (modo) {
                        ListagemAnime.POPULARES -> fonte.getPopularAnime(paginaAlvo)
                        ListagemAnime.RECENTES -> fonte.getLatestUpdates(paginaAlvo)
                        ListagemAnime.BUSCA -> {
                            val lista = filtros ?: fonte.getFilterList().also { filtros = it }
                            // Com texto, filtro placeholder (só Header/Separator)
                            // é descartado, como no AniZen.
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
                            fonte.getSearchAnime(paginaAlvo, texto, uteis)
                        }
                    }
                }
                val novos = resultado.animes
                animes = if (proxima) {
                    (animes + novos).distinctBy { it.url }
                } else {
                    novos.distinctBy { it.url }
                }
                pagina = paginaAlvo
                temProxima = resultado.hasNextPage && novos.isNotEmpty()
                erro = null
            } catch (e: Exception) {
                if (!proxima) {
                    animes = emptyList()
                    erro = mensagemErroFonte(e)
                }
            } catch (e: LinkageError) {
                if (!proxima) {
                    animes = emptyList()
                    erro = mensagemErroFonte(e)
                }
            }
            carregando = false
            carregandoMais = false
        }
    }

    LaunchedEffect(fonteId) {
        if (carregada == null) {
            AnimeFontes.carregar(context)
            carregada = AnimeFontes.fonte(fonteId)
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
                singleLine = true,
                shape = RoundedCornerShape(50),
                modifier = Modifier.weight(1f),
            )
            Spacer(Modifier.width(8.dp))
            Button(
                onClick = {
                    listagem = ListagemAnime.BUSCA
                    carregarPagina(proxima = false)
                },
            ) {
                Text("Buscar")
            }
            IconButton(
                onClick = {
                    escopo.launch {
                        if (filtros == null) {
                            filtros = withContext(Dispatchers.IO) {
                                try {
                                    carregada?.fonte?.getFilterList()
                                } catch (e: Throwable) {
                                    AnimeFilterList()
                                }
                            }
                        }
                        mostrarFiltros = true
                    }
                },
            ) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.FilterList,
                    contentDescription = "Filtros",
                )
            }
        }
        Spacer(Modifier.height(8.dp))
        Row(
            modifier = Modifier.padding(horizontal = 16.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            FilterChip(
                selected = listagem == ListagemAnime.POPULARES,
                onClick = {
                    listagem = ListagemAnime.POPULARES
                    carregarPagina(proxima = false)
                },
                label = { Text("Populares") },
            )
            if (carregada?.fonte?.supportsLatest == true) {
                FilterChip(
                    selected = listagem == ListagemAnime.RECENTES,
                    onClick = {
                        listagem = ListagemAnime.RECENTES
                        carregarPagina(proxima = false)
                    },
                    label = { Text("Recentes") },
                )
            }
            if (listagem == ListagemAnime.BUSCA) {
                FilterChip(
                    selected = true,
                    onClick = {},
                    label = { Text("Busca") },
                )
            }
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
                LazyVerticalGrid(
                    columns = GridCells.Adaptive(minSize = 116.dp),
                    state = grade,
                    contentPadding = PaddingValues(16.dp),
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp),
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
                    TextButton(onClick = { mostrarFiltros = false }) {
                        Text("Cancelar")
                    }
                    Spacer(Modifier.width(8.dp))
                    Button(
                        onClick = {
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
private fun ItemAnimeGrade(anime: SAnime, onClick: () -> Unit) {
    Column(
        modifier = Modifier.clickable(onClick = onClick),
    ) {
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .aspectRatio(0.7f)
                .clip(RoundedCornerShape(12.dp))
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
                    style = MaterialTheme.typography.headlineMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        Spacer(Modifier.height(6.dp))
        Text(
            text = anime.title,
            style = MaterialTheme.typography.bodySmall,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
        )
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
