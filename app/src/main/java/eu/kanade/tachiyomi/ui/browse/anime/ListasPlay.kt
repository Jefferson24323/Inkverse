package eu.kanade.tachiyomi.ui.browse.anime

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import app.inkverse.feature.watch.WatchContentType
import coil3.compose.AsyncImage
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.cantoCapa
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Close
import mihon.icons.materialsymbols.rounded.KeyboardArrowLeft
import mihon.icons.materialsymbols.rounded.MoreVert
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

// INKVERSE pacote 230 (Etapa 5, ultima fatia): listas
// e acompanhamento locais por tipo, reusando o status
// local do monitoramento (pacote 50) e o assistir
// depois (pacote 91), sem duplicar biblioteca nem
// categorias. Tudo fica no aparelho: com a conta por
// ultimo, nenhuma sincronizacao e simulada. A extensao
// de anime atual declara LEGACY_ANIME (pacote 226),
// entao os itens de hoje sao do tipo Anime; filme,
// serie e dorama aparecem quando uma fonte declarar
// o tipo, sem tela falsa.
internal data class ItemListaPlay(
    val id: Long,
    val fonteId: Long,
    val url: String,
    val titulo: String,
    val capa: String?,
    val status: String,
)

// Listas de cada tipo: serie, anime e dorama tem as
// cinco; filme so quero assistir e assistido, porque
// nao tem episodio pra estar assistindo ou pausado.
internal fun listasDoTipo(tipo: WatchContentType?): List<String> {
    return if (tipo == WatchContentType.MOVIE) {
        listOf("planejado", "completado")
    } else {
        listOf(
            "planejado",
            "assistindo",
            "pausado",
            "completado",
            "abandonado",
        )
    }
}

@Composable
internal fun rotuloListaPlay(
    status: String,
    tipo: WatchContentType?,
): String {
    return stringResource(
        when (status) {
            "assistindo" -> MR.strings.ink_lista_assistindo
            "pausado" -> MR.strings.ink_lista_pausado
            "completado" -> if (tipo == WatchContentType.MOVIE) {
                MR.strings.ink_lista_assistido
            } else {
                MR.strings.ink_lista_concluido
            }
            "abandonado" -> MR.strings.ink_lista_abandonado
            else -> MR.strings.ink_lista_quero_assistir
        },
    )
}

