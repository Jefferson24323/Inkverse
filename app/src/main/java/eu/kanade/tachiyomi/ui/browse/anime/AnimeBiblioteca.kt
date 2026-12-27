package eu.kanade.tachiyomi.ui.browse.anime

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.PrimaryTabRow
import androidx.compose.material3.Tab
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import coil3.compose.AsyncImage
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.ui.library.LibraryTab
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.LocalNavigator
import tachiyomi.presentation.core.components.material.TabText

/**
 * INKVERSE fase 3a: biblioteca de animes.
 *
 * A aba Biblioteca ganha a divisão Mangás | Animes (como o Navegar
 * já tem): Mangás continua exatamente como era; Animes mostra os
 * salvos em grade de capas com o título sobre degradê e selo de
 * episódios não assistidos, no padrão visual novo da área de animes.
 */

@Composable
fun BibliotecaComAnimes() {
    var midia by remember { mutableIntStateOf(0) }
    Column(modifier = Modifier.fillMaxSize()) {
        PrimaryTabRow(selectedTabIndex = midia) {
            Tab(
                selected = midia == 0,
                onClick = { midia = 0 },
                text = { TabText(text = "Mangás") },
                unselectedContentColor = MaterialTheme.colorScheme.onSurface,
            )
            Tab(
                selected = midia == 1,
                onClick = { midia = 1 },
                text = { TabText(text = "Animes") },
                unselectedContentColor = MaterialTheme.colorScheme.onSurface,
            )
        }
        Box(modifier = Modifier.weight(1f)) {
            if (midia == 0) {
                LibraryTab()
            } else {
                BibliotecaAnimesContent()
            }
        }
    }
}

@Composable
private fun BibliotecaAnimesContent() {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    var animes by remember { mutableStateOf<List<AnimeSalvo>>(emptyList()) }
    var carregou by remember { mutableStateOf(false) }
    var recarregar by remember { mutableIntStateOf(0) }

    LaunchedEffect(recarregar) {
        animes = runCatching { AnimeBanco.biblioteca(context) }
            .getOrDefault(emptyList())
        carregou = true
    }
    // Voltou dos detalhes (salvou/removeu): recarrega a grade.
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        recarregar++
    }

    if (carregou && animes.isEmpty()) {
        Box(
            modifier = Modifier
                .fillMaxSize()
                .padding(24.dp),
            contentAlignment = Alignment.Center,
        ) {
            Text(
                text = "Nenhum anime salvo ainda.\n\nAbra um anime numa fonte e " +
                    "toque em \"Salvar na biblioteca\" pra ele aparecer aqui.",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        return
    }

    LazyVerticalGrid(
        columns = GridCells.Adaptive(minSize = 110.dp),
        contentPadding = PaddingValues(12.dp),
        horizontalArrangement = Arrangement.spacedBy(10.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
        modifier = Modifier.fillMaxSize(),
    ) {
        items(animes, key = { it.id }) { anime ->
            CapaAnimeBiblioteca(anime) {
                AnimeFontes.lembrarAnime(
                    anime.fonteId,
                    SAnime.create().apply {
                        url = anime.url
                        title = anime.titulo
                        thumbnail_url = anime.capa
                    },
                )
                navigator.push(AnimeDetailsRoute(anime.fonteId, anime.url))
            }
        }
    }
}

@Composable
private fun CapaAnimeBiblioteca(anime: AnimeSalvo, onClick: () -> Unit) {
    Box(
        modifier = Modifier
            .aspectRatio(0.68f)
            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .clickable(onClick = onClick),
    ) {
        if (!anime.capa.isNullOrBlank()) {
            AsyncImage(
                model = anime.capa,
                contentDescription = anime.titulo,
                contentScale = ContentScale.Crop,
                modifier = Modifier.fillMaxSize(),
            )
        } else {
            Text(
                text = anime.titulo.take(1).uppercase(),
                style = MaterialTheme.typography.headlineLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.align(Alignment.Center),
            )
        }
        if (anime.totalEpisodios > 0 && anime.naoAssistidos > 0) {
            Text(
                text = anime.naoAssistidos.toString(),
                style = MaterialTheme.typography.labelMedium,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onPrimary,
                modifier = Modifier
                    .align(Alignment.TopEnd)
                    .padding(6.dp)
                    .background(
                        color = MaterialTheme.colorScheme.primary,
                        shape = RoundedCornerShape(50),
                    )
                    .padding(horizontal = 8.dp, vertical = 2.dp),
            )
        }
        Box(
            modifier = Modifier
                .align(Alignment.BottomCenter)
                .fillMaxWidth()
                .background(
                    Brush.verticalGradient(
                        listOf(Color.Transparent, Color.Black.copy(alpha = 0.78f)),
                    ),
                )
                .padding(horizontal = 8.dp, vertical = 8.dp),
        ) {
            Text(
                text = anime.titulo,
                style = MaterialTheme.typography.bodySmall,
                fontWeight = FontWeight.SemiBold,
                color = Color.White,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
            )
        }
    }
}
