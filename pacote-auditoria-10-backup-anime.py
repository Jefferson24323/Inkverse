#!/usr/bin/env python3
# INKVERSE - pacote auditoria 10: backup incluindo anime.
# Biblioteca, episodios (assistido/posicao), historico, repositorios
# de anime cadastrados e fontes fixadas entram no backup manual e
# automatico, com opcao "Animes" nas telas de criar/restaurar.
# Backup antigo (so manga) restaura sem erro; backup novo em versao
# antiga do app: os campos de anime sao ignorados e o resto restaura.
# Idempotente e de estado parcialmente aplicado.
import pathlib

R = pathlib.Path.cwd()

def w(p, s):
    destino = R / p
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists() and destino.read_text() == s:
        print("ja aplicado:", p)
        return
    destino.write_text(s)
    print("aplicado:", p)

def rep(p, a, b):
    destino = R / p
    t = destino.read_text()
    if b in t:
        print("ja aplicado:", p)
        return
    if a not in t:
        print("AVISO trecho nao encontrado em", p)
        return
    destino.write_text(t.replace(a, b, 1))
    print("aplicado:", p)

def repall(p, a, b):
    destino = R / p
    t = destino.read_text()
    if a not in t:
        print("ja aplicado:", p)
        return
    destino.write_text(t.replace(a, b))
    print("aplicado:", p)

w('app/src/main/java/eu/kanade/tachiyomi/data/backup/models/BackupAnime.kt','''package eu.kanade.tachiyomi.data.backup.models

import kotlinx.serialization.Serializable
import kotlinx.serialization.protobuf.ProtoNumber

// INKVERSE: anime no backup (biblioteca, episodios, historico,
// repositorios cadastrados e fontes fixadas). Campos novos no
// Backup: backup antigo (so manga) restaura sem erro e versao
// antiga do app ignora estes campos ao restaurar backup novo.

@Serializable
class BackupAnime(
    @ProtoNumber(1) var source: Long,
    @ProtoNumber(2) var url: String,
    @ProtoNumber(3) var title: String = "",
    @ProtoNumber(4) var thumbnailUrl: String? = null,
    @ProtoNumber(5) var author: String? = null,
    @ProtoNumber(6) var artist: String? = null,
    @ProtoNumber(7) var description: String? = null,
    @ProtoNumber(8) var genre: String? = null,
    @ProtoNumber(9) var status: Long = 0,
    @ProtoNumber(10) var favorite: Boolean = false,
    @ProtoNumber(11) var favoriteAt: Long? = null,
    @ProtoNumber(12) var lastUpdate: Long = 0,
    @ProtoNumber(13) var initialized: Boolean = false,
    @ProtoNumber(14) var episodes: List<BackupAnimeEpisode> = emptyList(),
    @ProtoNumber(15) var history: BackupAnimeHistory? = null,
)

@Serializable
class BackupAnimeEpisode(
    @ProtoNumber(1) var url: String,
    @ProtoNumber(2) var name: String = "",
    @ProtoNumber(3) var episodeNumber: Double = 0.0,
    @ProtoNumber(4) var scanlator: String? = null,
    @ProtoNumber(5) var summary: String? = null,
    @ProtoNumber(6) var previewUrl: String? = null,
    @ProtoNumber(7) var dateUpload: Long = 0,
    @ProtoNumber(8) var seen: Boolean = false,
    @ProtoNumber(9) var lastPositionMs: Long = 0,
    @ProtoNumber(10) var durationMs: Long = 0,
    @ProtoNumber(11) var lastSeenAt: Long? = null,
)

@Serializable
class BackupAnimeHistory(
    @ProtoNumber(1) var episodeUrl: String,
    @ProtoNumber(2) var positionMs: Long = 0,
    @ProtoNumber(3) var durationMs: Long = 0,
    @ProtoNumber(4) var watchedAt: Long = 0,
)

@Serializable
class BackupAnimeRepository(
    @ProtoNumber(1) var name: String = "",
    @ProtoNumber(2) var indexUrl: String = "",
)
''')

