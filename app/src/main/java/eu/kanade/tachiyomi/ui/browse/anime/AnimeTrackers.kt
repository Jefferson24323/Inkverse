// INKVERSE (auditoria 57 + 64) - Trackers de anime de
// verdade: AniList, MyAnimeList, Kitsu, Shikimori,
// Bangumi e Simkl sincronizando status, nota e progresso
// de episodios do anime vinculado. Nos cinco primeiros o
// login e o mesmo do lado manga (Configuracoes ->
// Monitoramento, fluxo oficial de cada servico, token
// guardado no aparelho pelo app) - a mesma conta serve
// pros dois. O Simkl nao existe no lado manga: entra com
// o client_id do app que o proprio usuario registra no
// Simkl, pelo codigo PIN oficial, e o token fica so no
// aparelho. So sincroniza o anime vinculado, nunca a
// biblioteca inteira. Sem login, o monitoramento local
// continua igual. Erro vira mensagem em portugues, nunca
// derruba o app. Padrao AniZen/Aniyomi (Apache 2.0, com
// credito no README), codigo proprio.
package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import eu.kanade.tachiyomi.data.track.bangumi.BangumiApi
import eu.kanade.tachiyomi.data.track.bangumi.dto.BGMOAuth
import eu.kanade.tachiyomi.data.track.kitsu.KitsuApi
import eu.kanade.tachiyomi.data.track.kitsu.dto.KitsuOAuth
import eu.kanade.tachiyomi.data.track.shikimori.ShikimoriApi
import eu.kanade.tachiyomi.data.track.shikimori.dto.SMOAuth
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
import org.json.JSONArray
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
    const val KITSU = "kitsu"
    const val SHIKIMORI = "shikimori"
    const val BANGUMI = "bangumi"
    const val SIMKL = "simkl"

    val TODOS = listOf(
        ANILIST,
        MAL,
        KITSU,
        SHIKIMORI,
        BANGUMI,
        SIMKL,
    )

    data class PinSimkl(
        val codigo: String,
        val url: String,
        val intervaloSegundos: Int,
        val expiraSegundos: Int,
    )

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

    // INKVERSE pacote 206 (paridade, leva 14): quantos
    // animes tem vinculo e em quantos servicos, pras
    // estatisticas igual ao bloco de trackers do manga.
    // So contagem das chaves de vinculo: token, usuario e
    // titulo nao saem daqui.
    data class ResumoVinculos(
        val animes: Long,
        val servicos: Long,
    )

    fun resumoVinculos(context: Context): ResumoVinculos {
        val animes = mutableSetOf<String>()
        val servicos = mutableSetOf<String>()
        for (chave in prefs(context).all.keys) {
            if (!chave.startsWith("vinculo:") ||
                chave.endsWith(":titulo")
            ) {
                continue
            }
            val resto = chave.removePrefix("vinculo:")
            val servico = resto.substringBefore(':')
            val anime = resto.substringAfter(':', "")
            if (servico.isBlank() || anime.isBlank()) continue
            servicos += servico
            animes += anime
        }
        return ResumoVinculos(
            animes = animes.size.toLong(),
            servicos = servicos.size.toLong(),
        )
    }

    // INKVERSE pacote 281: animes com vinculo em
    // algum tracker (fonte + endereco), so das
    // chaves ja guardadas no aparelho. Token,
    // usuario e titulo nao saem daqui; serve pro
    // filtro da Biblioteca de animes.
    fun chavesVinculadas(
        context: Context,
    ): Set<Pair<Long, String>> {
        val vinculadas = mutableSetOf<Pair<Long, String>>()
        for (chave in prefs(context).all.keys) {
            if (!chave.startsWith("vinculo:") ||
                chave.endsWith(":titulo")
            ) {
                continue
            }
            val resto = chave.removePrefix("vinculo:")
            val anime = resto.substringAfter(':', "")
            val fonteId = anime.substringBefore('|')
                .toLongOrNull() ?: continue
            val url = anime.substringAfter('|', "")
            if (url.isBlank()) continue
            vinculadas += fonteId to url
        }
        return vinculadas
    }

    fun nomeServico(servico: String): String {
        return when (servico) {
            ANILIST -> "AniList"
            MAL -> "MyAnimeList"
            KITSU -> "Kitsu"
            SHIKIMORI -> "Shikimori"
            BANGUMI -> "Bangumi"
            SIMKL -> "Simkl"
            else -> servico
        }
    }

    private fun manager(context: Context) =
        context.applicationContext.appGraph.trackerManager

    fun logado(context: Context, servico: String): Boolean {
        if (servico == SIMKL) {
            return simklToken(context).isNotBlank()
        }
        return runCatching {
            val manager = manager(context)
            when (servico) {
                ANILIST -> manager.aniList.isLoggedIn
                MAL -> manager.myAnimeList.isLoggedIn
                KITSU -> manager.kitsu.isLoggedIn
                SHIKIMORI -> manager.shikimori.isLoggedIn
                BANGUMI -> manager.bangumi.isLoggedIn
                else -> false
            }
        }.getOrDefault(false)
    }

    fun usuario(context: Context, servico: String): String {
        if (servico == SIMKL) {
            return prefs(context)
                .getString("simkl_usuario", "") ?: ""
        }
        return runCatching {
            val manager = manager(context)
            when (servico) {
                ANILIST -> manager.aniList.getDisplayUsername()
                MAL -> manager.myAnimeList.getDisplayUsername()
                KITSU -> manager.kitsu.getDisplayUsername()
                SHIKIMORI ->
                    manager.shikimori.getDisplayUsername()
                BANGUMI -> manager.bangumi.getDisplayUsername()
                else -> ""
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

    // Token dos trackers que ja tem login no lado manga,
    // renovando pelo mesmo fluxo quando expira e salvando
    // de volta, pra conta continuar uma so.
    private fun renovarToken(
        nome: String,
        pedido: Request,
    ): JSONObject {
        val (codigo, texto) = executar(pedido)
        if (codigo !in 200..299 || texto.isBlank()) {
            throw IllegalStateException(
                "Sua sessão do " + nome + " expirou. " +
                    "Entre de novo no Monitoramento.",
            )
        }
        return JSONObject(texto)
    }

    private fun tokenKitsu(context: Context): String {
        val kitsu = manager(context).kitsu
        var oauth = kitsu.restoreToken()
            ?: throw IllegalStateException(
                "Entre no Kitsu pra sincronizar.",
            )
        if (oauth.isExpired()) {
            val refresh = oauth.refreshToken
            if (refresh.isNullOrBlank()) {
                throw IllegalStateException(
                    "Sua sessão do Kitsu expirou. " +
                        "Entre de novo no Monitoramento.",
                )
            }
            val json = renovarToken(
                "Kitsu",
                KitsuApi.refreshTokenRequest(refresh),
            )
            oauth = KitsuOAuth(
                accessToken = json.optString("access_token"),
                createdAt = json.optLong(
                    "created_at",
                    System.currentTimeMillis() / 1000,
                ),
                expiresIn = json.optLong("expires_in"),
                refreshToken = json.optString("refresh_token")
                    .ifBlank { refresh },
            )
            kitsu.saveToken(oauth)
        }
        return oauth.accessToken
    }

    private fun tokenShikimori(context: Context): String {
        val shikimori = manager(context).shikimori
        var oauth = shikimori.restoreToken()
            ?: throw IllegalStateException(
                "Entre no Shikimori pra sincronizar.",
            )
        if (oauth.isExpired()) {
            val refresh = oauth.refreshToken
            if (refresh.isNullOrBlank()) {
                throw IllegalStateException(
                    "Sua sessão do Shikimori expirou. " +
                        "Entre de novo no Monitoramento.",
                )
            }
            val json = renovarToken(
                "Shikimori",
                ShikimoriApi.refreshTokenRequest(refresh),
            )
            oauth = SMOAuth(
                accessToken = json.optString("access_token"),
                createdAt = json.optLong(
                    "created_at",
                    System.currentTimeMillis() / 1000,
                ),
                expiresIn = json.optLong("expires_in"),
                refreshToken = json.optString("refresh_token")
                    .ifBlank { refresh },
            )
            shikimori.saveToken(oauth)
        }
        return oauth.accessToken
    }

    private fun tokenBangumi(context: Context): String {
        val bangumi = manager(context).bangumi
        var oauth = bangumi.restoreToken()
            ?: throw IllegalStateException(
                "Entre no Bangumi pra sincronizar.",
            )
        if (oauth.isExpired()) {
            val refresh = oauth.refreshToken
            if (refresh.isNullOrBlank()) {
                throw IllegalStateException(
                    "Sua sessão do Bangumi expirou. " +
                        "Entre de novo no Monitoramento.",
                )
            }
            val json = renovarToken(
                "Bangumi",
                BangumiApi.refreshTokenRequest(refresh),
            )
            oauth = BGMOAuth(
                accessToken = json.optString("access_token"),
                createdAt = json.optLong(
                    "created_at",
                    System.currentTimeMillis() / 1000,
                ),
                expiresIn = json.optLong("expires_in"),
                refreshToken = json.optString("refresh_token")
                    .ifBlank { refresh },
            )
            bangumi.saveToken(oauth)
        }
        return oauth.accessToken
    }

    // Login do Kitsu e usuario e senha, o mesmo do lado
    // manga (Configuracoes -> Monitoramento).
    suspend fun entrarKitsu(
        context: Context,
        usuario: String,
        senha: String,
    ) {
        withContext(Dispatchers.IO) {
            manager(context).kitsu.login(usuario.trim(), senha)
        }
    }

    private fun statusParaKitsu(status: String): String {
        return when (status) {
            "completado" -> "COMPLETED"
            "pausado" -> "ON_HOLD"
            "planejado" -> "PLANNED"
            "abandonado" -> "DROPPED"
            else -> "CURRENT"
        }
    }

    private fun statusDoKitsu(status: String): String {
        return when (status) {
            "COMPLETED" -> "completado"
            "ON_HOLD" -> "pausado"
            "PLANNED" -> "planejado"
            "DROPPED" -> "abandonado"
            else -> "assistindo"
        }
    }

    private fun statusParaShikimori(status: String): String {
        return when (status) {
            "completado" -> "completed"
            "pausado" -> "on_hold"
            "planejado" -> "planned"
            "abandonado" -> "dropped"
            else -> "watching"
        }
    }

    private fun statusDoShikimori(status: String): String {
        return when (status) {
            "completed" -> "completado"
            "on_hold" -> "pausado"
            "planned" -> "planejado"
            "dropped" -> "abandonado"
            else -> "assistindo"
        }
    }

    private fun statusParaBangumi(status: String): Int {
        return when (status) {
            "planejado" -> 1
            "completado" -> 2
            "pausado" -> 4
            "abandonado" -> 5
            else -> 3
        }
    }

    private fun statusDoBangumi(tipo: Int): String {
        return when (tipo) {
            1 -> "planejado"
            2 -> "completado"
            4 -> "pausado"
            5 -> "abandonado"
            else -> "assistindo"
        }
    }

    private fun statusParaSimkl(status: String): String {
        return when (status) {
            "completado" -> "completed"
            "pausado" -> "hold"
            "planejado" -> "plantowatch"
            "abandonado" -> "dropped"
            else -> "watching"
        }
    }

    private fun statusDoSimkl(status: String): String {
        return when (status) {
            "completed" -> "completado"
            "hold" -> "pausado"
            "plantowatch" -> "planejado"
            "dropped" -> "abandonado"
            else -> "assistindo"
        }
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

    private fun executar(pedido: Request): Pair<Int, String> {
        cliente.newCall(pedido).execute().use { resposta ->
            return resposta.code to
                resposta.body?.string().orEmpty()
        }
    }

    private fun pedidoJson(
        nome: String,
        pedido: Request,
    ): JSONObject {
        val (codigo, texto) = executar(pedido)
        if (codigo !in 200..299) {
            throw IllegalStateException(
                "O " + nome + " respondeu com erro " +
                    codigo + ". Tente de novo.",
            )
        }
        return if (texto.isBlank()) {
            JSONObject()
        } else {
            JSONObject(texto)
        }
    }

    private fun graphql(
        nome: String,
        url: String,
        token: String,
        query: String,
        variaveis: JSONObject,
    ): JSONObject {
        val corpo = JSONObject()
            .put("query", query)
            .put("variables", variaveis)
            .toString()
        val pedido = Request.Builder()
            .url(url)
            .header("Authorization", "Bearer " + token)
            .header("Accept", "application/json")
            .header("User-Agent", "INKVERSE (Android)")
            .post(
                corpo.toRequestBody(
                    "application/json".toMediaType(),
                ),
            )
            .build()
        val dados = pedidoJson(nome, pedido)
        val erros = dados.optJSONArray("errors")
        if (erros != null && erros.length() > 0) {
            throw IllegalStateException(
                "O " + nome + " recusou o pedido. " +
                    "Confira o login e tente de novo.",
            )
        }
        return dados.optJSONObject("data") ?: JSONObject()
    }

    // Simkl: o client_id e do app que o proprio usuario
    // registra no Simkl (simkl.com/settings/developer);
    // nenhum segredo vai no codigo do INKVERSE.
    fun simklClientId(context: Context): String {
        return prefs(context)
            .getString("simkl_client_id", "") ?: ""
    }

    fun salvarSimklClientId(
        context: Context,
        clientId: String,
    ) {
        prefs(context).edit()
            .putString("simkl_client_id", clientId.trim())
            .apply()
    }

    private fun simklToken(context: Context): String {
        return prefs(context)
            .getString("simkl_token", "") ?: ""
    }

    private fun simklUrl(
        context: Context,
        caminho: String,
    ): String {
        val clientId = simklClientId(context)
        if (clientId.isBlank()) {
            throw IllegalStateException(
                "Cole o client_id do seu app do Simkl " +
                    "no Monitoramento pra conectar.",
            )
        }
        val separador = if (caminho.contains("?")) "&" else "?"
        return "https://api.simkl.com" + caminho +
            separador + "client_id=" +
            URLEncoder.encode(clientId, "UTF-8") +
            "&app-name=inkverse&app-version=1.0"
    }

    private fun pedidoSimkl(
        context: Context,
        pedido: Request.Builder,
        comToken: Boolean = true,
    ): Pair<Int, String> {
        val builder = pedido.header(
            "User-Agent",
            "INKVERSE/1.0 (Android)",
        )
        if (comToken) {
            builder.header(
                "Authorization",
                "Bearer " + simklToken(context),
            )
        }
        return executar(builder.build())
    }

    private fun jsonSimkl(
        context: Context,
        pedido: Request.Builder,
    ): JSONObject {
        val (codigo, texto) = pedidoSimkl(context, pedido)
        if (codigo !in 200..299) {
            throw IllegalStateException(
                "O Simkl respondeu com erro " + codigo +
                    ". Tente de novo.",
            )
        }
        return if (texto.isBlank()) {
            JSONObject()
        } else {
            JSONObject(texto)
        }
    }

    // Codigo PIN oficial do Simkl: ele digita o codigo em
    // simkl.com/pin e o app espera a confirmacao.
    suspend fun pedirPinSimkl(context: Context): PinSimkl =
        withContext(Dispatchers.IO) {
            val (codigo, texto) = pedidoSimkl(
                context,
                Request.Builder()
                    .url(simklUrl(context, "/oauth/pin"))
                    .get(),
                comToken = false,
            )
            if (codigo !in 200..299) {
                throw IllegalStateException(
                    "O Simkl respondeu com erro " + codigo +
                        ". Confira o client_id.",
                )
            }
            val json = JSONObject(texto)
            val pin = json.optString("user_code")
            if (pin.isBlank()) {
                throw IllegalStateException(
                    "O Simkl nao devolveu o codigo PIN. " +
                        "Confira o client_id.",
                )
            }
            PinSimkl(
                codigo = pin,
                url = json.optString("verification_url")
                    .ifBlank { "https://simkl.com/pin" },
                intervaloSegundos = json.optInt("interval", 5)
                    .coerceAtLeast(3),
                expiraSegundos = json.optInt("expires_in", 900)
                    .coerceAtLeast(60),
            )
        }

    suspend fun verificarPinSimkl(
        context: Context,
        codigoPin: String,
    ): Boolean = withContext(Dispatchers.IO) {
        val caminho = "/oauth/pin/" +
            URLEncoder.encode(codigoPin, "UTF-8")
        val (codigo, texto) = pedidoSimkl(
            context,
            Request.Builder()
                .url(simklUrl(context, caminho))
                .get(),
            comToken = false,
        )
        if (codigo !in 200..299) {
            return@withContext false
        }
        val json = runCatching { JSONObject(texto) }
            .getOrNull() ?: return@withContext false
        val token = json.optString("access_token")
        if (json.optString("result") != "OK" ||
            token.isBlank()
        ) {
            return@withContext false
        }
        prefs(context).edit()
            .putString("simkl_token", token)
            .apply()
        runCatching {
            val dados = jsonSimkl(
                context,
                Request.Builder()
                    .url(simklUrl(context, "/users/settings"))
                    .post(
                        "{}".toRequestBody(
                            "application/json".toMediaType(),
                        ),
                    ),
            )
            val nome = dados.optJSONObject("user")
                ?.optString("name").orEmpty()
            if (nome.isNotBlank()) {
                prefs(context).edit()
                    .putString("simkl_usuario", nome)
                    .apply()
            }
        }
        true
    }

    suspend fun buscar(
        context: Context,
        servico: String,
        titulo: String,
    ): List<ResultadoTrackerAnime> =
        withContext(Dispatchers.IO) {
            when (servico) {
                ANILIST -> buscarAniList(context, titulo)
                KITSU -> buscarKitsu(context, titulo)
                SHIKIMORI -> buscarShikimori(context, titulo)
                BANGUMI -> buscarBangumi(context, titulo)
                SIMKL -> buscarSimkl(context, titulo)
                else -> buscarMal(context, titulo)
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

    private fun buscarKitsu(
        context: Context,
        titulo: String,
    ): List<ResultadoTrackerAnime> {
        val query = "query (" + '$' + "title: String!) { " +
            "searchAnimeByTitle(title: " + '$' +
            "title, first: 20) { nodes { id episodeCount " +
            "titles { preferred } } } }"
        val dados = graphql(
            "Kitsu",
            "https://kitsu.app/api/graphql",
            tokenKitsu(context),
            query,
            JSONObject().put("title", titulo),
        )
        val nos = dados.optJSONObject("searchAnimeByTitle")
            ?.optJSONArray("nodes") ?: return emptyList()
        val resultados = mutableListOf<ResultadoTrackerAnime>()
        for (i in 0 until nos.length()) {
            val no = nos.optJSONObject(i) ?: continue
            val nome = no.optJSONObject("titles")
                ?.optString("preferred").orEmpty()
            if (nome.isBlank()) continue
            resultados.add(
                ResultadoTrackerAnime(
                    servico = KITSU,
                    remoteId = no.optString("id")
                        .toLongOrNull() ?: continue,
                    titulo = nome,
                    totalEpisodios =
                    no.optInt("episodeCount", 0),
                ),
            )
        }
        return resultados
    }

    private fun buscarShikimori(
        context: Context,
        titulo: String,
    ): List<ResultadoTrackerAnime> {
        val query = "query (" + '$' + "search: String) { " +
            "animes(search: " + '$' + "search, limit: 20, " +
            "censored: false) { id name episodes } }"
        val dados = graphql(
            "Shikimori",
            "https://shikimori.io/api/graphql",
            tokenShikimori(context),
            query,
            JSONObject().put("search", titulo),
        )
        val animes = dados.optJSONArray("animes")
            ?: return emptyList()
        val resultados = mutableListOf<ResultadoTrackerAnime>()
        for (i in 0 until animes.length()) {
            val anime = animes.optJSONObject(i) ?: continue
            val nome = anime.optString("name")
            if (nome.isBlank()) continue
            resultados.add(
                ResultadoTrackerAnime(
                    servico = SHIKIMORI,
                    remoteId = anime.optString("id")
                        .toLongOrNull() ?: continue,
                    titulo = nome,
                    totalEpisodios =
                    anime.optInt("episodes", 0),
                ),
            )
        }
        return resultados
    }

    private fun buscarBangumi(
        context: Context,
        titulo: String,
    ): List<ResultadoTrackerAnime> {
        val corpo = JSONObject()
            .put("keyword", titulo)
            .put("sort", "match")
            .put(
                "filter",
                JSONObject().put(
                    "type",
                    JSONArray().put(2),
                ),
            )
            .toString()
        val pedido = Request.Builder()
            .url(
                "https://api.bgm.tv/v0/search/subjects" +
                    "?limit=20",
            )
            .header(
                "Authorization",
                "Bearer " + tokenBangumi(context),
            )
            .header(
                "User-Agent",
                "inkverse/INKVERSE (Android) " +
                    "(https://github.com/Jefferson24323/" +
                    "Inkverse)",
            )
            .post(
                corpo.toRequestBody(
                    "application/json".toMediaType(),
                ),
            )
            .build()
        val dados = pedidoJson("Bangumi", pedido)
        val itens = dados.optJSONArray("data")
            ?: return emptyList()
        val resultados = mutableListOf<ResultadoTrackerAnime>()
        for (i in 0 until itens.length()) {
            val item = itens.optJSONObject(i) ?: continue
            val nome = item.optString("name_cn")
                .ifBlank { item.optString("name") }
            if (nome.isBlank()) continue
            resultados.add(
                ResultadoTrackerAnime(
                    servico = BANGUMI,
                    remoteId = item.optLong("id"),
                    titulo = nome,
                    totalEpisodios = item.optInt("eps", 0),
                ),
            )
        }
        return resultados
    }

    private fun buscarSimkl(
        context: Context,
        titulo: String,
    ): List<ResultadoTrackerAnime> {
        val busca = URLEncoder.encode(titulo, "UTF-8")
        val caminho = "/search/anime?q=" + busca +
            "&extended=full&limit=20"
        val (codigo, texto) = pedidoSimkl(
            context,
            Request.Builder()
                .url(simklUrl(context, caminho))
                .get(),
        )
        if (codigo !in 200..299) {
            throw IllegalStateException(
                "O Simkl respondeu com erro " + codigo +
                    ". Tente de novo.",
            )
        }
        val itens = runCatching { JSONArray(texto) }
            .getOrNull() ?: return emptyList()
        val resultados = mutableListOf<ResultadoTrackerAnime>()
        for (i in 0 until itens.length()) {
            val item = itens.optJSONObject(i) ?: continue
            val nome = item.optString("title")
            if (nome.isBlank()) continue
            val ids = item.optJSONObject("ids")
            val remoteId = ids?.optLong("simkl", 0L)
                ?.takeIf { it > 0L }
                ?: ids?.optLong("simkl_id", 0L) ?: 0L
            if (remoteId <= 0L) continue
            resultados.add(
                ResultadoTrackerAnime(
                    servico = SIMKL,
                    remoteId = remoteId,
                    titulo = nome,
                    totalEpisodios =
                    item.optInt("ep_count", 0),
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
        when (servico) {
            ANILIST -> puxarAniList(context, remoteId)
            KITSU -> puxarKitsu(context, remoteId)
            SHIKIMORI -> puxarShikimori(context, remoteId)
            BANGUMI -> puxarBangumi(context, remoteId)
            SIMKL -> puxarSimkl(context, remoteId)
            else -> puxarMal(context, remoteId)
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

    private fun entradaKitsu(
        context: Context,
        remoteId: Long,
    ): JSONObject? {
        val query = "query (" + '$' + "id: ID!) { " +
            "findAnimeById(id: " + '$' + "id) { " +
            "myLibraryEntry { id progress rating status } } }"
        val dados = graphql(
            "Kitsu",
            "https://kitsu.app/api/graphql",
            tokenKitsu(context),
            query,
            JSONObject().put("id", remoteId.toString()),
        )
        return dados.optJSONObject("findAnimeById")
            ?.optJSONObject("myLibraryEntry")
    }

    private fun puxarKitsu(
        context: Context,
        remoteId: Long,
    ): EstadoTrackerAnime? {
        val entrada = entradaKitsu(context, remoteId)
            ?: return null
        val nota = if (entrada.isNull("rating")) {
            0
        } else {
            (entrada.optInt("rating", 0) / 2)
                .coerceIn(0, 10)
        }
        return EstadoTrackerAnime(
            status = statusDoKitsu(
                entrada.optString("status"),
            ),
            nota = nota,
            progresso = entrada.optInt("progress", 0),
        )
    }

    private fun entradaShikimori(
        context: Context,
        remoteId: Long,
    ): JSONObject? {
        val query = "query (" + '$' + "ids: String) { " +
            "animes(ids: " + '$' + "ids, limit: 1) { " +
            "userRate { id episodes status score } } }"
        val dados = graphql(
            "Shikimori",
            "https://shikimori.io/api/graphql",
            tokenShikimori(context),
            query,
            JSONObject().put("ids", remoteId.toString()),
        )
        return dados.optJSONArray("animes")
            ?.optJSONObject(0)
            ?.optJSONObject("userRate")
    }

    private fun puxarShikimori(
        context: Context,
        remoteId: Long,
    ): EstadoTrackerAnime? {
        val entrada = entradaShikimori(context, remoteId)
            ?: return null
        return EstadoTrackerAnime(
            status = statusDoShikimori(
                entrada.optString("status"),
            ),
            nota = entrada.optInt("score", 0)
                .coerceIn(0, 10),
            progresso = entrada.optInt("episodes", 0),
        )
    }

    private fun puxarBangumi(
        context: Context,
        remoteId: Long,
    ): EstadoTrackerAnime? {
        val usuario = manager(context).bangumi.getUsername()
        val pedido = Request.Builder()
            .url(
                "https://api.bgm.tv/v0/users/" + usuario +
                    "/collections/" + remoteId,
            )
            .header(
                "Authorization",
                "Bearer " + tokenBangumi(context),
            )
            .header(
                "User-Agent",
                "inkverse/INKVERSE (Android) " +
                    "(https://github.com/Jefferson24323/" +
                    "Inkverse)",
            )
            .get()
            .build()
        val (codigo, texto) = executar(pedido)
        if (codigo == 404) {
            return null
        }
        if (codigo !in 200..299) {
            throw IllegalStateException(
                "O Bangumi respondeu com erro " + codigo +
                    ". Tente de novo.",
            )
        }
        val dados = JSONObject(texto)
        return EstadoTrackerAnime(
            status = statusDoBangumi(dados.optInt("type", 3)),
            nota = if (dados.isNull("rate")) {
                0
            } else {
                dados.optInt("rate", 0).coerceIn(0, 10)
            },
            progresso = if (dados.isNull("ep_status")) {
                0
            } else {
                dados.optInt("ep_status", 0)
            },
        )
    }

    private fun puxarSimkl(
        context: Context,
        remoteId: Long,
    ): EstadoTrackerAnime? {
        val dados = jsonSimkl(
            context,
            Request.Builder()
                .url(
                    simklUrl(
                        context,
                        "/sync/all-items/anime",
                    ),
                )
                .get(),
        )
        val itens = dados.optJSONArray("anime")
            ?: dados.optJSONArray("shows")
            ?: return null
        for (i in 0 until itens.length()) {
            val item = itens.optJSONObject(i) ?: continue
            val ids = item.optJSONObject("anime")
                ?.optJSONObject("ids")
                ?: item.optJSONObject("show")
                    ?.optJSONObject("ids")
                ?: continue
            val idItem = ids.optLong("simkl", 0L)
                .takeIf { it > 0L }
                ?: ids.optLong("simkl_id", 0L)
            if (idItem != remoteId) continue
            return EstadoTrackerAnime(
                status = statusDoSimkl(
                    item.optString("status"),
                ),
                nota = if (item.isNull("user_rating")) {
                    0
                } else {
                    item.optInt("user_rating", 0)
                        .coerceIn(0, 10)
                },
                progresso = item.optInt(
                    "watched_episodes_count",
                    0,
                ),
            )
        }
        return null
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
            when (servico) {
                ANILIST -> enviarAniList(
                    context,
                    remoteId,
                    status,
                    nota,
                    progresso,
                )
                KITSU -> enviarKitsu(
                    context,
                    remoteId,
                    status,
                    nota,
                    progresso,
                )
                SHIKIMORI -> enviarShikimori(
                    context,
                    remoteId,
                    status,
                    nota,
                    progresso,
                )
                BANGUMI -> enviarBangumi(
                    context,
                    remoteId,
                    status,
                    nota,
                    progresso,
                )
                SIMKL -> enviarSimkl(
                    context,
                    remoteId,
                    status,
                    nota,
                    progresso,
                )
                else -> enviarMal(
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

    private fun enviarKitsu(
        context: Context,
        remoteId: Long,
        status: String,
        nota: Int,
        progresso: Int,
    ) {
        val entrada = entradaKitsu(context, remoteId)
        val libraryId = entrada?.optString("id").orEmpty()
        // Nota do Kitsu vai de 2 a 20; a nossa, de 0 a 10.
        val rating: Any = if (nota > 0) {
            nota.coerceIn(0, 10) * 2
        } else {
            JSONObject.NULL
        }
        val dados = if (libraryId.isBlank()) {
            val query = "mutation (" + '$' + "mediaId: ID!, " +
                '$' + "status: LibraryEntryStatusEnum!, " +
                '$' + "progress: Int!, " +
                '$' + "rating: Int) { libraryEntry { " +
                "create(input: { mediaId: " + '$' +
                "mediaId, mediaType: ANIME, status: " +
                '$' + "status, progress: " + '$' +
                "progress, private: false, rating: " +
                '$' + "rating }) { errors { message } " +
                "libraryEntry { id } } } }"
            graphql(
                "Kitsu",
                "https://kitsu.app/api/graphql",
                tokenKitsu(context),
                query,
                JSONObject()
                    .put("mediaId", remoteId.toString())
                    .put("status", statusParaKitsu(status))
                    .put(
                        "progress",
                        progresso.coerceAtLeast(0),
                    )
                    .put("rating", rating),
            ).optJSONObject("libraryEntry")
                ?.optJSONObject("create")
        } else {
            val query = "mutation (" + '$' + "id: ID!, " +
                '$' + "status: LibraryEntryStatusEnum!, " +
                '$' + "progress: Int!, " +
                '$' + "rating: Int) { libraryEntry { " +
                "update(input: { id: " + '$' + "id, " +
                "status: " + '$' + "status, progress: " +
                '$' + "progress, rating: " + '$' +
                "rating }) { errors { message } " +
                "libraryEntry { id } } } }"
            graphql(
                "Kitsu",
                "https://kitsu.app/api/graphql",
                tokenKitsu(context),
                query,
                JSONObject()
                    .put("id", libraryId)
                    .put("status", statusParaKitsu(status))
                    .put(
                        "progress",
                        progresso.coerceAtLeast(0),
                    )
                    .put("rating", rating),
            ).optJSONObject("libraryEntry")
                ?.optJSONObject("update")
        }
        val erros = dados?.optJSONArray("errors")
        if (erros != null && erros.length() > 0) {
            throw IllegalStateException(
                "O Kitsu recusou o pedido. " +
                    "Confira o login e tente de novo.",
            )
        }
    }

    private fun enviarShikimori(
        context: Context,
        remoteId: Long,
        status: String,
        nota: Int,
        progresso: Int,
    ) {
        val entrada = entradaShikimori(context, remoteId)
        val libraryId = entrada?.optString("id").orEmpty()
        val taxa = JSONObject()
            .put("episodes", progresso.coerceAtLeast(0))
            .put("score", nota.coerceIn(0, 10))
            .put("status", statusParaShikimori(status))
        val pedido = if (libraryId.isBlank()) {
            taxa.put(
                "user_id",
                manager(context).shikimori.getUsername(),
            )
            taxa.put("target_id", remoteId)
            taxa.put("target_type", "Anime")
            Request.Builder()
                .url("https://shikimori.io/api/v2/user_rates")
                .post(
                    JSONObject().put("user_rate", taxa)
                        .toString()
                        .toRequestBody(
                            "application/json".toMediaType(),
                        ),
                )
        } else {
            Request.Builder()
                .url(
                    "https://shikimori.io/api/v2/user_rates/" +
                        libraryId,
                )
                .put(
                    JSONObject().put("user_rate", taxa)
                        .toString()
                        .toRequestBody(
                            "application/json".toMediaType(),
                        ),
                )
        }
        pedidoJson(
            "Shikimori",
            pedido
                .header(
                    "Authorization",
                    "Bearer " + tokenShikimori(context),
                )
                .header("User-Agent", "INKVERSE (Android)")
                .build(),
        )
    }

    private fun enviarBangumi(
        context: Context,
        remoteId: Long,
        status: String,
        nota: Int,
        progresso: Int,
    ) {
        val corpo = JSONObject()
            .put("type", statusParaBangumi(status))
            .put("rate", nota.coerceIn(0, 10))
            .put("ep_status", progresso.coerceAtLeast(0))
            .toString()
            .toRequestBody(
                "application/json".toMediaType(),
            )
        val url = "https://api.bgm.tv/v0/users/-" +
            "/collections/" + remoteId
        fun montar(metodo: String): Request {
            val builder = Request.Builder()
                .url(url)
                .header(
                    "Authorization",
                    "Bearer " + tokenBangumi(context),
                )
                .header(
                    "User-Agent",
                    "inkverse/INKVERSE (Android) " +
                        "(https://github.com/Jefferson24323/" +
                        "Inkverse)",
                )
            return if (metodo == "PATCH") {
                builder.patch(corpo).build()
            } else {
                builder.post(corpo).build()
            }
        }
        val (codigo, _) = executar(montar("PATCH"))
        if (codigo in 200..299) {
            return
        }
        if (codigo != 404 && codigo != 400) {
            throw IllegalStateException(
                "O Bangumi respondeu com erro " + codigo +
                    ". Tente de novo.",
            )
        }
        // Ainda nao esta na colecao: cria com POST.
        pedidoJson("Bangumi", montar("POST"))
    }

    private fun enviarSimkl(
        context: Context,
        remoteId: Long,
        status: String,
        nota: Int,
        progresso: Int,
    ) {
        val item = JSONObject()
            .put(
                "ids",
                JSONObject().put("simkl", remoteId),
            )
            .put("status", statusParaSimkl(status))
        if (nota > 0) {
            item.put("rating", nota.coerceIn(0, 10))
        }
        val vistos = progresso.coerceIn(0, 5000)
        if (vistos > 0) {
            val episodios = JSONArray()
            for (numero in 1..vistos) {
                episodios.put(
                    JSONObject().put("number", numero),
                )
            }
            item.put("episodes", episodios)
        }
        val corpo = JSONObject()
            .put("anime", JSONArray().put(item))
            .toString()
        val dados = jsonSimkl(
            context,
            Request.Builder()
                .url(simklUrl(context, "/sync/history"))
                .post(
                    corpo.toRequestBody(
                        "application/json".toMediaType(),
                    ),
                ),
        )
        val naoAchou = dados.optJSONObject("not_found")
        val faltou = (
            naoAchou?.optJSONArray("anime")
                ?.length() ?: 0
            ) +
            (
                naoAchou?.optJSONArray("shows")
                    ?.length() ?: 0
                )
        if (faltou > 0) {
            throw IllegalStateException(
                "O Simkl nao achou esse anime no catalogo " +
                    "dele. Vincule outro resultado.",
            )
        }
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
        TODOS.forEach { servico ->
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
                    // INKVERSE pacote 277 (Yugen): o
                    // progresso automatico nunca anda
                    // pra tras, igual ao manga.
                    // Desmarcar episodio nao baixa o
                    // progresso na conta; vale o maior
                    // entre local e conta. Puxar falhou,
                    // manda o local como antes.
                    val progressoConta = runCatching {
                        puxar(appContext, servico, remoteId)
                            ?.progresso
                    }.getOrNull()
                    val progressoFinal = maxOf(
                        progresso,
                        progressoConta ?: progresso,
                    )
                    enviar(
                        appContext,
                        servico,
                        remoteId,
                        statusLocal.ifBlank { "assistindo" },
                        notaLocal,
                        progressoFinal,
                    )
                }
            }
        }
    }
}
