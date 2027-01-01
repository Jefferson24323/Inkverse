package eu.kanade.tachiyomi.data.backup.create.creators

import android.content.Context
import app.cash.sqldelight.async.coroutines.awaitAsList
import dev.zacsweers.metro.Inject
import eu.kanade.tachiyomi.animesource.ConfigurableAnimeSource
import eu.kanade.tachiyomi.data.backup.models.BackupAnime
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeCategory
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeDownload
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeEpisode
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeFolder
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeHistory
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeRepository
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeSavedSearch
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeStorePreferences
import eu.kanade.tachiyomi.data.backup.models.BackupAnimeTracker
import eu.kanade.tachiyomi.data.backup.models.BackupPreference
import eu.kanade.tachiyomi.data.backup.models.BooleanPreferenceValue
import eu.kanade.tachiyomi.data.backup.models.FloatPreferenceValue
import eu.kanade.tachiyomi.data.backup.models.IntPreferenceValue
import eu.kanade.tachiyomi.data.backup.models.LongPreferenceValue
import eu.kanade.tachiyomi.data.backup.models.StringPreferenceValue
import eu.kanade.tachiyomi.data.backup.models.StringSetPreferenceValue
import eu.kanade.tachiyomi.ui.browse.anime.AnimeDownloads
import eu.kanade.tachiyomi.ui.browse.anime.AnimeFeed
import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes
import eu.kanade.tachiyomi.ui.browse.anime.EstadoDownloadAnime
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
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
        // INKVERSE pacote 197: backup completo.
        val trackers: List<BackupAnimeTracker> = emptyList(),
        val preferencias: List<BackupAnimeStorePreferences> = emptyList(),
        val preferenciasPrivadas: List<BackupAnimeStorePreferences> = emptyList(),
        val filaDownloads: List<BackupAnimeDownload> = emptyList(),
        // INKVERSE pacote 208: backup do Navegar anime.
        val fontesDesativadas: List<String> = emptyList(),
        val buscasSalvas: List<BackupAnimeSavedSearch> = emptyList(),
        val preferenciasFontes: List<BackupAnimeStorePreferences> = emptyList(),
        val preferenciasFontesPrivadas: List<BackupAnimeStorePreferences> = emptyList(),
    )

    // INKVERSE pacote 197: opcoes granulares iguais as
    // do manga (historico, monitoramento, fila e
    // configuracoes do anime separados da biblioteca).
    // Segredo so sai com incluirPrivadas, que e a opcao
    // "configuracoes privadas" do backup.
    suspend operator fun invoke(
        incluirHistorico: Boolean = true,
        incluirTrackers: Boolean = true,
        incluirFilaDownloads: Boolean = true,
        incluirPreferencias: Boolean = true,
        incluirPrivadas: Boolean = false,
        aoProgresso: (Int, Int, String) -> Unit = { _, _, _ -> },
    ): Resultado {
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
        val listaAnimes = queries.getAllAnimeForBackup().awaitAsList()
        val contextoCorrotina = currentCoroutineContext()
        val animes = listaAnimes.mapIndexed { indice, anime ->
            // INKVERSE pacote 311: progresso titulo
            // a titulo pra notificacao, sem chamar
            // a cada anime da biblioteca enorme, e
            // Cancelar vale no meio do caminho.
            if (indice % 200 == 0) {
                contextoCorrotina.ensureActive()
                aoProgresso(indice, listaAnimes.size, anime.title)
            }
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
                history = if (!incluirHistorico) {
                    null
                } else {
                    historicoPorAnime[anime.id]?.let { historico ->
                        BackupAnimeHistory(
                            episodeUrl = historico.url,
                            positionMs = historico.position_ms,
                            durationMs = historico.duration_ms,
                            watchedAt = historico.watched_at,
                        )
                    }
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
        val preferencias = if (incluirPreferencias) {
            preferenciasAnime(incluirPrivadas)
        } else {
            PreferenciasSeparadas(emptyList(), emptyList())
        }
        // INKVERSE pacote 208: Navegar anime no backup,
        // junto das configuracoes do anime (mesmo
        // interruptor). Desativadas e buscas salvas tem
        // campo proprio pra restaurar somando, sem
        // sobrescrever o que ja esta no aparelho.
        val fontesDesativadas = if (incluirPreferencias) {
            prefs.getStringSet(CHAVE_DESATIVADAS, emptySet())
                .orEmpty().toList()
        } else {
            emptyList()
        }
        val buscasSalvas = if (incluirPreferencias) {
            AnimeFeed.carregar(context).map { salva ->
                BackupAnimeSavedSearch(
                    id = salva.id,
                    source = salva.fonteId,
                    sourceName = salva.fonteNome,
                    packageName = salva.pacote,
                    name = salva.nome,
                    query = salva.termo,
                    mode = salva.modo,
                    filtersJson = salva.filtrosJson,
                )
            }
        } else {
            emptyList()
        }
        val preferenciasFontes = if (incluirPreferencias) {
            preferenciasFontesAnime(incluirPrivadas)
        } else {
            PreferenciasSeparadas(emptyList(), emptyList())
        }
        return Resultado(
            animes = animes,
            repositorios = repositorios,
            fixadas = fixadas,
            ultimaFonte = ultimaFonte,
            categorias = categorias,
            pastas = pastas,
            trackers = if (incluirTrackers) {
                vinculosTracker()
            } else {
                emptyList()
            },
            preferencias = preferencias.normais,
            preferenciasPrivadas = preferencias.privadas,
            filaDownloads = if (incluirFilaDownloads) {
                filaDownloads()
            } else {
                emptyList()
            },
            fontesDesativadas = fontesDesativadas,
            buscasSalvas = buscasSalvas,
            preferenciasFontes = preferenciasFontes.normais,
            preferenciasFontesPrivadas = preferenciasFontes.privadas,
        )
    }

    private data class PreferenciasSeparadas(
        val normais: List<BackupAnimeStorePreferences>,
        val privadas: List<BackupAnimeStorePreferences>,
    )

    // INKVERSE pacote 197: vinculos de tracker guardados
    // em inkverse_monitoramento como
    // "vinculo:<servico>:<fonteId>|<url>" (+ ":titulo").
    // So o vinculo; token/senha nao entram.
    private fun vinculosTracker(): List<BackupAnimeTracker> {
        val prefs = context.getSharedPreferences(
            PREFS_MONITORAMENTO,
            Context.MODE_PRIVATE,
        )
        return prefs.all.entries.mapNotNull { (chave, valor) ->
            if (!chave.startsWith("vinculo:") ||
                chave.endsWith(":titulo")
            ) {
                return@mapNotNull null
            }
            val remoteId = (valor as? Long) ?: return@mapNotNull null
            if (remoteId <= 0) return@mapNotNull null
            val resto = chave.removePrefix("vinculo:")
            val servico = resto.substringBefore(":")
            val fonteEUrl = resto.substringAfter(":", "")
            val fonteId = fonteEUrl.substringBefore("|")
                .toLongOrNull() ?: return@mapNotNull null
            val url = fonteEUrl.substringAfter("|", "")
            if (servico.isBlank() || url.isBlank()) {
                return@mapNotNull null
            }
            BackupAnimeTracker(
                service = servico,
                source = fonteId,
                url = url,
                remoteId = remoteId,
                title = prefs.getString(chave + ":titulo", "")
                    .orEmpty(),
            )
        }
    }

    // INKVERSE pacote 197: preferencias do anime, do
    // player e dos downloads (arquivos separados dos do
    // manga). Chave sensivel (token, chave, senha,
    // cookie, usuario de servico) so entra na lista
    // privada, e a privada so e escrita com a opcao de
    // configuracoes privadas ligada, igual ao manga.
    // Repositorios/fixadas/ultima fonte ja tem campo
    // proprio no backup e nao repetem aqui.
    private fun preferenciasAnime(
        incluirPrivadas: Boolean,
    ): PreferenciasSeparadas {
        val normais = mutableListOf<BackupAnimeStorePreferences>()
        val privadas = mutableListOf<BackupAnimeStorePreferences>()
        for (arquivo in ARQUIVOS_PREFERENCIAS) {
            val todas = context.getSharedPreferences(
                arquivo,
                Context.MODE_PRIVATE,
            ).all
            val normaisArquivo = mutableListOf<BackupPreference>()
            val privadasArquivo = mutableListOf<BackupPreference>()
            for ((chave, valor) in todas) {
                if (chave in CHAVES_JA_NO_BACKUP) continue
                if (arquivo == PREFS_MONITORAMENTO &&
                    chave.startsWith("vinculo:")
                ) {
                    continue
                }
                val preferencia = when (valor) {
                    is Int -> BackupPreference(
                        chave,
                        IntPreferenceValue(valor),
                    )
                    is Long -> BackupPreference(
                        chave,
                        LongPreferenceValue(valor),
                    )
                    is Float -> BackupPreference(
                        chave,
                        FloatPreferenceValue(valor),
                    )
                    is Boolean -> BackupPreference(
                        chave,
                        BooleanPreferenceValue(valor),
                    )
                    is String -> BackupPreference(
                        chave,
                        StringPreferenceValue(valor),
                    )
                    is Set<*> -> {
                        @Suppress("UNCHECKED_CAST")
                        val textos = valor as? Set<String>
                        textos?.let {
                            BackupPreference(
                                chave,
                                StringSetPreferenceValue(it),
                            )
                        }
                    }
                    else -> null
                } ?: continue
                if (chaveSensivel(chave)) {
                    privadasArquivo += preferencia
                } else {
                    normaisArquivo += preferencia
                }
            }
            if (normaisArquivo.isNotEmpty()) {
                normais += BackupAnimeStorePreferences(
                    store = arquivo,
                    prefs = normaisArquivo,
                )
            }
            if (incluirPrivadas && privadasArquivo.isNotEmpty()) {
                privadas += BackupAnimeStorePreferences(
                    store = arquivo,
                    prefs = privadasArquivo,
                )
            }
        }
        return PreferenciasSeparadas(normais, privadas)
    }

    // INKVERSE pacote 208: preferencias proprias de
    // cada fonte de anime configuravel, igual as
    // preferencias de fonte do manga. O arquivo e o
    // source_<id> que a API de anime usa; chave
    // sensivel so entra na lista privada, escrita so
    // com "configuracoes privadas" ligado. Fonte que
    // nao carrega nao trava o backup.
    private suspend fun preferenciasFontesAnime(
        incluirPrivadas: Boolean,
    ): PreferenciasSeparadas {
        val normais = mutableListOf<BackupAnimeStorePreferences>()
        val privadas = mutableListOf<BackupAnimeStorePreferences>()
        try {
            AnimeFontes.carregar(context)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            return PreferenciasSeparadas(emptyList(), emptyList())
        }
        val fontes = AnimeFontes.fontes
            .mapNotNull { carregada ->
                val fonte = carregada.fonte as? ConfigurableAnimeSource
                    ?: return@mapNotNull null
                carregada.id to fonte
            }
            .distinctBy { it.first }
        for ((fonteId, fonte) in fontes) {
            val todas = try {
                fonte.getSourcePreferences().all
            } catch (e: Exception) {
                continue
            }
            val normaisFonte = mutableListOf<BackupPreference>()
            val privadasFonte = mutableListOf<BackupPreference>()
            for ((chave, valor) in todas) {
                val preferencia = when (valor) {
                    is Int -> BackupPreference(
                        chave,
                        IntPreferenceValue(valor),
                    )
                    is Long -> BackupPreference(
                        chave,
                        LongPreferenceValue(valor),
                    )
                    is Float -> BackupPreference(
                        chave,
                        FloatPreferenceValue(valor),
                    )
                    is Boolean -> BackupPreference(
                        chave,
                        BooleanPreferenceValue(valor),
                    )
                    is String -> BackupPreference(
                        chave,
                        StringPreferenceValue(valor),
                    )
                    is Set<*> -> {
                        @Suppress("UNCHECKED_CAST")
                        val textos = valor as? Set<String>
                        textos?.let {
                            BackupPreference(
                                chave,
                                StringSetPreferenceValue(it),
                            )
                        }
                    }
                    else -> null
                } ?: continue
                if (chaveSensivel(chave)) {
                    privadasFonte += preferencia
                } else {
                    normaisFonte += preferencia
                }
            }
            if (normaisFonte.isNotEmpty()) {
                normais += BackupAnimeStorePreferences(
                    store = "source_" + fonteId,
                    prefs = normaisFonte,
                )
            }
            if (incluirPrivadas && privadasFonte.isNotEmpty()) {
                privadas += BackupAnimeStorePreferences(
                    store = "source_" + fonteId,
                    prefs = privadasFonte,
                )
            }
        }
        return PreferenciasSeparadas(normais, privadas)
    }

    private fun chaveSensivel(chave: String): Boolean {
        val minuscula = chave.lowercase()
        return minuscula.startsWith("__private_") ||
            TRECHOS_SENSIVEIS.any { it in minuscula }
    }

    // INKVERSE pacote 197: fila pendente (concluido nao
    // e fila). Sem link do video nem headers.
    private fun filaDownloads(): List<BackupAnimeDownload> {
        AnimeDownloads.inicializar(context)
        return AnimeDownloads.itens.value
            .filter { it.estado != EstadoDownloadAnime.CONCLUIDO }
            .map { item ->
                BackupAnimeDownload(
                    source = item.fonteId,
                    animeUrl = item.animeUrl,
                    animeTitle = item.animeTitulo,
                    cover = item.capa,
                    episodeUrl = item.episodioUrl,
                    episodeName = item.episodioNome,
                    episodeNumber = item.episodioNumero,
                    server = item.servidor,
                    quality = item.qualidade,
                )
            }
    }

    companion object {
        const val PREFS_ANIME = "inkverse_anime"
        const val CHAVE_REPOSITORIOS = "repositorios_anime"
        const val CHAVE_FIXADAS = "fontes_anime_fixadas"
        const val CHAVE_ULTIMA_FONTE = "fonte_anime_ultima_utilizada"
        const val CHAVE_DESATIVADAS = "fontes_desativadas"
        const val CHAVE_BUSCAS_SALVAS = "feed_buscas_salvas_v1"
        const val PREFS_MONITORAMENTO = "inkverse_monitoramento"

        // Arquivos de preferencias do anime/player/
        // downloads que entram no backup (cache fica
        // fora: temporada, elenco, ordem, trailer,
        // AniSkip e contador de dados).
        val ARQUIVOS_PREFERENCIAS = listOf(
            PREFS_ANIME,
            "inkverse_player",
            "inkverse_anime_downloads",
            "inkverse_busca_anime",
            PREFS_MONITORAMENTO,
        )

        private val CHAVES_JA_NO_BACKUP = setOf(
            CHAVE_REPOSITORIOS,
            CHAVE_FIXADAS,
            CHAVE_ULTIMA_FONTE,
            // Pacote 208: campo proprio, pra restaurar
            // somando em vez de sobrescrever.
            CHAVE_DESATIVADAS,
            CHAVE_BUSCAS_SALVAS,
        )

        private val TRECHOS_SENSIVEIS = listOf(
            "token",
            "senha",
            "password",
            "api_key",
            "client_id",
            "cookie",
            "secret",
            "_usuario",
        )
    }
}