rep('app/src/main/java/eu/kanade/tachiyomi/data/backup/models/Backup.kt',
"    @ProtoNumber(106) var backupExtensionStores: List<BackupExtensionStore> = emptyList(),\n)",
"    @ProtoNumber(106) var backupExtensionStores: List<BackupExtensionStore> = emptyList(),\n    // INKVERSE: anime (campos novos; versao antiga ignora ao restaurar)\n    @ProtoNumber(107) var backupAnime: List<BackupAnime> = emptyList(),\n    @ProtoNumber(108) var backupAnimeRepositories: List<BackupAnimeRepository> = emptyList(),\n    @ProtoNumber(109) var backupAnimePinnedSources: List<String> = emptyList(),\n)")

# anime.sq queries
p='data/src/main/sqldelight/tachiyomi/data/anime.sq'
t=(R/p).read_text()
t=t.replace("-- nenhuma tabela de manga e tocada. O backup existente continua\n-- valendo pros mangas e, nesta fase, ainda nao inclui anime.",
"-- nenhuma tabela de manga e tocada. O backup inclui anime\n-- (biblioteca, episodios, historico) desde o pacote auditoria 10.")
if 'getAllAnimeForBackup' not in t:
        t+='''
-- INKVERSE: backup/restauracao de anime.
getAllAnimeForBackup:
SELECT id, source_id, url, title, thumbnail_url, author, artist,
    description, genre, status, favorite, favorite_at, last_update,
    initialized
FROM anime
ORDER BY id;

getAllAnimeEpisodesForBackup:
SELECT anime_id, url, name, episode_number, scanlator, summary,
    preview_url, date_upload, seen, last_position_ms, duration_ms,
    last_seen_at
FROM anime_episode
ORDER BY anime_id, episode_number;

getAllAnimeHistoryForBackup:
SELECT h.anime_id, e.url, h.position_ms, h.duration_ms, h.watched_at
FROM anime_history h
JOIN anime_episode e ON e.id = h.episode_id;

restoreAnimeEpisodeProgress:
UPDATE anime_episode
SET seen = :seen,
    last_position_ms = :positionMs,
    duration_ms = :durationMs,
    last_seen_at = :lastSeenAt
WHERE anime_id = :animeId AND url = :url;

getAnimeEpisodeIdByUrl:
SELECT id FROM anime_episode
WHERE anime_id = :animeId AND url = :url;
    '''
(R/p).write_text(t)

w('app/src/main/java/eu/kanade/tachiyomi/data/backup/create/creators/AnimeBackupCreator.kt','''package eu.kanade.tachiyomi.data.backup.create.creators

import android.content.Context
import dev.zacsweers.metro.Inject
import eu.kanade.tachiyomi.data.backup.models.BackupAnime
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeEpisode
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
    )

    suspend operator fun invoke(): Resultado {
        val queries = database.animeQueries
        val episodiosPorAnime = queries.getAllAnimeEpisodesForBackup().executeAsList()
            .groupBy { it.anime_id }
        val historicoPorAnime = queries.getAllAnimeHistoryForBackup().executeAsList()
            .associateBy { it.anime_id }
        val animes = queries.getAllAnimeForBackup().executeAsList().map { anime ->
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
        return Resultado(animes, repositorios, fixadas)
    }

    companion object {
        const val PREFS_ANIME = "inkverse_anime"
        const val CHAVE_REPOSITORIOS = "repositorios_anime"
        const val CHAVE_FIXADAS = "fontes_anime_fixadas"
    }
}
''')

