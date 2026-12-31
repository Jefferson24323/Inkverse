package eu.kanade.tachiyomi.data.backup.restore.restorers

import android.content.Context
import app.cash.sqldelight.async.coroutines.awaitAsList
import app.cash.sqldelight.async.coroutines.awaitAsOneOrNull
import dev.zacsweers.metro.Inject
import eu.kanade.tachiyomi.data.backup.create.creators.AnimeBackupCreator
import eu.kanade.tachiyomi.data.backup.models.BackupAnime
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeCategory
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeDownload
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeFolder
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeRepository
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeSavedSearch
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeStorePreferences
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeTracker
import eu.kanade.tachiyomi.data.backup.models.BooleanPreferenceValue
import eu.kanade.tachiyomi.data.backup.models.FloatPreferenceValue
import eu.kanade.tachiyomi.data.backup.models.IntPreferenceValue
import eu.kanade.tachiyomi.data.backup.models.LongPreferenceValue
import eu.kanade.tachiyomi.data.backup.models.StringPreferenceValue
import eu.kanade.tachiyomi.data.backup.models.StringSetPreferenceValue
import eu.kanade.tachiyomi.ui.browse.anime.AnimeDownloads
import eu.kanade.tachiyomi.ui.browse.anime.AnimeFeed
import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes
import eu.kanade.tachiyomi.ui.browse.anime.BuscaSalvaFeed
import eu.kanade.tachiyomi.ui.browse.anime.EpisodioSalvo
import eu.kanade.tachiyomi.ui.browse.anime.resolverEpisodioVizinho
import kotlinx.coroutines.CancellationException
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
        // INKVERSE pacote 197: backup completo, com as
        // opcoes granulares da tela de restaurar.
        trackers: List<BackupAnimeTracker> = emptyList(),
        preferencias: List<BackupAnimeStorePreferences> = emptyList(),
        preferenciasPrivadas: List<BackupAnimeStorePreferences> = emptyList(),
        filaDownloads: List<BackupAnimeDownload> = emptyList(),
        // INKVERSE pacote 208: backup do Navegar anime.
        fontesDesativadas: List<String> = emptyList(),
        buscasSalvas: List<BackupAnimeSavedSearch> = emptyList(),
        preferenciasFontes: List<BackupAnimeStorePreferences> = emptyList(),
        preferenciasFontesPrivadas: List<BackupAnimeStorePreferences> = emptyList(),
        incluirHistorico: Boolean = true,
        incluirTrackers: Boolean = true,
        incluirFilaDownloads: Boolean = true,
        incluirPreferencias: Boolean = true,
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
            if (incluirHistorico && historico != null &&
                historico.episodeUrl.isNotBlank()
            ) {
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
        if (incluirTrackers) {
            restaurarTrackers(trackers)
        }
        if (incluirPreferencias) {
            // Pacote 208: guarda o Navegar atual antes,
            // porque backup antigo traz desativadas e
            // buscas salvas dentro das preferencias
            // gerais e sobrescreveria o aparelho.
            val desativadasAtuais = context
                .getSharedPreferences(
                    AnimeBackupCreator.PREFS_ANIME,
                    Context.MODE_PRIVATE,
                )
                .getStringSet(
                    AnimeBackupCreator.CHAVE_DESATIVADAS,
                    emptySet(),
                )
                .orEmpty()
            val buscasAtuais = AnimeFeed.carregar(context)
            restaurarPreferencias(preferencias)
            // Privada so existe no arquivo se o backup foi
            // criado com "configuracoes privadas" ligado,
            // igual ao manga: restaurar aplica o que veio.
            restaurarPreferencias(preferenciasPrivadas)
            restaurarNavegarAnime(
                desativadasAtuais = desativadasAtuais,
                buscasAtuais = buscasAtuais,
                fontesDesativadas = fontesDesativadas,
                buscasSalvas = buscasSalvas,
                preferenciasFontes = preferenciasFontes,
                preferenciasFontesPrivadas = preferenciasFontesPrivadas,
            )
        }
        if (incluirFilaDownloads) {
            restaurarFilaDownloads(filaDownloads)
        }
    }

    // INKVERSE pacote 197: vinculo de tracker soma sem
    // sobrescrever vinculo que ja esta no aparelho
    // (restaurar backup antigo nao desfaz o atual).
    private fun restaurarTrackers(
        trackers: List<BackupAnimeTracker>,
    ) {
        if (trackers.isEmpty()) return
        val prefs = context.getSharedPreferences(
            AnimeBackupCreator.PREFS_MONITORAMENTO,
            Context.MODE_PRIVATE,
        )
        val editor = prefs.edit()
        for (tracker in trackers) {
            if (tracker.service.isBlank() ||
                tracker.url.isBlank() || tracker.remoteId <= 0
            ) {
                continue
            }
            val chave = "vinculo:" + tracker.service + ":" +
                tracker.source + "|" + tracker.url
            if (prefs.getLong(chave, 0L) > 0) continue
            editor.putLong(chave, tracker.remoteId)
            if (tracker.title.isNotBlank()) {
                editor.putString(chave + ":titulo", tracker.title)
            }
        }
        editor.apply()
    }

    // INKVERSE pacote 197: preferencias do anime/player/
    // downloads de volta pros arquivos conhecidos. Nome
    // de arquivo fora da lista e ignorado, pra backup
    // adulterado nao escrever em qualquer preferencia.
    private fun restaurarPreferencias(
        lista: List<BackupAnimeStorePreferences>,
    ) {
        for (arquivo in lista) {
            if (arquivo.store !in
                AnimeBackupCreator.ARQUIVOS_PREFERENCIAS
            ) {
                continue
            }
            val editor = context.getSharedPreferences(
                arquivo.store,
                Context.MODE_PRIVATE,
            ).edit()
            for (preferencia in arquivo.prefs) {
                when (val valor = preferencia.value) {
                    is IntPreferenceValue -> editor.putInt(
                        preferencia.key,
                        valor.value,
                    )
                    is LongPreferenceValue -> editor.putLong(
                        preferencia.key,
                        valor.value,
                    )
                    is FloatPreferenceValue -> editor.putFloat(
                        preferencia.key,
                        valor.value,
                    )
                    is BooleanPreferenceValue -> editor.putBoolean(
                        preferencia.key,
                        valor.value,
                    )
                    is StringPreferenceValue -> editor.putString(
                        preferencia.key,
                        valor.value,
                    )
                    is StringSetPreferenceValue ->
                        editor.putStringSet(
                            preferencia.key,
                            valor.value,
                        )
                }
            }
            editor.apply()
        }
    }

    // INKVERSE pacote 208: Navegar anime de volta
    // somando, sem apagar o que ja esta no aparelho:
    // fontes desativadas juntam, buscas salvas do
    // Feed juntam pelo id e as preferencias de cada
    // fonte voltam pro arquivo source_<id> dela.
    // Nome de arquivo fora do padrao e ignorado, pra
    // backup adulterado nao escrever em qualquer
    // preferencia.
    private fun restaurarNavegarAnime(
        desativadasAtuais: Set<String>,
        buscasAtuais: List<BuscaSalvaFeed>,
        fontesDesativadas: List<String>,
        buscasSalvas: List<BackupAnimeSavedSearch>,
        preferenciasFontes: List<BackupAnimeStorePreferences>,
        preferenciasFontesPrivadas: List<BackupAnimeStorePreferences>,
    ) {
        val prefs = context.getSharedPreferences(
            AnimeBackupCreator.PREFS_ANIME,
            Context.MODE_PRIVATE,
        )
        val desativadasAgora = prefs
            .getStringSet(
                AnimeBackupCreator.CHAVE_DESATIVADAS,
                emptySet(),
            )
            .orEmpty()
        prefs.edit()
            .putStringSet(
                AnimeBackupCreator.CHAVE_DESATIVADAS,
                desativadasAtuais + desativadasAgora +
                    fontesDesativadas,
            )
            .apply()
        AnimeFeed.mesclarRestauradas(
            context,
            buscasAtuais + AnimeFeed.carregar(context) + buscasSalvas.map { salva ->
                BuscaSalvaFeed(
                    id = salva.id,
                    fonteId = salva.source,
                    fonteNome = salva.sourceName
                        .ifBlank { "Fonte de anime" },
                    pacote = salva.packageName,
                    nome = salva.name,
                    termo = salva.query,
                    modo = salva.mode,
                    filtrosJson = salva.filtersJson,
                )
            },
        )
        restaurarPreferenciasFontes(preferenciasFontes)
        restaurarPreferenciasFontes(preferenciasFontesPrivadas)
        // Fonte em cache leu o valor antigo ao nascer:
        // recria na proxima abertura, igual ao mudar a
        // preferencia na tela da fonte.
        AnimeFontes.invalidar()
    }

    private fun restaurarPreferenciasFontes(
        lista: List<BackupAnimeStorePreferences>,
    ) {
        for (arquivo in lista) {
            val fonteId = arquivo.store
                .removePrefix("source_")
                .toLongOrNull()
            if (fonteId == null ||
                arquivo.store != "source_" + fonteId
            ) {
                continue
            }
            val editor = context.getSharedPreferences(
                arquivo.store,
                Context.MODE_PRIVATE,
            ).edit()
            for (preferencia in arquivo.prefs) {
                when (val valor = preferencia.value) {
                    is IntPreferenceValue -> editor.putInt(
                        preferencia.key,
                        valor.value,
                    )
                    is LongPreferenceValue -> editor.putLong(
                        preferencia.key,
                        valor.value,
                    )
                    is FloatPreferenceValue -> editor.putFloat(
                        preferencia.key,
                        valor.value,
                    )
                    is BooleanPreferenceValue -> editor.putBoolean(
                        preferencia.key,
                        valor.value,
                    )
                    is StringPreferenceValue -> editor.putString(
                        preferencia.key,
                        valor.value,
                    )
                    is StringSetPreferenceValue ->
                        editor.putStringSet(
                            preferencia.key,
                            valor.value,
                        )
                }
            }
            editor.apply()
        }
    }

    // INKVERSE pacote 197: fila de downloads de volta
    // resolvendo o servidor na fonte (link e headers
    // nao vao no backup). Ja baixado ou ja na fila nao
    // duplica; fonte nao instalada ou servidor que
    // falhou pula aquele item sem travar a restauracao.
    private suspend fun restaurarFilaDownloads(
        fila: List<BackupAnimeDownload>,
    ) {
        val queries = database.animeQueries
        for (item in fila) {
            if (item.animeUrl.isBlank() ||
                item.episodeUrl.isBlank()
            ) {
                continue
            }
            try {
                val existente = AnimeDownloads.itemDe(
                    context,
                    item.source,
                    item.animeUrl,
                    item.episodeUrl,
                )
                if (existente != null) continue
                val anime = queries.getAnimeBySourceAndUrl(
                    item.source,
                    item.animeUrl,
                ).awaitAsOneOrNull() ?: continue
                val episodioId = queries.getAnimeEpisodeIdByUrl(
                    anime.id,
                    item.episodeUrl,
                ).awaitAsOneOrNull() ?: continue
                val escolhido = resolverEpisodioVizinho(
                    context = context,
                    fonteId = item.source,
                    animeUrl = item.animeUrl,
                    animeTitulo = item.animeTitle,
                    episodio = EpisodioSalvo(
                        id = episodioId,
                        url = item.episodeUrl,
                        nome = item.episodeName,
                        numero = item.episodeNumber,
                        assistido = false,
                        posicaoMs = 0,
                        duracaoMs = 0,
                    ),
                    servidorPreferido = item.server
                        .takeIf { it.isNotBlank() },
                    qualidadePreferida = item.quality,
                ) ?: continue
                AnimeDownloads.enfileirar(
                    context = context,
                    fonteId = item.source,
                    animeUrl = item.animeUrl,
                    animeTitulo = item.animeTitle,
                    capa = item.cover,
                    episodioUrl = item.episodeUrl,
                    episodioNome = item.episodeName,
                    episodioNumero = item.episodeNumber,
                    animeId = anime.id,
                    episodioId = episodioId,
                    escolhivel = escolhido,
                )
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                // Item que nao resolve fica fora da fila;
                // o resto da restauracao continua.
            }
        }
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
