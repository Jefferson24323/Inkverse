package eu.kanade.tachiyomi.ui.inicio.continuefeed

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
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
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.inkverse.domain.progress.ProgressMediaType
import app.inkverse.domain.progress.UnifiedProgressEntry
import coil3.compose.AsyncImage
import dev.zacsweers.metrox.viewmodel.metroViewModel
import eu.kanade.domain.ui.model.AppLayout
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco
import eu.kanade.tachiyomi.ui.browse.anime.HistoricoAnimeSalvo
import eu.kanade.tachiyomi.ui.browse.anime.modoAnonimoAtivo
import eu.kanade.tachiyomi.ui.browse.anime.retomarEpisodioSalvo
import eu.kanade.tachiyomi.ui.reader.ReaderActivity
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import tachiyomi.domain.manga.model.MangaCover
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource

// Textos fixos em português (limite do pacote 75: extração pra
// recursos de idioma fica pra uma passada futura).
@Composable
fun SecaoContinuarUnificado(
    filtroMidia: Int? = null,
    onVerTudo: (() -> Unit)? = null,
) {
    val context = LocalContext.current
    val viewModel = metroViewModel<UnifiedProgressViewModel>()
    val state by viewModel.state.collectAsStateWithLifecycle()
    val scope = rememberCoroutineScope()
    var animeHistory by remember { mutableStateOf<List<HistoricoAnimeSalvo>>(emptyList()) }
    var animeHistoryLoaded by remember { mutableStateOf(false) }
    var activeKey by remember { mutableStateOf<String?>(null) }
    var actionError by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(state.entries) {
        animeHistoryLoaded = false
        animeHistory = if (modoAnonimoAtivo(context)) {
            emptyList()
        } else {
            try {
                AnimeBanco.continuarAssistindo(context, limite = 50L)
            } catch (error: CancellationException) {
                throw error
            } catch (_: Exception) {
                emptyList()
            }
        }
        animeHistoryLoaded = true
    }

    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        viewModel.refresh()
    }

    val semAnonimo = if (modoAnonimoAtivo(context)) {
        state.entries.filter { it.mediaType == ProgressMediaType.MANGA }
    } else {
        state.entries
    }
    // INKVERSE pacote 183: chips do Inicio filtram a fileira
    // (0 = manga, 1 = anime, null = os dois).
    val visibleEntries = when (filtroMidia) {
        0 -> semAnonimo.filter {
            it.mediaType == ProgressMediaType.MANGA
        }
        1 -> semAnonimo.filter {
            it.mediaType == ProgressMediaType.ANIME
        }
        else -> semAnonimo
    }

    if (state.isLoading && visibleEntries.isEmpty()) {
        Row(
            modifier = Modifier.fillMaxWidth().padding(vertical = 8.dp),
            horizontalArrangement = Arrangement.spacedBy(10.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            CircularProgressIndicator(modifier = Modifier.size(18.dp), strokeWidth = 2.dp)
            Text("Carregando seu progresso…", style = MaterialTheme.typography.bodySmall)
        }
        return
    }

    if (visibleEntries.isEmpty() && state.errorMessage == null) return

    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(
                text = "Continuar lendo e assistindo",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                modifier = Modifier.weight(1f),
            )
            if (onVerTudo != null) {
                TextButton(onClick = onVerTudo) {
                    Text(
                        stringResource(MR.strings.ink_ver_tudo) +
                            " >",
                        color = MaterialTheme.colorScheme.primary,
                    )
                }
            }
        }
        state.errorMessage?.let { message ->
            Text(message, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error)
        }
        actionError?.let { message ->
            Text(message, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error)
        }
        LazyRow(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            items(visibleEntries, key = { it.stableKey }) { entry ->
                CartaoProgressoUnificado(
                    entry = entry,
                    isActive = activeKey == entry.stableKey,
                    onClick = {
                        if (activeKey == null) {
                            actionError = null
                            when (entry.mediaType) {
                                ProgressMediaType.MANGA -> {
                                    val mangaId = entry.mediaId.toLongOrNull()
                                    val chapterId = entry.itemId.toLongOrNull()
                                    if (mangaId == null || chapterId == null) {
                                        actionError = "Não foi possível identificar este capítulo salvo."
                                    } else {
                                        context.startActivity(
                                            ReaderActivity.newIntent(context, mangaId, chapterId),
                                        )
                                    }
                                }
                                ProgressMediaType.ANIME -> {
                                    if (!animeHistoryLoaded) {
                                        actionError = "Carregando os dados do episódio. " +
                                            "Tente novamente em instantes."
                                    } else {
                                        val episodeId = entry.itemId.toLongOrNull()
                                        val saved = animeHistory.firstOrNull { it.episodioId == episodeId }
                                        if (saved == null) {
                                            actionError = "O episódio não está disponível para retomada. " +
                                                "Abra o anime pela biblioteca."
                                        } else {
                                            activeKey = entry.stableKey
                                            scope.launch {
                                                actionError = retomarEpisodioSalvo(context, saved)
                                                activeKey = null
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    },
                )
            }
        }
    }
}

// INKVERSE pacote 353: capa do Continuar
// com a fonte junto nos dois lados, nao
// a URL crua (340). Sem fonte guardada,
// cai na URL como antes.
private fun modeloCapaContinuar(
    entry: UnifiedProgressEntry,
): Any? {
    val url = entry.thumbnailUrl ?: return null
    val fonteId = entry.sourceId ?: return url
    return if (entry.mediaType ==
        ProgressMediaType.ANIME
    ) {
        CapaFonteAnime(
            fonteId = fonteId,
            url = url,
            naBiblioteca = true,
        )
    } else {
        MangaCover(
            mangaId = entry.mediaId.toLongOrNull()
                ?: 0L,
            sourceId = fonteId,
            isMangaFavorite = true,
            url = url,
            lastModified = null,
        )
    }
}

@Composable
private fun CartaoProgressoUnificado(
    entry: UnifiedProgressEntry,
    isActive: Boolean,
    onClick: () -> Unit,
) {
    Column(modifier = Modifier.width(132.dp)) {
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .aspectRatio(16f / 10f)
                .clip(RoundedCornerShape(12.dp))
                .background(MaterialTheme.colorScheme.surfaceVariant)
                .clickable(onClick = onClick),
            contentAlignment = Alignment.Center,
        ) {
            if (!entry.thumbnailUrl.isNullOrBlank()) {
                AsyncImage(
                    model = modeloCapaContinuar(entry),
                    contentDescription = entry.title,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier.fillMaxSize(),
                )
            } else {
                Text(
                    text = entry.title.take(1).uppercase(),
                    style = MaterialTheme.typography.headlineMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            Box(
                modifier = Modifier
                    .size(30.dp)
                    .clip(CircleShape)
                    .background(Color.Black.copy(alpha = 0.58f)),
                contentAlignment = Alignment.Center,
            ) {
                if (isActive) {
                    CircularProgressIndicator(modifier = Modifier.size(22.dp), color = Color.White, strokeWidth = 2.dp)
                } else {
                    Text("▶", color = Color.White, style = MaterialTheme.typography.titleMedium)
                }
            }
            if (entry.total > 0L) {
                if (LocalAppLayout.current == AppLayout.INKVERSE) {
                    // INKVERSE pacote 183: barra em gradiente
                    // roxo/ciano, igual ao print.
                    Box(
                        modifier = Modifier
                            .align(Alignment.BottomCenter)
                            .fillMaxWidth()
                            .height(4.dp)
                            .background(Color.Black.copy(alpha = 0.35f)),
                    ) {
                        Box(
                            modifier = Modifier
                                .fillMaxWidth(
                                    entry.progressFraction
                                        .coerceIn(0f, 1f),
                                )
                                .height(4.dp)
                                .background(
                                    Brush.horizontalGradient(
                                        listOf(
                                            Color(0xFF7C3AED),
                                            Color(0xFF06B6D4),
                                        ),
                                    ),
                                ),
                        )
                    }
                } else {
                    LinearProgressIndicator(
                        progress = { entry.progressFraction },
                        modifier = Modifier
                            .align(Alignment.BottomCenter)
                            .fillMaxWidth()
                            .height(4.dp),
                    )
                }
            }
        }
        Text(
            text = entry.title,
            modifier = Modifier.padding(top = 6.dp),
            style = MaterialTheme.typography.bodySmall,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
        )
        Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
            Text(
                text = if (entry.mediaType == ProgressMediaType.MANGA) "Mangá" else "Anime",
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.primary,
            )
            Text(
                "·",
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Text(
                text = entry.itemTitle,
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f, fill = false),
            )
            if (entry.total > 0L) {
                Text(
                    text = "· " +
                        (entry.progressFraction * 100).toInt() + "%",
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1,
                )
            }
        }
    }
}
