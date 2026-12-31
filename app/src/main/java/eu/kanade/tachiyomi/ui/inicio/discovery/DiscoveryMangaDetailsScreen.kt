package eu.kanade.tachiyomi.ui.inicio.discovery

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import coil3.compose.AsyncImage
import eu.kanade.tachiyomi.source.model.SChapter
import eu.kanade.tachiyomi.source.model.SManga
import eu.kanade.tachiyomi.source.online.HttpSource
import eu.kanade.tachiyomi.ui.reader.ReaderActivity
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.app.di.appGraph
import mihon.core.navigation.LocalNavigator
import mihon.core.navigation.MangaRoute
import mihon.domain.manga.model.toDomainManga
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter

private data class DiscoveryMangaDetailsState(
    val manga: SManga? = null,
    val chapters: List<SChapter> = emptyList(),
    val loading: Boolean = true,
    val error: String? = null,
    val saving: Boolean = false,
    val saved: Boolean = false,
    val localMangaId: Long? = null,
    val openingChapterUrl: String? = null,
)

// Textos fixos em português (limite do pacote 75: extração pra
// recursos de idioma fica pra uma passada futura).
@Composable
fun DiscoveryMangaDetailsScreen(sourceId: Long, mangaUrl: String, title: String) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val scope = rememberCoroutineScope()
    var state by remember(sourceId, mangaUrl) { mutableStateOf(DiscoveryMangaDetailsState()) }

    val saveAndOpenManga: () -> Unit = {
        val loadedManga = state.manga
        if (loadedManga != null && !state.saving) {
            val existingId = state.localMangaId
            if (existingId != null) {
                navigator.push(MangaRoute(existingId, true))
            } else {
                state = state.copy(saving = true, error = null)
                scope.launch {
                    try {
                        val localManga = withContext(Dispatchers.IO) {
                            val persisted = context.appGraph.networkToLocalManga(
                                loadedManga.toDomainManga(sourceId),
                            )
                            // insertNetworkManga nao marca favorito: sem
                            // favoriteAt a obra nao entra na biblioteca.
                            if (!persisted.favorite) {
                                context.appGraph.updateManga
                                    .awaitUpdateFavorite(persisted.id, true)
                            }
                            persisted
                        }
                        state = state.copy(
                            saving = false,
                            saved = true,
                            localMangaId = localManga.id,
                        )
                        navigator.push(MangaRoute(localManga.id, true))
                    } catch (error: CancellationException) {
                        throw error
                    } catch (error: Exception) {
                        state = state.copy(
                            saving = false,
                            error = error.message
                                ?: "Não foi possível preparar a leitura.",
                        )
                    }
                }
            }
        }
    }

    // INKVERSE pacote 209: Abrir no capitulo sincroniza
    // os capitulos da descoberta e abre aquele capitulo
    // direto no leitor, igual ao fluxo normal (mesmo
    // caminho do deeplink): persiste a obra marcando o
    // favorito, se o capitulo ainda nao existe no banco
    // sincroniza com a fonte pelo UpdateMangaFromRemote
    // (que usa o SyncChaptersWithSource, preservando
    // lido/progresso/historico), acha o capitulo local
    // pelo endereco e abre o ReaderActivity. Capitulo
    // ja sincronizado abre sem buscar de novo. Falha
    // mostra o motivo e nao abre obra errada.
    val openChapter: (SChapter) -> Unit = { chapter ->
        val loadedManga = state.manga
        if (loadedManga != null && !state.saving) {
            state = state.copy(
                saving = true,
                openingChapterUrl = chapter.url,
                error = null,
            )
            scope.launch {
                try {
                    val ids = withContext(Dispatchers.IO) {
                        val persisted = context.appGraph.networkToLocalManga(
                            loadedManga.toDomainManga(sourceId),
                        )
                        if (!persisted.favorite) {
                            context.appGraph.updateManga
                                .awaitUpdateFavorite(persisted.id, true)
                        }
                        var localChapter = context.appGraph
                            .getChapterByUrlAndMangaId
                            .await(chapter.url, persisted.id)
                        if (localChapter == null) {
                            context.appGraph.updateMangaFromRemote(
                                persisted,
                                updateDetails = true,
                                updateChapters = true,
                                manualFetch = true,
                            ).getOrElse { throw it }
                            localChapter = context.appGraph
                                .getChapterByUrlAndMangaId
                                .await(chapter.url, persisted.id)
                        }
                        val chapterId = localChapter?.id
                            ?: error(
                                "Este capítulo não foi encontrado " +
                                    "na fonte. Tente de novo.",
                            )
                        persisted.id to chapterId
                    }
                    state = state.copy(
                        saving = false,
                        saved = true,
                        localMangaId = ids.first,
                        openingChapterUrl = null,
                    )
                    context.startActivity(
                        ReaderActivity.newIntent(
                            context,
                            ids.first,
                            ids.second,
                        ),
                    )
                } catch (error: CancellationException) {
                    throw error
                } catch (error: Exception) {
                    state = state.copy(
                        saving = false,
                        openingChapterUrl = null,
                        error = error.message
                            ?: "Não foi possível abrir o capítulo.",
                    )
                }
            }
        }
    }

    LaunchedEffect(sourceId, mangaUrl) {
        state = DiscoveryMangaDetailsState()
        try {
            val source = context.appGraph.sourceManager.getOrStub(sourceId) as? HttpSource
                ?: error("Esta fonte não está disponível ou não é uma fonte online.")
            val result = withContext(Dispatchers.IO) {
                val seed = SManga.create().apply {
                    url = mangaUrl
                    this.title = title
                }
                // API suspensa atual (fetchMangaDetails/fetchChapterList
                // devolvem Observable e estão depreciadas).
                val update = source.getMangaUpdate(
                    manga = seed,
                    chapters = emptyList(),
                    fetchDetails = true,
                    fetchChapters = true,
                )
                val details = update.manga()
                val chapters = try {
                    update.chapters()
                } catch (error: CancellationException) {
                    throw error
                } catch (error: Exception) {
                    // Falha nos capítulos mantém os detalhes.
                    emptyList()
                }
                details to chapters
            }
            state = DiscoveryMangaDetailsState(result.first, result.second, loading = false)
        } catch (error: CancellationException) {
            throw error
        } catch (error: Exception) {
            state = DiscoveryMangaDetailsState(
                loading = false,
                error = error.message ?: "Não foi possível carregar os detalhes.",
            )
        }
    }

    LazyColumn(
        modifier = Modifier.fillMaxSize().padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item {
            Button(onClick = { navigator.pop() }) { Text("Voltar") }
            Text(
                state.manga?.title?.takeIf(String::isNotBlank) ?: title,
                style = MaterialTheme.typography.headlineSmall,
            )
        }
        if (state.loading) {
            item { CircularProgressIndicator() }
        }
        state.error?.let { message ->
            item { Text(message, color = MaterialTheme.colorScheme.error) }
        }
        state.manga?.let { manga ->
            if (!manga.thumbnail_url.isNullOrBlank()) {
                item {
                    AsyncImage(
                        model = manga.thumbnail_url,
                        contentDescription = "Capa de ${manga.title}",
                        contentScale = ContentScale.Fit,
                        modifier = Modifier.fillMaxWidth().height(240.dp),
                    )
                }
            }
            item {
                Button(
                    enabled = !state.saving,
                    onClick = saveAndOpenManga,
                ) {
                    Text(
                        when {
                            state.saving -> "Preparando..."
                            state.localMangaId != null -> "Abrir obra na biblioteca"
                            else -> "Adicionar à biblioteca e abrir"
                        },
                    )
                }
            }
            item {
                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    manga.author?.takeIf(String::isNotBlank)?.let { Text("Autor: $it") }
                    manga.artist?.takeIf(String::isNotBlank)?.let { Text("Artista: $it") }
                    Text("Status: ${statusLabel(manga.status)}")
                    if (manga.genres.isNotEmpty()) {
                        Text(manga.genres.joinToString(" · "))
                    }
                    Text(
                        manga.description?.takeIf(String::isNotBlank)
                            ?: "Esta fonte não forneceu uma sinopse.",
                    )
                }
            }
            item {
                Text(
                    "Capítulos (${state.chapters.size})",
                    style = MaterialTheme.typography.titleMedium,
                )
            }
            items(state.chapters) { chapter ->
                Row(
                    modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp),
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    Column(modifier = Modifier.weight(1f).padding(end = 8.dp)) {
                        Text(chapter.name, style = MaterialTheme.typography.bodyMedium)
                        chapter.date_upload.takeIf { it > 0L }?.let { uploadedAt ->
                            Text(
                                "Publicado em ${formatUploadDate(uploadedAt)}",
                                style = MaterialTheme.typography.labelSmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                    }
                    Button(
                        enabled = !state.saving,
                        onClick = { openChapter(chapter) },
                    ) {
                        Text(
                            if (state.openingChapterUrl == chapter.url) {
                                "Abrindo..."
                            } else {
                                "Abrir"
                            },
                        )
                    }
                }
            }
        }
    }
}

private val uploadDateFormatter: DateTimeFormatter =
    DateTimeFormatter.ofPattern("dd/MM/yyyy").withZone(ZoneId.systemDefault())

// date_upload e epoch em milissegundos: formata em vez de exibir o numero cru.
private fun formatUploadDate(epochMillis: Long): String =
    uploadDateFormatter.format(Instant.ofEpochMilli(epochMillis))

private fun statusLabel(status: Int): String = when (status) {
    SManga.ONGOING -> "Em andamento"
    SManga.COMPLETED -> "Concluído"
    SManga.LICENSED -> "Licenciado"
    SManga.PUBLISHING_FINISHED -> "Publicação encerrada"
    SManga.CANCELLED -> "Cancelado"
    SManga.ON_HIATUS -> "Em hiato"
    SManga.DROPPED -> "Abandonado"
    SManga.UPCOMING -> "Em breve"
    else -> "Desconhecido"
}
