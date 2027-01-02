package eu.kanade.tachiyomi.ui.inicio.discovery

import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.inkverse.feature.home.discovery.HomeCatalogFormat
import coil3.compose.AsyncImage
import dev.zacsweers.metrox.viewmodel.metroViewModel
import mihon.app.di.appGraph
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.DiscoveryMangaDetailsRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Search
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.util.collectAsState

// Textos fixos em português (limite do pacote 75: extração pra
// recursos de idioma fica pra uma passada futura).
@Composable
fun SecaoDescoberta(
    mostrarBusca: Boolean = true,
    estiloPrincipal: Boolean = false,
    abaixoDoCampo: @Composable () -> Unit = {},
) {
    val viewModel = metroViewModel<DiscoveryViewModel>()
    val navigator = LocalNavigator.current
    val state by viewModel.state.collectAsStateWithLifecycle()

    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        if (mostrarBusca) {
            Text(
                "Descobrir conteúdo",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
            )
            Row(
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                // INKVERSE pacote 183: no layout principal o
                // campo tem borda em gradiente e lupa dentro,
                // igual ao print; buscar pelo teclado.
                val formaCampo = RoundedCornerShape(14.dp)
                OutlinedTextField(
                    value = state.query,
                    onValueChange = viewModel::updateQuery,
                    modifier = Modifier
                        .weight(1f)
                        .height(52.dp)
                        .then(
                            if (estiloPrincipal) {
                                Modifier.border(
                                    width = 1.5.dp,
                                    brush = Brush.horizontalGradient(
                                        listOf(
                                            Color(0xFF06B6D4),
                                            Color(0xFF7C3AED),
                                        ),
                                    ),
                                    shape = formaCampo,
                                )
                            } else {
                                Modifier
                            },
                        ),
                    singleLine = true,
                    shape = formaCampo,
                    leadingIcon = if (estiloPrincipal) {
                        {
                            Icon(
                                imageVector =
                                MaterialSymbols.Rounded.Search,
                                contentDescription = null,
                            )
                        }
                    } else {
                        null
                    },
                    colors = if (estiloPrincipal) {
                        OutlinedTextFieldDefaults.colors(
                            focusedBorderColor = Color.Transparent,
                            unfocusedBorderColor = Color.Transparent,
                        )
                    } else {
                        OutlinedTextFieldDefaults.colors()
                    },
                    keyboardOptions = KeyboardOptions(
                        imeAction = ImeAction.Search,
                    ),
                    keyboardActions = KeyboardActions(
                        onSearch = { viewModel.search() },
                    ),
                    placeholder = {
                        Text(
                            "Pesquisar mangás e animes",
                            maxLines = 1,
                        )
                    },
                )
                if (!estiloPrincipal) {
                    Button(
                        onClick = viewModel::search,
                        enabled = !state.isSearching &&
                            state.query.isNotBlank(),
                        modifier = Modifier.height(52.dp),
                    ) {
                        Text(
                            if (state.isSearching) {
                                stringResource(MR.strings.ink_descoberta_buscando)
                            } else {
                                stringResource(MR.strings.ink_buscar)
                            },
                        )
                    }
                }
            }
        }
        abaixoDoCampo()

        if (mostrarBusca && state.isSearching) {
            // INKVERSE pacote 327: resultado aparece
            // conforme cada fonte responde; a tela diz
            // quantas ja responderam, com barra, em
            // vez de so mostrar cartoes de espera.
            Text(
                stringResource(
                    MR.strings.ink_descoberta_buscando_fontes,
                    state.fontesRespondidas,
                    state.totalFontes,
                ),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            LinearProgressIndicator(
                progress = {
                    if (state.totalFontes > 0) {
                        state.fontesRespondidas.toFloat() /
                            state.totalFontes.toFloat()
                    } else {
                        0f
                    }
                },
                modifier = Modifier.fillMaxWidth(),
            )
            if (state.result == null) {
                // INKVERSE pacote 217 (Etapa 1): cartoes
                // de espera ate o primeiro resultado;
                // com "Reduzir animacoes" ligado, ficam
                // parados.
                EsperaDescoberta()
            }
        }
        if (mostrarBusca) {
            state.errorMessage?.let {
                Text(it, color = MaterialTheme.colorScheme.error)
            }
        }
        if (mostrarBusca) {
            state.result?.let { result ->
                Text(
                    "${result.items.size} resultados · ${result.successfulSourceCount} fontes consultadas",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                if (result.failedSourceCount > 0) {
                    Text(
                        "${result.failedSourceCount} fonte(s) não responderam.",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.error,
                    )
                }
                LazyRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    items(HomeCatalogFormat.entries) { format ->
                        FilterChip(
                            selected = state.selectedFormat == format,
                            onClick = { viewModel.selectFormat(format) },
                            label = { Text(format.label()) },
                        )
                    }
                }
                if (state.availableGenres.isNotEmpty()) {
                    Text("Gêneros", style = MaterialTheme.typography.labelLarge)
                    LazyRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        items(state.availableGenres) { genre ->
                            FilterChip(
                                selected = genre in state.selectedGenreIds,
                                onClick = { viewModel.toggleGenre(genre) },
                                label = { Text(genre.replaceFirstChar { it.uppercase() }) },
                            )
                        }
                    }
                }
                val visibleItems = state.filteredItems.take(state.visibleItemCount)
                Text(
                    "${state.filteredItems.size} resultado(s)",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                visibleItems.forEach { item ->
                    // INKVERSE pacote 216: resultado de anime
                    // tem chave anime:<fonte>:<url> e abre a
                    // ficha de anime; manga segue como antes.
                    val ehAnime = item.format == HomeCatalogFormat.ANIME
                    val restoAnime = item.id.removePrefix("anime:")
                    val fonteAnimeId = if (ehAnime) {
                        restoAnime.substringBefore(':').toLongOrNull()
                    } else {
                        null
                    }
                    val sourceId = if (ehAnime) {
                        fonteAnimeId
                    } else {
                        item.id.substringBefore(':').toLongOrNull()
                    }
                    Card(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable(enabled = sourceId != null) {
                                sourceId?.let {
                                    if (ehAnime) {
                                        navigator.push(
                                            AnimeDetailsRoute(
                                                it,
                                                restoAnime.substringAfter(':'),
                                            ),
                                        )
                                    } else {
                                        navigator.push(
                                            DiscoveryMangaDetailsRoute(
                                                it,
                                                item.id.substringAfter(':'),
                                                item.title,
                                            ),
                                        )
                                    }
                                }
                            },
                        shape = RoundedCornerShape(12.dp),
                        colors = CardDefaults.cardColors(
                            containerColor = MaterialTheme.colorScheme.surfaceContainerLow,
                        ),
                    ) {
                        Row(
                            modifier = Modifier.padding(10.dp),
                            horizontalArrangement = Arrangement.spacedBy(12.dp),
                        ) {
                            if (!item.coverUrl.isNullOrBlank()) {
                                AsyncImage(
                                    model = item.coverUrl,
                                    contentDescription = "Capa de ${item.title}",
                                    contentScale = ContentScale.Crop,
                                    modifier = Modifier
                                        .width(56.dp)
                                        .height(80.dp)
                                        .clip(RoundedCornerShape(8.dp)),
                                )
                            } else {
                                Card(
                                    modifier = Modifier.width(56.dp).height(80.dp),
                                    shape = RoundedCornerShape(8.dp),
                                    colors = CardDefaults.cardColors(
                                        containerColor = MaterialTheme.colorScheme.surfaceContainerHighest,
                                    ),
                                ) {
                                    Box(modifier = Modifier.fillMaxSize()) {
                                        Text(
                                            text = "▤",
                                            modifier = Modifier.align(Alignment.Center),
                                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                                            style = MaterialTheme.typography.headlineMedium,
                                        )
                                    }
                                }
                            }
                            Column(
                                modifier = Modifier.weight(1f),
                                verticalArrangement = Arrangement.spacedBy(4.dp),
                            ) {
                                Text(item.title, style = MaterialTheme.typography.titleSmall)
                                Text(
                                    if (ehAnime) {
                                        item.format.label()
                                    } else {
                                        "${item.format.label()} · Fonte " +
                                            item.id.substringBefore(':')
                                    },
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                )
                                item.subtitle?.let {
                                    Text(it, style = MaterialTheme.typography.bodySmall)
                                }
                                Text(
                                    if (sourceId != null) {
                                        "Toque para ver detalhes da obra"
                                    } else {
                                        "Fonte indisponível"
                                    },
                                    style = MaterialTheme.typography.labelSmall,
                                    color = MaterialTheme.colorScheme.primary,
                                )
                                if (item.genreIds.isNotEmpty()) {
                                    Text(
                                        item.genreIds.take(3)
                                            .joinToString(" · ") { it.replaceFirstChar(Char::uppercase) },
                                        style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    )
                                }
                            }
                        }
                    }
                }
                if (
                    state.filteredItems.isEmpty() &&
                    result.failedSourceCount == 0 &&
                    !state.isSearching
                ) {
                    Text("Nenhum resultado corresponde aos filtros.", style = MaterialTheme.typography.bodyMedium)
                }
                if (state.filteredItems.size > state.visibleItemCount) {
                    Button(onClick = viewModel::showMore, modifier = Modifier.fillMaxWidth()) {
                        Text("Mostrar mais resultados")
                    }
                }
            }
        }
    }
}