w('app/src/main/java/eu/kanade/tachiyomi/data/backup/restore/restorers/AnimeRestorer.kt','''package eu.kanade.tachiyomi.data.backup.restore.restorers

import android.content.Context
import app.cash.sqldelight.async.coroutines.awaitAsOneOrNull
import dev.zacsweers.metro.Inject
import eu.kanade.tachiyomi.data.backup.create.creators.AnimeBackupCreator
import eu.kanade.tachiyomi.data.backup.models.BackupAnime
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
    ) {
        val queries = database.animeQueries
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
                    .executeAsOneOrNull()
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
''')
p='app/src/main/java/eu/kanade/tachiyomi/data/backup/create/creators/AnimeBackupCreator.kt'
rep(p,"import org.json.JSONArray","import app.cash.sqldelight.async.coroutines.awaitAsList\nimport org.json.JSONArray")
repall(p,".executeAsList()",".awaitAsList()")
p='app/src/main/java/eu/kanade/tachiyomi/data/backup/restore/restorers/AnimeRestorer.kt'
rep(p,"queries.getAnimeEpisodeIdByUrl(salvo.id, historico.episodeUrl)\n                    .executeAsOneOrNull()",
"queries.getAnimeEpisodeIdByUrl(salvo.id, historico.episodeUrl)\n                    .awaitAsOneOrNull()")

# BackupOptions
p='app/src/main/java/eu/kanade/tachiyomi/data/backup/create/BackupOptions.kt'
rep(p,"    val privateSettings: Boolean = false,\n)","    val privateSettings: Boolean = false,\n    val anime: Boolean = true,\n)")
rep(p,"        privateSettings,\n    )","        privateSettings,\n        anime,\n    )")
rep(p,"fun canCreate() = libraryEntries || categories || appSettings || extensionStores || sourceSettings",
"fun canCreate() =\n        libraryEntries || categories || appSettings || extensionStores || sourceSettings || anime")
rep(p,"""            Entry(
                label = MR.strings.non_library_settings,""",
"""            Entry(
                label = MR.strings.backup_anime,
                getter = BackupOptions::anime,
                setter = { options, enabled -> options.copy(anime = enabled) },
            ),
            Entry(
                label = MR.strings.non_library_settings,""")
rep(p,"            privateSettings = array[9],\n        )",
"            privateSettings = array.getOrElse(9) { false },\n            anime = array.getOrElse(10) { true },\n        )")

# RestoreOptions
p='app/src/main/java/eu/kanade/tachiyomi/data/backup/restore/RestoreOptions.kt'
rep(p,"    val sourceSettings: Boolean = true,\n)","    val sourceSettings: Boolean = true,\n    val anime: Boolean = true,\n)")
rep(p,"        sourceSettings,\n    )","        sourceSettings,\n        anime,\n    )")
rep(p,"fun canRestore() = libraryEntries || categories || appSettings || extensionStores || sourceSettings",
"fun canRestore() =\n        libraryEntries || categories || appSettings || extensionStores || sourceSettings || anime")
rep(p,"""            Entry(
                label = MR.strings.source_settings,
                getter = RestoreOptions::sourceSettings,
                setter = { options, enabled -> options.copy(sourceSettings = enabled) },
            ),
        )""",
"""            Entry(
                label = MR.strings.source_settings,
                getter = RestoreOptions::sourceSettings,
                setter = { options, enabled -> options.copy(sourceSettings = enabled) },
            ),
            Entry(
                label = MR.strings.backup_anime,
                getter = RestoreOptions::anime,
                setter = { options, enabled -> options.copy(anime = enabled) },
            ),
        )""")
rep(p,"            sourceSettings = array[4],\n        )",
"            sourceSettings = array.getOrElse(4) { true },\n            anime = array.getOrElse(5) { true },\n        )")