@Composable
fun MinhasListasPlayScreen() {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val escopo = rememberCoroutineScope()
    var tipo by remember {
        mutableStateOf<WatchContentType?>(null)
    }
    var itens by remember {
        mutableStateOf<List<ItemListaPlay>>(emptyList())
    }
    var recarregar by remember { mutableIntStateOf(0) }

    LaunchedEffect(recarregar) {
        itens = withContext(Dispatchers.IO) {
            runCatching {
                val porChave = linkedMapOf<String, ItemListaPlay>()
                AnimeMonitoramento.todosStatus(context)
                    .forEach { (fonteId, url, status) ->
                        val salvo = AnimeBanco
                            .animeDetalheSalvo(context, fonteId, url)
                            ?: return@forEach
                        porChave[fonteId.toString() + "|" + url] =
                            ItemListaPlay(
                                id = salvo.id,
                                fonteId = fonteId,
                                url = url,
                                titulo = salvo.titulo,
                                capa = salvo.capa,
                                status = status,
                            )
                    }
                // Quero assistir junta o assistir depois
                // existente, sem duplicar quem ja tem o
                // status planejado no monitoramento.
                AnimeBanco.assistirDepois(context, limite = 500)
                    .forEach { depois ->
                        val chave = depois.fonteId.toString() +
                            "|" + depois.url
                        if (chave !in porChave) {
                            porChave[chave] = ItemListaPlay(
                                id = depois.id,
                                fonteId = depois.fonteId,
                                url = depois.url,
                                titulo = depois.titulo,
                                capa = depois.capa,
                                status = "planejado",
                            )
                        }
                    }
                porChave.values.sortedBy { it.titulo.lowercase() }
            }.getOrDefault(emptyList())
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
                .padding(start = 8.dp, end = 16.dp, top = 8.dp),
        ) {
            IconButton(onClick = { navigator.pop() }) {
                Icon(
                    MaterialSymbols.Rounded.KeyboardArrowLeft,
                    contentDescription =
                    stringResource(MR.strings.ink_voltar),
                )
            }
            Column(modifier = Modifier.padding(start = 8.dp)) {
                Text(
                    text = stringResource(MR.strings.ink_minhas_listas),
                    style = MaterialTheme.typography.headlineSmall,
                    fontWeight = FontWeight.Bold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                Text(
                    text = stringResource(MR.strings.ink_listas_local),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        LazyRow(
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            contentPadding = PaddingValues(
                horizontal = 16.dp,
                vertical = 12.dp,
            ),
        ) {
            item {
                FilterChip(
                    selected = tipo == null,
                    onClick = { tipo = null },
                    label = {
                        Text(stringResource(MR.strings.ink_todos))
                    },
                )
            }
            items(
                listOf(
                    WatchContentType.MOVIE,
                    WatchContentType.SERIES,
                    WatchContentType.ANIME,
                    WatchContentType.DRAMA,
                ),
            ) { tipoChip ->
                FilterChip(
                    selected = tipo == tipoChip,
                    onClick = { tipo = tipoChip },
                    label = { Text(rotuloTipoPlay(tipoChip)) },
                )
            }
        }
        // INKVERSE pacote 368: IPTV por lista
        // cadastrada pela pessoa, na Play.
        SecaoIptvPlay()
        // Hoje toda fonte instalada declara so Anime
        // (LEGACY_ANIME); outro tipo mostra o aviso
        // honesto em vez de lista inventada.
        if (tipo != null && tipo != WatchContentType.ANIME) {
            Text(
                text = stringResource(
                    MR.strings.ink_play_sem_fonte_categoria,
                ),
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(horizontal = 16.dp),
            )
            return@Column
        }
        val listas = listasDoTipo(tipo)
        val visiveis = itens.filter { it.status in listas }
        if (visiveis.isEmpty()) {
            Text(
                text = stringResource(MR.strings.ink_listas_vazia),
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(horizontal = 16.dp),
            )
            return@Column
        }
        LazyColumn(
            contentPadding = PaddingValues(
                start = 16.dp,
                end = 16.dp,
                bottom = 24.dp,
            ),
            verticalArrangement = Arrangement.spacedBy(4.dp),
        ) {
            listas.forEach { status ->
                val daLista = visiveis.filter { it.status == status }
                if (daLista.isEmpty()) return@forEach
                item(key = "lista-" + status) {
                    Text(
                        text = rotuloListaPlay(status, tipo) +
                            " (" + daLista.size + ")",
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.Bold,
                        modifier = Modifier.padding(
                            top = 16.dp,
                            bottom = 8.dp,
                        ),
                    )
                }
                items(
                    daLista,
                    key = { it.fonteId.toString() + "|" + it.url },
                ) { item ->
                    LinhaListaPlay(
                        item = item,
                        listas = listas,
                        tipo = tipo,
                        onAbrir = {
                            navigator.push(
                                AnimeDetailsRoute(item.fonteId, item.url),
                            )
                        },
                        onMover = { novoStatus ->
                            escopo.launch {
                                withContext(Dispatchers.IO) {
                                    runCatching {
                                        AnimeMonitoramento.salvar(
                                            context,
                                            item.fonteId,
                                            item.url,
                                            novoStatus,
                                            AnimeMonitoramento.nota(
                                                context,
                                                item.fonteId,
                                                item.url,
                                            ),
                                        )
                                        if (novoStatus != "planejado") {
                                            AnimeBanco
                                                .removerAssistirDepois(
                                                    context,
                                                    item.id,
                                                )
                                        }
                                    }
                                }
                                recarregar++
                            }
                        },
                        onTirar = {
                            escopo.launch {
                                withContext(Dispatchers.IO) {
                                    runCatching {
                                        AnimeMonitoramento.salvar(
                                            context,
                                            item.fonteId,
                                            item.url,
                                            "",
                                            AnimeMonitoramento.nota(
                                                context,
                                                item.fonteId,
                                                item.url,
                                            ),
                                        )
                                        AnimeBanco.removerAssistirDepois(
                                            context,
                                            item.id,
                                        )
                                    }
                                }
                                recarregar++
                            }
                        },
                    )
                }
            }
        }
    }
}

@Composable
private fun LinhaListaPlay(
    item: ItemListaPlay,
    listas: List<String>,
    tipo: WatchContentType?,
    onAbrir: () -> Unit,
    onMover: (String) -> Unit,
    onTirar: () -> Unit,
) {
    var menuAberto by remember { mutableStateOf(false) }
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onAbrir)
            .padding(vertical = 6.dp),
    ) {
        Box(
            modifier = Modifier
                .width(48.dp)
                .height(68.dp)
                .clip(
                    RoundedCornerShape(
                        LocalAppLayout.current.cantoCapa,
                    ),
                )
                .background(MaterialTheme.colorScheme.surfaceVariant),
            contentAlignment = Alignment.Center,
        ) {
            if (!item.capa.isNullOrBlank()) {
                AsyncImage(
                    // INKVERSE pacote 353: capa com a fonte
                    // junto, nao a URL crua (340).
                    model = CapaFonteAnime(
                        fonteId = item.fonteId,
                        url = item.capa.orEmpty(),
                        naBiblioteca = false,
                    ),
                    contentDescription = item.titulo,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier.fillMaxSize(),
                )
            } else {
                Text(
                    text = item.titulo.take(1).uppercase(),
                    color =
                    MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        Spacer(Modifier.width(12.dp))
        Text(
            text = item.titulo,
            style = MaterialTheme.typography.bodyLarge,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier.weight(1f),
        )
        Box {
            IconButton(onClick = { menuAberto = true }) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.MoreVert,
                    contentDescription = null,
                    tint = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            DropdownMenu(
                expanded = menuAberto,
                onDismissRequest = { menuAberto = false },
            ) {
                listas.filter { it != item.status }
                    .forEach { destino ->
                        DropdownMenuItem(
                            text = {
                                Text(rotuloListaPlay(destino, tipo))
                            },
                            onClick = {
                                menuAberto = false
                                onMover(destino)
                            },
                        )
                    }
                DropdownMenuItem(
                    text = {
                        Text(
                            stringResource(
                                MR.strings.ink_tirar_da_lista,
                            ),
                        )
                    },
                    leadingIcon = {
                        Icon(
                            imageVector =
                            MaterialSymbols.Rounded.Close,
                            contentDescription = null,
                        )
                    },
                    onClick = {
                        menuAberto = false
                        onTirar()
                    },
                )
            }
        }
    }
}
