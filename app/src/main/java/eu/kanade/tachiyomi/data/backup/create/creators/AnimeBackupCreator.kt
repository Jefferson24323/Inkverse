package eu.kanade.tachiyomi.data.backup.create.creators

import android.content.Context
import app.cash.sqldelight.async.coroutines.awaitAsList
import dev.zacsweers.metro.Inject
import eu.kanade.tachiyomi.data.backup.models.BackupAnime
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeCategory
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeEpisode
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeFolder
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeHistory
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeRepository
import org.json.JSONArray
import tachiyomi.data.Database

/**
 * INKVERSE: exporta biblioteca, episodios (assistido/posicao),
 * historico, repositorios de anime cadastrados e fontes fixadas.
 * So dados do usuario; nenhuma extensao instalada entra no backup.
 */
@Inject
class AnimeBackupCreator(
    private val context: Context,
    private val database: Database,
) {

    data class Resultado(
        val animes: List<BackupAnime>,
        val repositorios: List<BackupAnimeRepository>,
        val fixadas: List<String>,
        val ultimaFonte: Long? = null,
        val categorias: List<BackupAnimeCategory> = emptyList(),
        val pastas: List<BackupAnimeFolder> = emptyList(),
    )

    suspend operator fun invoke(): Resultado {
        val queries = database.animeQueries
        val episodiosPorAnime = queries.getAllAnimeEpisodesForBackup().awaitAsList()
            .groupBy { it.anime_id }
        val historicoPorAnime = queries.getAllAnimeHistoryForBackup().awaitAsList()
            .associateBy { it.anime_id }
        val categoriasBanco = queries.getAllAnimeCategoriesForBackup()
            .awaitAsList()
        val nomeCategoria = categoriasBanco.associate { it.id to it.name }
        val categoriasPorAnime = queries
            .getAllAnimeCategoryLinksForBackup()
            .awaitAsList()
            .groupBy({ it.anime_id }, { it.category_id })
        val pastasBanco = queries.getAllAnimeFoldersForBackup()
            .awaitAsList()
        val nomePasta = pastasBanco.associate { it.id to it.name }
        val pastasPorAnime = queries
            .getAllAnimeFolderLinksForBackup()
            .awaitAsList()
            .groupBy({ it.anime_id }, { it.folder_id })
        // INKVERSE pacote 91: ids marcados pra assistir
        // depois, numa consulta so.
        val assistirDepoisIds = queries
            .getAllAnimeWatchLaterForBackup()
            .awaitAsList()
            .map { it.anime_id }
            .toSet()
        // INKVERSE pacote 94: anotacao de cada anime,
        // numa consulta so.
        val anotacoesPorAnime = queries
            .getAllAnimeNotesForBackup()
            .awaitAsList()
            .associate { it.anime_id to it.note }
        val animes = queries.getAllAnimeForBackup().awaitAsList().map { anime ->
            BackupAnime(
                source = anime.source_id,
                url = anime.url,
                title = anime.title,
                thumbnailUrl = anime.thumbnail_url,
                author = anime.author,
                artist = anime.artist,
                description = anime.description,
                genre = anime.genre,
                status = anime.status,
                favorite = anime.favorite == 1L,
                favoriteAt = anime.favorite_at,
                lastUpdate = anime.last_update,
                initialized = anime.initialized == 1L,
                episodes = episodiosPorAnime[anime.id].orEmpty().map { episodio ->
                    BackupAnimeEpisode(
                        url = episodio.url,
                        name = episodio.name,
                        episodeNumber = episodio.episode_number,
                        scanlator = episodio.scanlator,
                        summary = episodio.summary,
                        previewUrl = episodio.preview_url,
                        dateUpload = episodio.date_upload,
                        seen = episodio.seen == 1L,
                        lastPositionMs = episodio.last_position_ms,
                        durationMs = episodio.duration_ms,
                        lastSeenAt = episodio.last_seen_at,
                    )
                },
                categories = categoriasPorAnime[anime.id].orEmpty()
                    .mapNotNull { nomeCategoria[it] },
                // So capa por link vai no backup; capa da
                // galeria e arquivo deste aparelho.
                customThumbnailUrl = anime.custom_thumbnail_url
                    ?.takeIf { it.startsWith("http") },
                folders = pastasPorAnime[anime.id].orEmpty()
                    .mapNotNull { nomePasta[it] },
                watchLater = anime.id in assistirDepoisIds,
                note = anotacoesPorAnime[anime.id],
                history = historicoPorAnime[anime.id]?.let { historico ->
                    BackupAnimeHistory(
                        episodeUrl = historico.url,
                        positionMs = historico.position_ms,
                        durationMs = historico.duration_ms,
                        watchedAt = historico.watched_at,
                    )
                },
            )
        }
        val prefs = context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
        val repositorios = try {
            val array = JSONArray(prefs.getString(CHAVE_REPOSITORIOS, null) ?: "[]")
            (0 until array.length()).mapNotNull { i ->
                val item = array.optJSONObject(i) ?: return@mapNotNull null
                val url = item.optString("url")
                if (url.isBlank()) {
                    null
                } else {
                    BackupAnimeRepository(name = item.optString("nome"), indexUrl = url)
                }
            }
        } catch (e: Exception) {
            emptyList()
        }
        val fixadas = prefs.getStringSet(CHAVE_FIXADAS, emptySet()).orEmpty().toList()
        val ultimaFonte = prefs.getLong(CHAVE_ULTIMA_FONTE, -1L)
            .takeIf { it != -1L }
        val categorias = categoriasBanco.map { categoria ->
            BackupAnimeCategory(
                name = categoria.name,
                order = categoria.sort_order,
                flags = categoria.flags,
            )
        }
        val pastas = pastasBanco.map { pasta ->
            BackupAnimeFolder(
                name = pasta.name,
                order = pasta.sort_order,
                flags = pasta.flags,
            )
        }
        return Resultado(
            animes,
            repositorios,
            fixadas,
            ultimaFonte,
            categorias,
            pastas,
        )
    }

    companion object {
        const val PREFS_ANIME = "inkverse_anime"
        const val CHAVE_REPOSITORIOS = "repositorios_anime"
        const val CHAVE_FIXADAS = "fontes_anime_fixadas"
        const val CHAVE_ULTIMA_FONTE = "fonte_anime_ultima_utilizada"
    }
}
