package eu.kanade.tachiyomi.data.backup.restore.restorers

import android.content.Context
import app.cash.sqldelight.async.coroutines.awaitAsList
import app.cash.sqldelight.async.coroutines.awaitAsOneOrNull
import dev.zacsweers.metro.Inject
import eu.kanade.tachiyomi.data.backup.create.creators.AnimeBackupCreator
import eu.kanade.tachiyomi.data.backup.models.BackupAnime
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeCategory
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeFolder
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeRepository
import org.json.JSONArray
import org.json.JSONObject
import tachiyomi.data.Database

/**
 * INKVERSE: restaura anime sem duplicar (mesma fonte + url atualiza
 * o que ja existe). Favorito, assistido e posicao do backup vencem
 * quando sao "mais avancados"; o que ja esta no aparelho e nao esta
 * no backup nao e apagado. Repositorios e fixadas sao somados aos
 * ja cadastrados, sem repetir.
 */
@Inject
class AnimeRestorer(
    private val context: Context,
    private val database: Database,
) {

    suspend operator fun invoke(
        animes: List<BackupAnime>,
        repositorios: List<BackupAnimeRepository>,
        fixadas: List<String>,
        ultimaFonte: Long? = null,
        categorias: List<BackupAnimeCategory> = emptyList(),
        pastas: List<BackupAnimeFolder> = emptyList(),
    ) {
        val queries = database.animeQueries
        val idCategoriaPorNome = restaurarCategorias(categorias)
        val idPastaPorNome = restaurarPastas(pastas)
        for (anime in animes) {
            if (anime.url.isBlank()) continue
            queries.upsertAnime(
                sourceId = anime.source,
                url = anime.url,
                title = anime.title,
                thumbnailUrl = anime.thumbnailUrl,
                author = anime.author,
                artist = anime.artist,
                description = anime.description,
                genre = anime.genre,
                status = anime.status,
                lastUpdate = anime.lastUpdate,
                initialized = if (anime.initialized) 1L else 0L,
            )
            val salvo = queries.getAnimeBySourceAndUrl(anime.source, anime.url)
                .awaitAsOneOrNull() ?: continue
            // Categorias somam as que ja estao no aparelho (nao
            // apaga atribuicao que o backup nao conhece).
            for (nome in anime.categories) {
                val categoriaId = idCategoriaPorNome[nome.lowercase()]
                if (categoriaId != null) {
                    queries.insertAnimeCategoryLink(salvo.id, categoriaId)
                }
            }
            // Pastas somam as que ja estao no aparelho,
            // igual as categorias.
            for (nome in anime.folders) {
                val pastaId = idPastaPorNome[nome.lowercase()]
                if (pastaId != null) {
                    queries.insertAnimeFolderLink(salvo.id, pastaId)
                }
            }
            // Capa personalizada por link volta junto; a
            // da galeria nao vai no backup.
            val capaPersonalizada = anime.customThumbnailUrl
                ?.takeIf { it.startsWith("http") }
            if (capaPersonalizada != null) {
                queries.setAnimeCustomCover(
                    customThumbnailUrl = capaPersonalizada,
                    id = salvo.id,
                )
            }
            // INKVERSE pacote 91: assistir depois soma
            // ao que ja esta no aparelho, sem apagar
            // marcacao que o backup nao conhece.
            if (anime.watchLater) {
                queries.insertAnimeWatchLater(
                    animeId = salvo.id,
                    addedAt = System.currentTimeMillis(),
                )
            }
            // INKVERSE pacote 94: anotacao soma ao que
            // ja esta no aparelho, sem apagar texto que
            // o backup nao conhece nem duplicar ao
            // restaurar de novo.
            val anotacaoBackup = anime.note?.trim()
                ?.takeIf { it.isNotEmpty() }
            if (anotacaoBackup != null) {
                val atual = queries.getAnimeNoteByAnimeId(salvo.id)
                    .awaitAsOneOrNull()?.trim()
                val juntada = when {
                    atual.isNullOrEmpty() -> anotacaoBackup
                    atual == anotacaoBackup -> atual
                    atual.contains(anotacaoBackup) -> atual
                    else -> atual + "\n" + anotacaoBackup
                }
                if (juntada != atual) {
                    queries.upsertAnimeNote(
                        animeId = salvo.id,
                        note = juntada,
                        updatedAt = System.currentTimeMillis(),
                    )
                }
            }
            if (anime.favorite && salvo.favorite != 1L) {
                queries.setAnimeFavorite(
                    favorite = 1L,
                    favoriteAt = anime.favoriteAt ?: System.currentTimeMillis(),
                    id = salvo.id,
                )
            }
            for (episodio in anime.episodes) {
                if (episodio.url.isBlank()) continue
                queries.upsertAnimeEpisode(
                    animeId = salvo.id,
                    url = episodio.url,
                    name = episodio.name,
                    episodeNumber = episodio.episodeNumber,
                    scanlator = episodio.scanlator,
                    summary = episodio.summary,
                    previewUrl = episodio.previewUrl,
                    dateUpload = episodio.dateUpload,
                )
                queries.restoreAnimeEpisodeProgress(
                    seen = if (episodio.seen) 1L else 0L,
                    positionMs = episodio.lastPositionMs.coerceAtLeast(0),
                    durationMs = episodio.durationMs.coerceAtLeast(0),
                    lastSeenAt = episodio.lastSeenAt,
                    animeId = salvo.id,
                    url = episodio.url,
                )
            }
            val historico = anime.history
            if (historico != null && historico.episodeUrl.isNotBlank()) {
                val episodioId = queries.getAnimeEpisodeIdByUrl(salvo.id, historico.episodeUrl)
                    .awaitAsOneOrNull()
                if (episodioId != null) {
                    queries.upsertAnimeHistory(
                        animeId = salvo.id,
                        episodeId = episodioId,
                        positionMs = historico.positionMs.coerceAtLeast(0),
                        durationMs = historico.durationMs.coerceAtLeast(0),
                        watchedAt = historico.watchedAt,
                    )
                }
            }
        }
        restaurarRepositorios(repositorios)
        restaurarFixadas(fixadas)
        restaurarUltimaFonte(ultimaFonte)
    }

    /**
     * Cria as categorias do backup que ainda nao existem (casa
     * pelo nome, sem diferenciar maiuscula) na ordem do backup,
     * depois das que ja estao no aparelho. Devolve nome em
     * minuscula -> id, pra atribuir os animes.
     */
    private suspend fun restaurarCategorias(
        categorias: List<BackupAnimeCategory>,
    ): Map<String, Long> {
        val queries = database.animeQueries
        val porNome = queries.getAllAnimeCategoriesForBackup()
            .awaitAsList()
            .associate { it.name.lowercase() to it.id }
            .toMutableMap()
        for (categoria in categorias.sortedBy { it.order }) {
            val nome = categoria.name.trim()
            if (nome.isEmpty() || nome.lowercase() in porNome) continue
            queries.insertAnimeCategory(name = nome, flags = categoria.flags)
            val criada = queries.getAllAnimeCategoriesForBackup()
                .awaitAsList()
                .firstOrNull { it.name.equals(nome, ignoreCase = true) }
            if (criada != null) {
                porNome[nome.lowercase()] = criada.id
            }
        }
        return porNome
    }

    /**
     * Cria as pastas do backup que ainda nao existem (casa
     * pelo nome, sem diferenciar maiuscula) na ordem do
     * backup, depois das que ja estao no aparelho. Devolve
     * nome em minuscula -> id, pra atribuir os animes.
     */
    private suspend fun restaurarPastas(
        pastas: List<BackupAnimeFolder>,
    ): Map<String, Long> {
        val queries = database.animeQueries
        val porNome = queries.getAllAnimeFoldersForBackup()
            .awaitAsList()
            .associate { it.name.lowercase() to it.id }
            .toMutableMap()
        for (pasta in pastas.sortedBy { it.order }) {
            val nome = pasta.name.trim()
            if (nome.isEmpty() || nome.lowercase() in porNome) continue
            queries.insertAnimeFolder(name = nome, flags = pasta.flags)
            val criada = queries.getAllAnimeFoldersForBackup()
                .awaitAsList()
                .firstOrNull { it.name.equals(nome, ignoreCase = true) }
            if (criada != null) {
                porNome[nome.lowercase()] = criada.id
            }
        }
        return porNome
    }

    private fun restaurarUltimaFonte(ultimaFonte: Long?) {
        // Backup antigo nao tem o campo: nao apaga a ultima
        // fonte que ja esta no aparelho.
        if (ultimaFonte == null) return
        context.getSharedPreferences(AnimeBackupCreator.PREFS_ANIME, Context.MODE_PRIVATE)
            .edit()
            .putLong(AnimeBackupCreator.CHAVE_ULTIMA_FONTE, ultimaFonte)
            .apply()
    }

    private fun restaurarRepositorios(repositorios: List<BackupAnimeRepository>) {
        if (repositorios.isEmpty()) return
        val prefs = context.getSharedPreferences(AnimeBackupCreator.PREFS_ANIME, Context.MODE_PRIVATE)
        val atuais = try {
            val array = JSONArray(prefs.getString(AnimeBackupCreator.CHAVE_REPOSITORIOS, null) ?: "[]")
            (0 until array.length()).mapNotNull { i ->
                val item = array.optJSONObject(i) ?: return@mapNotNull null
                val url = item.optString("url")
                if (url.isBlank()) null else item.optString("nome") to url
            }
        } catch (e: Exception) {
            emptyList()
        }
        val urls = atuais.map { it.second }.toMutableSet()
        val mesclados = atuais.toMutableList()
        for (repositorio in repositorios) {
            if (repositorio.indexUrl.isNotBlank() && urls.add(repositorio.indexUrl)) {
                mesclados += repositorio.name to repositorio.indexUrl
            }
        }
        val array = JSONArray()
        for ((nome, url) in mesclados) {
            array.put(JSONObject().put("nome", nome).put("url", url))
        }
        prefs.edit().putString(AnimeBackupCreator.CHAVE_REPOSITORIOS, array.toString()).apply()
    }

    private fun restaurarFixadas(fixadas: List<String>) {
        if (fixadas.isEmpty()) return
        val prefs = context.getSharedPreferences(AnimeBackupCreator.PREFS_ANIME, Context.MODE_PRIVATE)
        val atuais = prefs.getStringSet(AnimeBackupCreator.CHAVE_FIXADAS, emptySet()).orEmpty()
        prefs.edit()
            .putStringSet(AnimeBackupCreator.CHAVE_FIXADAS, atuais + fixadas)
            .apply()
    }
}
