// INKVERSE (auditoria 57) - Trackers de anime de verdade:
// AniList e MyAnimeList sincronizando status, nota e
// progresso de episodios do anime vinculado. O login e o
// mesmo do lado manga (Configuracoes -> Monitoramento,
// fluxo OAuth oficial de cada servico, token guardado no
// aparelho pelo app) - a mesma conta serve pros dois.
// So sincroniza o anime vinculado, nunca a biblioteca
// inteira. Sem login, o monitoramento local continua
// igual. Erro vira mensagem em portugues, nunca derruba
// o app. Padrao AniZen/Aniyomi (Apache 2.0, com credito
// no README), codigo proprio.
package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.app.di.appGraph
import okhttp3.FormBody
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.net.URLEncoder
import java.util.concurrent.TimeUnit

data class ResultadoTrackerAnime(
    val servico: String,
    val remoteId: Long,
    val titulo: String,
    val totalEpisodios: Int,
)

data class EstadoTrackerAnime(
    val status: String,
    val nota: Int,
    val progresso: Int,
)

object AnimeTrackers {

    const val ANILIST = "anilist"
    const val MAL = "mal"

    private val escopo = CoroutineScope(
        SupervisorJob() + Dispatchers.IO,
    )

    private val cliente = OkHttpClient.Builder()
        .connectTimeout(20, TimeUnit.SECONDS)
        .readTimeout(30, TimeUnit.SECONDS)
        .build()

    private fun prefs(context: Context) =
        context.getSharedPreferences(
            "inkverse_monitoramento",
            Context.MODE_PRIVATE,
        )

    private fun chaveVinculo(
        servico: String,
        fonteId: Long,
        animeUrl: String,
    ): String {
        return "vinculo:" + servico + ":" + fonteId +
            "|" + animeUrl
    }

    fun vinculo(
        context: Context,
        servico: String,
        fonteId: Long,
        animeUrl: String,
    ): Long {
        return prefs(context).getLong(
            chaveVinculo(servico, fonteId, animeUrl),
            0L,
        )
    }

    fun vinculoTitulo(
        context: Context,
        servico: String,
        fonteId: Long,
        animeUrl: String,
    ): String {
        return prefs(context).getString(
            chaveVinculo(servico, fonteId, animeUrl) +
                ":titulo",
            "",
        ) ?: ""
    }

    fun salvarVinculo(
        context: Context,
        servico: String,
        fonteId: Long,
        animeUrl: String,
        remoteId: Long,
        titulo: String,
    ) {
        prefs(context).edit()
            .putLong(
                chaveVinculo(servico, fonteId, animeUrl),
                remoteId,
            )
            .putString(
                chaveVinculo(servico, fonteId, animeUrl) +
                    ":titulo",
                titulo,
            )
            .apply()
    }

    fun removerVinculo(
        context: Context,
        servico: String,
        fonteId: Long,
        animeUrl: String,
    ) {
        prefs(context).edit()
            .remove(chaveVinculo(servico, fonteId, animeUrl))
            .remove(
                chaveVinculo(servico, fonteId, animeUrl) +
                    ":titulo",
            )
            .apply()
    }

    fun nomeServico(servico: String): String {
        return if (servico == ANILIST) {
            "AniList"
        } else {
            "MyAnimeList"
        }
    }

    fun logado(context: Context, servico: String): Boolean {
        return runCatching {
            val manager =
                context.applicationContext.appGraph
                    .trackerManager
            if (servico == ANILIST) {
                manager.aniList.isLoggedIn
            } else {
                manager.myAnimeList.isLoggedIn
            }
        }.getOrDefault(false)
    }

    fun usuario(context: Context, servico: String): String {
        return runCatching {
            val manager =
                context.applicationContext.appGraph
                    .trackerManager
            if (servico == ANILIST) {
                manager.aniList.getDisplayUsername()
            } else {
                manager.myAnimeList.getDisplayUsername()
            }
        }.getOrDefault("")
    }

    private fun tokenAniList(context: Context): String {
        val manager =
            context.applicationContext.appGraph.trackerManager
        return manager.aniList.getPassword()
    }

    private fun userIdAniList(context: Context): Int {
        val manager =
            context.applicationContext.appGraph.trackerManager
        return manager.aniList.getUsername().toIntOrNull()
            ?: 0
    }

    private fun tokenMal(context: Context): String {
        val manager =
            context.applicationContext.appGraph.trackerManager
        val oauth = manager.myAnimeList.loadOAuth()
        if (oauth == null || oauth.isExpired()) {
            throw IllegalStateException(
                "Sua sessão do MyAnimeList expirou. " +
                    "Entre de novo em Configurações, " +
                    "Monitoramento.",
            )
        }
        return oauth.accessToken
    }

    private fun statusParaAniList(status: String): String {
        return when (status) {
            "completado" -> "COMPLETED"
            "pausado" -> "PAUSED"
            "planejado" -> "PLANNING"
            "abandonado" -> "DROPPED"
            else -> "CURRENT"
        }
    }

