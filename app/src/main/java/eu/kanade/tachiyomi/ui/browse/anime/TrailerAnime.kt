package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import eu.kanade.tachiyomi.ui.player.AniSkip
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.TimeUnit

// INKVERSE pacote 99 (item 28 do PDF de sugestoes):
// trailer nos detalhes do anime. O botao Trailer
// busca o trailer oficial na busca publica do
// AniList (sem login, mesma rota do pacote 98 e do
// AniSkip), casando o titulo com a mesma pontuacao
// do AniSkip pra nao abrir trailer de temporada
// errada, e abre no YouTube/navegador do aparelho.
// Cache por anime no aparelho (30 dias com trailer,
// 7 dias sem) pra nao buscar toda hora. So sai do
// aparelho o titulo do anime.

object TrailerAnime {

    private const val PREFS_CACHE = "inkverse_trailer"
    private const val URL_ANILIST = "https://graphql.anilist.co"
    private const val VALIDADE_COM_MS = 30L * 24 * 60 * 60 * 1000
    private const val VALIDADE_SEM_MS = 7L * 24 * 60 * 60 * 1000
    private const val PONTOS_MINIMOS = 78.0

    // Cliente proprio, sem cookie nem cabecalho do
    // app: a consulta e publica e nao pede conta.
    private val cliente: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(10, TimeUnit.SECONDS)
            .readTimeout(10, TimeUnit.SECONDS)
            .callTimeout(15, TimeUnit.SECONDS)
            .build()
    }

    // Bloqueante: chamar em IO. Devolve o endereco
    // do trailer, texto vazio quando o AniList nao
    // tem trailer pra este anime (ou o titulo nao
    // casou com seguranca) e null quando a busca
    // falhou (sem rede/AniList fora), pra tela
    // avisar em portugues sem gravar cache do erro.
    fun buscar(
        context: Context,
        fonteId: Long,
        animeUrl: String,
        titulo: String,
    ): String? {
        if (titulo.isBlank()) return ""
        val chave = "f" + fonteId + "|" + animeUrl
        val prefs = runCatching {
            context.getSharedPreferences(
                PREFS_CACHE,
                Context.MODE_PRIVATE,
            )
        }.getOrNull()
        val guardado = runCatching {
            prefs?.getString(chave, null)
        }.getOrNull()
        if (guardado != null) {
            val partes = guardado.split("|", limit = 2)
            val quando = partes.getOrNull(0)?.toLongOrNull() ?: 0L
            val endereco = partes.getOrNull(1).orEmpty()
            val validade = if (endereco.isBlank()) {
                VALIDADE_SEM_MS
            } else {
                VALIDADE_COM_MS
            }
            if (System.currentTimeMillis() - quando < validade) {
                return endereco
            }
        }
        val encontrado = buscarNoAniList(titulo) ?: return null
        runCatching {
            prefs?.edit()
                ?.putString(
                    chave,
                    System.currentTimeMillis().toString() +
                        "|" + encontrado,
                )
                ?.apply()
        }
        return encontrado
    }

    private fun buscarNoAniList(titulo: String): String? {
        val consulta = "query (\$busca: String) { " +
            "Page(page: 1, perPage: 10) { " +
            "media(search: \$busca, type: ANIME, " +
            "sort: SEARCH_MATCH) { " +
            "title { romaji english native } synonyms " +
            "trailer { id site } } } }"
        val corpo = JSONObject()
            .put("query", consulta)
            .put("variables", JSONObject().put("busca", titulo))
            .toString()
        val requisicao = Request.Builder()
            .url(URL_ANILIST)
            .header("Accept", "application/json")
            .header("User-Agent", "INKVERSE (Android)")
            .post(
                corpo.toRequestBody(
                    "application/json; charset=utf-8".toMediaType(),
                ),
            )
            .build()
        val texto = runCatching {
            cliente.newCall(requisicao).execute().use { resposta ->
                if (!resposta.isSuccessful) return@use null
                resposta.body.string().takeIf { it.isNotBlank() }
            }
        }.getOrNull() ?: return null
        val midias = runCatching {
            JSONObject(texto)
                .optJSONObject("data")
                ?.optJSONObject("Page")
                ?.optJSONArray("media")
        }.getOrNull() ?: return null
        val buscado = AniSkip.normalizar(titulo)
        var melhorEndereco = ""
        var melhorPontos = 0.0
        for (indice in 0 until midias.length()) {
            val midia = midias.optJSONObject(indice) ?: continue
            val endereco = enderecoDoTrailer(midia) ?: continue
            val nomes = mutableListOf<String>()
            val titulos = midia.optJSONObject("title")
            if (titulos != null) {
                for (campo in listOf("romaji", "english", "native")) {
                    val nome = titulos.optString(campo)
                    if (nome.isNotBlank()) nomes.add(nome)
                }
            }
            val sinonimos: JSONArray? = midia.optJSONArray("synonyms")
            if (sinonimos != null) {
                for (posicao in 0 until sinonimos.length()) {
                    val nome = sinonimos.optString(posicao)
                    if (nome.isNotBlank()) nomes.add(nome)
                }
            }
            val pontos = nomes.maxOfOrNull { nome ->
                pontuar(buscado, AniSkip.normalizar(nome))
            } ?: 0.0
            if (pontos > melhorPontos) {
                melhorPontos = pontos
                melhorEndereco = endereco
            }
        }
        // So aceita match razoavel, igual ao AniSkip:
        // abaixo disso e outro anime (temporada ou
        // remake) e abrir o trailer dele seria pior
        // que avisar que nao achou.
        return if (melhorPontos >= PONTOS_MINIMOS) {
            melhorEndereco
        } else {
            ""
        }
    }

    // Trailer do AniList vem com id e site (youtube
    // ou dailymotion). Id estranho fica fora, pra
    // nunca montar endereco com texto qualquer.
    private fun enderecoDoTrailer(midia: JSONObject): String? {
        val trailer = midia.optJSONObject("trailer") ?: return null
        val id = trailer.optString("id").trim()
        if (id.isBlank() ||
            !id.matches(Regex("[A-Za-z0-9_-]+"))
        ) {
            return null
        }
        return when (trailer.optString("site").lowercase()) {
            "youtube" -> "https://www.youtube.com/watch?v=" + id
            "dailymotion" -> "https://www.dailymotion.com/video/" + id
            else -> null
        }
    }

    // Mesma pontuacao do AniSkip, os dois titulos ja
    // normalizados: igualdade vale 100; um contido
    // no outro vale conforme a semelhanca de tamanho
    // (temporada/parte a mais ou a menos e outro
    // anime); palavras quase iguais em outra ordem
    // valem um pouco menos.
    // INKVERSE pacote 100: internal pra ordem pra
    // assistir casar o titulo com a mesma regra.
    internal fun pontuar(buscado: String, candidato: String): Double {
        if (buscado.isEmpty() || candidato.isEmpty()) return 0.0
        if (buscado == candidato) return 100.0
        val tokensBuscado = buscado.split(" ")
        val tokensCandidato = candidato.split(" ")
        val menor = minOf(tokensBuscado.size, tokensCandidato.size)
        val maior = maxOf(tokensBuscado.size, tokensCandidato.size)
        val contido = (" " + candidato + " ")
            .contains(" " + buscado + " ") ||
            (" " + buscado + " ").contains(" " + candidato + " ")
        if (contido) {
            val sobrando = if (tokensBuscado.size > tokensCandidato.size) {
                tokensBuscado - tokensCandidato.toSet()
            } else {
                tokensCandidato - tokensBuscado.toSet()
            }
            val outraTemporada = sobrando.any { token ->
                token == "finalseason" || MARCADORES.any { marcador ->
                    token.startsWith(marcador) &&
                        token.length > marcador.length &&
                        token.drop(marcador.length)
                            .all { it.isDigit() }
                }
            }
            if (outraTemporada) return 0.0
            val semelhanca = menor.toDouble() / maior.toDouble()
            if (semelhanca >= 0.66) return 60.0 + 30.0 * semelhanca
            return 0.0
        }
        val conjuntoBuscado = tokensBuscado.toSet()
        val conjuntoCandidato = tokensCandidato.toSet()
        val comuns = conjuntoBuscado.intersect(conjuntoCandidato).size
        val uniao = conjuntoBuscado.union(conjuntoCandidato).size
        if (uniao == 0) return 0.0
        val semelhanca = comuns.toDouble() / uniao.toDouble()
        if (semelhanca >= 0.75) return 60.0 + 25.0 * semelhanca
        return 0.0
    }

    private val MARCADORES = setOf("season", "part", "cour")
}
