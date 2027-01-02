package eu.kanade.tachiyomi.ui.browse.anime

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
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
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import coil3.compose.AsyncImage
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.cantoCapa
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import kotlinx.coroutines.launch
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Close
import mihon.icons.materialsymbols.rounded.MoreVert
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

// INKVERSE pacote 91 (item 18 do PDF de sugestoes):
// fileira "Quero assistir depois" no Inicio, com os
// animes marcados nos detalhes, do mais recente pro
// mais antigo. Tocar abre os detalhes; o menu do
// cartao tira da lista sem apagar a biblioteca. A
// consulta e direta no banco e limitada, so os
// marcados, sem carregar a biblioteca inteira.
@Composable
fun SecaoQueroAssistirDepois() {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val escopo = rememberCoroutineScope()
    var itens by remember {
        mutableStateOf<List<AnimeAssistirDepois>>(emptyList())
    }
    var recarregar by remember { mutableIntStateOf(0) }

    LaunchedEffect(recarregar) {
        itens = runCatching { AnimeBanco.assistirDepois(context) }
            .getOrDefault(emptyList())
    }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        recarregar++
    }

    if (itens.isEmpty()) return

    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text(
            text = stringResource(MR.strings.ink_quero_assistir_depois),
            style = MaterialTheme.typography.titleMedium,
        )
        LazyRow(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            items(itens, key = { it.id }) { item ->
                CartaoQueroAssistirDepois(
                    item = item,
                    onAbrir = {
                        navigator.push(
                            AnimeDetailsRoute(item.fonteId, item.url),
                        )
                    },
                    onTirarDaLista = {
                        escopo.launch {
                            runCatching {
                                AnimeBanco.removerAssistirDepois(
                                    context,
                                    item.id,
                                )
                            }
                            recarregar++
                        }
                    },
                )
            }
        }
    }
}

@Composable
private fun CartaoQueroAssistirDepois(
    item: AnimeAssistirDepois,
    onAbrir: () -> Unit,
    onTirarDaLista: () -> Unit,
) {
    var menuAberto by remember { mutableStateOf(false) }
    Column(modifier = Modifier.width(100.dp)) {
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .aspectRatio(2f / 3f)
                .clip(RoundedCornerShape(LocalAppLayout.current.cantoCapa))
                .background(MaterialTheme.colorScheme.surfaceVariant)
                .clickable(onClick = onAbrir),
            contentAlignment = Alignment.Center,
        ) {
            if (!item.capa.isNullOrBlank()) {
                AsyncImage(
                    // INKVERSE pacote 353: capa com a fonte
                    // junto, nao a URL crua (340).
                    model = CapaFonteAnime(
                        fonteId = item.fonteId,
                        url = item.capa.orEmpty(),
                        naBiblioteca = item.naBiblioteca,
                    ),
                    contentDescription = item.titulo,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier.fillMaxSize(),
                )
            } else {
                Text(
                    text = item.titulo.take(1).uppercase(),
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        Spacer(Modifier.height(6.dp))
        Row(verticalAlignment = Alignment.Top) {
            Text(
                text = item.titulo,
                style = MaterialTheme.typography.bodySmall,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f),
            )
            Box {
                IconButton(
                    onClick = { menuAberto = true },
                    modifier = Modifier.size(32.dp),
                ) {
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
                                imageVector = MaterialSymbols.Rounded.Close,
                                contentDescription = null,
                            )
                        },
                        onClick = {
                            menuAberto = false
                            onTirarDaLista()
                        },
                    )
                }
            }
        }
    }
}