    private fun statusDoAniList(status: String): String {
        return when (status) {
            "COMPLETED" -> "completado"
            "PAUSED" -> "pausado"
            "PLANNING" -> "planejado"
            "DROPPED" -> "abandonado"
            else -> "assistindo"
        }
    }

    private fun statusParaMal(status: String): String {
        return when (status) {
            "completado" -> "completed"
            "pausado" -> "on_hold"
            "planejado" -> "plan_to_watch"
            "abandonado" -> "dropped"
            else -> "watching"
        }
    }

    private fun statusDoMal(status: String): String {
        return when (status) {
            "completed" -> "completado"
            "on_hold" -> "pausado"
            "plan_to_watch" -> "planejado"
            "dropped" -> "abandonado"
            else -> "assistindo"
        }
    }

    private fun graphqlAniList(
        context: Context,
        query: String,
        variaveis: JSONObject,
    ): JSONObject {
        val corpo = JSONObject()
            .put("query", query)
            .put("variables", variaveis)
            .toString()
        val pedido = Request.Builder()
            .url("https://graphql.anilist.co")
            .header(
                "Authorization",
                "Bearer " + tokenAniList(context),
            )
            .header("Accept", "application/json")
            .post(
                corpo.toRequestBody(
                    "application/json".toMediaType(),
                ),
            )
            .build()
        cliente.newCall(pedido).execute().use { resposta ->
            val texto = resposta.body?.string().orEmpty()
            if (!resposta.isSuccessful) {
                throw IllegalStateException(
                    "O AniList respondeu com erro " +
                        resposta.code + ". Tente de novo.",
                )
            }
            val json = JSONObject(texto)
            val erros = json.optJSONArray("errors")
            if (erros != null && erros.length() > 0) {
                throw IllegalStateException(
                    "O AniList recusou o pedido. " +
                        "Confira o login e tente de novo.",
                )
            }
            return json.getJSONObject("data")
        }
    }

    private fun pedidoMal(
        context: Context,
        pedido: Request.Builder,
    ): JSONObject {
        val completo = pedido
            .header(
                "Authorization",
                "Bearer " + tokenMal(context),
            )
            .build()
        cliente.newCall(completo).execute().use { resposta ->
            val texto = resposta.body?.string().orEmpty()
            if (!resposta.isSuccessful) {
                throw IllegalStateException(
                    "O MyAnimeList respondeu com erro " +
                        resposta.code + ". Tente de novo.",
                )
            }
            return if (texto.isBlank()) {
                JSONObject()
            } else {
                JSONObject(texto)
            }
        }
    }

    suspend fun buscar(
        context: Context,
        servico: String,
        titulo: String,
    ): List<ResultadoTrackerAnime> =
        withContext(Dispatchers.IO) {
            if (servico == ANILIST) {
                buscarAniList(context, titulo)
            } else {
                buscarMal(context, titulo)
            }
        }

    private fun buscarAniList(
        context: Context,
        titulo: String,
    ): List<ResultadoTrackerAnime> {
        val query = "query (" + '$' + "search: String) { " +
            "Page(perPage: 20) { media(search: " + '$' +
            "search, type: ANIME) { id episodes " +
            "title { romaji english } } } }"
        val dados = graphqlAniList(
            context,
            query,
            JSONObject().put("search", titulo),
        )
        val midias = dados.getJSONObject("Page")
            .optJSONArray("media")
            ?: return emptyList()
        val resultados = mutableListOf<ResultadoTrackerAnime>()
        for (i in 0 until midias.length()) {
            val midia = midias.optJSONObject(i) ?: continue
            val titulos = midia.optJSONObject("title")
            val nome = titulos?.optString("romaji")
                ?.takeIf { it.isNotBlank() }
                ?: titulos?.optString("english").orEmpty()
            if (nome.isBlank()) continue
            resultados.add(
                ResultadoTrackerAnime(
                    servico = ANILIST,
                    remoteId = midia.optLong("id"),
                    titulo = nome,
                    totalEpisodios =
                    midia.optInt("episodes", 0),
                ),
            )
        }
        return resultados
    }

    private fun buscarMal(
        context: Context,
        titulo: String,
    ): List<ResultadoTrackerAnime> {
        val busca = URLEncoder.encode(
            titulo.take(64),
            "UTF-8",
        )
        val url = "https://api.myanimelist.net/v2/anime" +
            "?q=" + busca + "&nsfw=true&limit=20" +
            "&fields=id,title,num_episodes"
        val dados = pedidoMal(
            context,
            Request.Builder().url(url).get(),
        )
        val itens = dados.optJSONArray("data")
            ?: return emptyList()
        val resultados = mutableListOf<ResultadoTrackerAnime>()
        for (i in 0 until itens.length()) {
            val no = itens.optJSONObject(i)
                ?.optJSONObject("node") ?: continue
            val nome = no.optString("title")
            if (nome.isBlank()) continue
            resultados.add(
                ResultadoTrackerAnime(
                    servico = MAL,
                    remoteId = no.optLong("id"),
                    titulo = nome,
                    totalEpisodios =
                    no.optInt("num_episodes", 0),
                ),
            )
        }
        return resultados
    }

