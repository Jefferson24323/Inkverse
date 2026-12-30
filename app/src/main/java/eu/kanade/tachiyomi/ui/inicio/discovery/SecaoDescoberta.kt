package eu.kanade.tachiyomi.ui.inicio.discovery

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
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.inkverse.feature.home.discovery.HomeCatalogFormat
import coil3.compose.AsyncImage
import dev.zacsweers.metrox.viewmodel.metroViewModel
import mihon.core.navigation.DiscoveryMangaDetailsRoute
import mihon.core.navigation.LocalNavigator

// Textos fixos em português (limite do pacote 75: extração pra
// recursos de idioma fica pra uma passada futura).
@Composable
fun SecaoDescoberta() {
    val viewModel = metroViewModel<DiscoveryViewModel>()
    val navigator = LocalNavigator.current
    val state by viewModel.state.collectAsStateWithLifecycle()

    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Descobrir conteúdo", style = MaterialTheme.typography.titleMedium)
        Row(
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            OutlinedTextField(
                value = state.query,
                onValueChange = viewModel::updateQuery,
                modifier = Modifier.weight(1f).height(52.dp),
                singleLine = true,
                placeholder = {
                    Text(
                        "Pesquisar mangás e quadrinhos",
                        maxLines = 1,
                    )
                },
            )
            Button(
                onClick = viewModel::search,
                enabled = !state.isSearching && state.query.isNotBlank(),
                modifier = Modifier.height(52.dp),
            ) { Text("Buscar") }
        }

        if (state.isSearching) {
            CircularProgressIndicator()
        }
        state.errorMessage?.let {
            Text(it, color = MaterialTheme.colorScheme.error)
        }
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
                val sourceId = item.id.substringBefore(':').toLongOrNull()
                Card(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable(enabled = sourceId != null) {
                            sourceId?.let {
                                navigator.push(
                                    DiscoveryMangaDetailsRoute(
                                        it,
                                        item.id.substringAfter(':'),
                                        item.title,
                                    ),
                                )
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
                                "${item.format.label()} · Fonte ${item.id.substringBefore(':')}",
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
            if (state.filteredItems.isEmpty() && result.failedSourceCount == 0) {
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

private fun HomeCatalogFormat.label(): String = when (this) {
    HomeCatalogFormat.ALL -> "Todos"
    HomeCatalogFormat.MANGA -> "Mangá"
    HomeCatalogFormat.MANHWA -> "Manhwa"
    HomeCatalogFormat.MANHUA -> "Manhua"
    HomeCatalogFormat.COMIC -> "HQ"
    HomeCatalogFormat.ANIME -> "Anime"
}