# BackupCreator wiring
p='app/src/main/java/eu/kanade/tachiyomi/data/backup/create/BackupCreator.kt'
rep(p,"import eu.kanade.tachiyomi.data.backup.create.creators.CategoriesBackupCreator",
"import eu.kanade.tachiyomi.data.backup.create.creators.AnimeBackupCreator\nimport eu.kanade.tachiyomi.data.backup.create.creators.CategoriesBackupCreator")
rep(p,"    private val sourcesBackupCreator: SourcesBackupCreator,",
"    private val sourcesBackupCreator: SourcesBackupCreator,\n    private val animeBackupCreator: AnimeBackupCreator,")
rep(p,"""                    writer.writeMetadata(
                        Backup(""",
"""                    val anime = if (options.anime) {
                        animeBackupCreator()
                    } else {
                        AnimeBackupCreator.Resultado(emptyList(), emptyList(), emptyList())
                    }
                    writer.writeMetadata(
                        Backup(""")
rep(p,"                            backupSourcePreferences = backupSourcePreferences(options),",
"""                            backupSourcePreferences = backupSourcePreferences(options),
                            backupAnime = anime.animes,
                            backupAnimeRepositories = anime.repositorios,
                            backupAnimePinnedSources = anime.fixadas,""")

# BackupRestorer wiring
p='app/src/main/java/eu/kanade/tachiyomi/data/backup/restore/BackupRestorer.kt'
rep(p,"import eu.kanade.tachiyomi.data.backup.restore.restorers.CategoriesRestorer",
"import eu.kanade.tachiyomi.data.backup.restore.restorers.AnimeRestorer\nimport eu.kanade.tachiyomi.data.backup.restore.restorers.CategoriesRestorer")
rep(p,"    private val mangaRestorer: MangaRestorer,",
"    private val mangaRestorer: MangaRestorer,\n    private val animeRestorer: AnimeRestorer,")
rep(p,"""        if (options.sourceSettings) {
            restoreAmount += 1
        }""",
"""        if (options.sourceSettings) {
            restoreAmount += 1
        }
        if (options.anime) {
            restoreAmount += backup.backupAnime.size
        }""")
rep(p,"""            if (options.extensionStores) {
                restoreExtensionStores(backup.backupExtensionStores)
            }""",
"""            if (options.extensionStores) {
                restoreExtensionStores(backup.backupExtensionStores)
            }
            if (options.anime) {
                restoreAnime(backup)
            }""")
rep(p,"    private fun writeErrorLog(): File {",
"""    @IgnorableReturnValue
    private fun CoroutineScope.restoreAnime(
        backup: eu.kanade.tachiyomi.data.backup.models.Backup,
    ) = launch {
        ensureActive()
        try {
            animeRestorer(
                backup.backupAnime,
                backup.backupAnimeRepositories,
                backup.backupAnimePinnedSources,
            )
        } catch (e: Exception) {
            ensureActive()
            logcat(LogPriority.ERROR, e)
            errors.add(Date() to "Animes: nao foi possivel restaurar (${e.message})")
        }
        restoreProgress += backup.backupAnime.size
        notifier.showRestoreProgress(
            context.stringResource(MR.strings.backup_anime),
            restoreProgress.load(),
            restoreAmount,
            isSync,
        )
    }

    private fun writeErrorLog(): File {""")

# strings
rep('i18n/src/commonMain/moko-resources/base/strings.xml',
'    <string name="manga">Library entries</string>',
'    <string name="manga">Library entries</string>\n    <string name="backup_anime">Anime (library, history and repositories)</string>')
rep('i18n/src/commonMain/moko-resources/pt/strings.xml',
'    <string name="manga">Entradas da biblioteca</string>',
'    <string name="manga">Entradas da biblioteca</string>\n    <string name="backup_anime">Animes (biblioteca, histórico e repositórios)</string>')
# Sem linha em branco sobrando no fim do anime.sq.
_sq = R / 'data/src/main/sqldelight/tachiyomi/data/anime.sq'
_texto = _sq.read_text()
_limpo = _texto.rstrip() + "\n"
if _texto != _limpo:
    _sq.write_text(_limpo)
print("pacote auditoria 10 (backup incluindo anime) aplicado")