@Composable
private fun EsperaDescoberta() {
    val context = LocalContext.current
    val reduzir by remember {
        context.appGraph.uiPreferences.reduceAnimations
    }.collectAsState()
    val alfa = if (reduzir) {
        0.55f
    } else {
        val transicao = rememberInfiniteTransition(
            label = "espera-descoberta",
        )
        val animado by transicao.animateFloat(
            initialValue = 0.35f,
            targetValue = 0.7f,
            animationSpec = infiniteRepeatable(
                animation = tween(durationMillis = 700),
                repeatMode = RepeatMode.Reverse,
            ),
            label = "espera-descoberta-alfa",
        )
        animado
    }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        repeat(3) {
            Card(
                modifier = Modifier.fillMaxWidth().alpha(alfa),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(
                    containerColor =
                    MaterialTheme.colorScheme.surfaceContainerLow,
                ),
            ) {
                Row(
                    modifier = Modifier.padding(10.dp),
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    Card(
                        modifier = Modifier.width(56.dp).height(80.dp),
                        shape = RoundedCornerShape(8.dp),
                        colors = CardDefaults.cardColors(
                            containerColor = MaterialTheme
                                .colorScheme.surfaceContainerHighest,
                        ),
                    ) {}
                    Column(
                        modifier = Modifier.weight(1f),
                        verticalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        Card(
                            modifier = Modifier
                                .fillMaxWidth(0.7f)
                                .height(16.dp),
                            shape = RoundedCornerShape(6.dp),
                            colors = CardDefaults.cardColors(
                                containerColor = MaterialTheme
                                    .colorScheme.surfaceContainerHighest,
                            ),
                        ) {}
                        Card(
                            modifier = Modifier
                                .fillMaxWidth(0.45f)
                                .height(12.dp),
                            shape = RoundedCornerShape(6.dp),
                            colors = CardDefaults.cardColors(
                                containerColor = MaterialTheme
                                    .colorScheme.surfaceContainerHighest,
                            ),
                        ) {}
                    }
                }
            }
        }
    }
}

private fun HomeCatalogFormat.label(): String = when (this) {
    HomeCatalogFormat.ALL -> "Todos"
    HomeCatalogFormat.MANGA -> "Mangá"
    HomeCatalogFormat.MANHWA -> "Manhwa"
    HomeCatalogFormat.MANHUA -> "Manhua"
    HomeCatalogFormat.COMIC -> "HQ"
    HomeCatalogFormat.ANIME -> "Anime"
}
