package eu.kanade.tachiyomi.ui.inicio.discovery

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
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
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.inkverse.feature.home.discovery.HomeCatalogFormat
import dev.zacsweers.metrox.viewmodel.metroViewModel

// Textos fixos em português (limite do pacote 75: extração pra
// recursos de idioma fica pra uma passada futura).
@Composable
fun SecaoDescoberta() {
    val viewModel = metroViewModel<DiscoveryViewModel>()
    val state by viewModel.state.collectAsStateWithLifecycle()

    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("Descobrir conteúdo", style = MaterialTheme.typography.titleMedium)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedTextField(
                value = state.query,
                onValueChange = viewModel::updateQuery,
                modifier = Modifier.weight(1f),
                singleLine = true,
                label = { Text("Pesquisar mangás e quadrinhos") },
            )
            Button(
                onClick = viewModel::search,
                enabled = !state.isSearching && state.query.isNotBlank(),
                modifier = Modifier.padding(top = 8.dp),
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
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(12.dp),
                    colors = CardDefaults.cardColors(
                        containerColor = MaterialTheme.colorScheme.surfaceContainerLow,
                    ),
                ) {
                    Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                        Text(item.title, style = MaterialTheme.typography.titleSmall)
                        Text(
                            "${item.format.label()} · ${item.id.substringBefore(':')}",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                        item.subtitle?.let {
                            Text(it, style = MaterialTheme.typography.bodySmall)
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