    // Puxa o estado da conta pro anime vinculado.
    // Devolve null se ele ainda nao esta na lista.
    suspend fun puxar(
        context: Context,
        servico: String,
        remoteId: Long,
    ): EstadoTrackerAnime? = withContext(Dispatchers.IO) {
        if (servico == ANILIST) {
            puxarAniList(context, remoteId)
        } else {
            puxarMal(context, remoteId)
        }
    }

    private fun puxarAniList(
        context: Context,
        remoteId: Long,
    ): EstadoTrackerAnime? {
        val query = "query (" + '$' + "userId: Int, " +
            '$' + "mediaId: Int) { MediaList(" +
            "userId: " + '$' + "userId, mediaId: " +
            '$' + "mediaId, type: ANIME) { status " +
            "score(format: POINT_10) progress } }"
        val variaveis = JSONObject()
            .put("userId", userIdAniList(context))
            .put("mediaId", remoteId)
        val dados = runCatching {
            graphqlAniList(context, query, variaveis)
        }.getOrNull() ?: return null
        val entrada = dados.optJSONObject("MediaList")
            ?: return null
        return EstadoTrackerAnime(
            status = statusDoAniList(
                entrada.optString("status"),
            ),
            nota = entrada.optDouble("score", 0.0)
                .toInt().coerceIn(0, 10),
            progresso = entrada.optInt("progress", 0),
        )
    }

    private fun puxarMal(
        context: Context,
        remoteId: Long,
    ): EstadoTrackerAnime? {
        val url = "https://api.myanimelist.net/v2/anime/" +
            remoteId + "?fields=my_list_status"
        val dados = pedidoMal(
            context,
            Request.Builder().url(url).get(),
        )
        val estado = dados.optJSONObject("my_list_status")
            ?: return null
        return EstadoTrackerAnime(
            status = statusDoMal(estado.optString("status")),
            nota = estado.optInt("score", 0)
                .coerceIn(0, 10),
            progresso =
            estado.optInt("num_episodes_watched", 0),
        )
    }

    // Manda status, nota e progresso pro servico.
    suspend fun enviar(
        context: Context,
        servico: String,
        remoteId: Long,
        status: String,
        nota: Int,
        progresso: Int,
    ) {
        withContext(Dispatchers.IO) {
            if (servico == ANILIST) {
                enviarAniList(
                    context,
                    remoteId,
                    status,
                    nota,
                    progresso,
                )
            } else {
                enviarMal(
                    context,
                    remoteId,
                    status,
                    nota,
                    progresso,
                )
            }
        }
    }

    private fun enviarAniList(
        context: Context,
        remoteId: Long,
        status: String,
        nota: Int,
        progresso: Int,
    ) {
        val query = "mutation (" + '$' + "mediaId: Int, " +
            '$' + "status: MediaListStatus, " +
            '$' + "scoreRaw: Int, " +
            '$' + "progress: Int) { " +
            "SaveMediaListEntry(mediaId: " + '$' +
            "mediaId, status: " + '$' + "status, " +
            "scoreRaw: " + '$' + "scoreRaw, progress: " +
            '$' + "progress) { id } }"
        val variaveis = JSONObject()
            .put("mediaId", remoteId)
            .put("status", statusParaAniList(status))
            .put("scoreRaw", nota.coerceIn(0, 10) * 10)
            .put("progress", progresso.coerceAtLeast(0))
        graphqlAniList(context, query, variaveis)
    }

    private fun enviarMal(
        context: Context,
        remoteId: Long,
        status: String,
        nota: Int,
        progresso: Int,
    ) {
        val corpo = FormBody.Builder()
            .add("status", statusParaMal(status))
            .add("score", nota.coerceIn(0, 10).toString())
            .add(
                "num_watched_episodes",
                progresso.coerceAtLeast(0).toString(),
            )
            .build()
        val url = "https://api.myanimelist.net/v2/anime/" +
            remoteId + "/my_list_status"
        pedidoMal(
            context,
            Request.Builder().url(url).put(corpo),
        )
    }

    // Sincroniza os servicos vinculados depois de assistir
    // ou marcar episodio. So o anime vinculado, em segundo
    // plano, sem travar nem derrubar nada.
    fun sincronizarDepoisDeAssistir(
        context: Context,
        fonteId: Long,
        animeUrl: String,
        progresso: Int,
    ) {
        val appContext = context.applicationContext
        listOf(ANILIST, MAL).forEach { servico ->
            val remoteId =
                vinculo(appContext, servico, fonteId, animeUrl)
            if (remoteId <= 0L) return@forEach
            if (!logado(appContext, servico)) return@forEach
            escopo.launch {
                runCatching {
                    val statusLocal = AnimeMonitoramento
                        .status(appContext, fonteId, animeUrl)
                    val notaLocal = AnimeMonitoramento
                        .nota(appContext, fonteId, animeUrl)
                    enviar(
                        appContext,
                        servico,
                        remoteId,
                        statusLocal.ifBlank { "assistindo" },
                        notaLocal,
                        progresso,
                    )
                }
            }
        }
    }
}
