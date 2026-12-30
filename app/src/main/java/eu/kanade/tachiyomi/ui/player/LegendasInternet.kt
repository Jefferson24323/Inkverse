// INKVERSE pacote 172 (item 15 do PDF) - buscar legenda
// na internet pelo OpenSubtitles, o servico que os players
// usam pra isso. A API exige uma chave do aplicativo
// (consumer): a chave e do Jefferson, colada por ele em
// Configuracoes -> Player e guardada so neste aparelho -
// nunca embutida no codigo nem no repositorio. Busca nao
// tem limite; baixar sem login tem cota pequena (5 por dia
// por IP, zera a meia-noite UTC), e entrar com a conta
// gratuita dele aumenta a cota. A senha nunca e guardada:
// so o token da sessao, que vale 24 horas. Qualquer falha
// vira mensagem em portugues, sem derrubar o episodio.
package eu.kanade.tachiyomi.ui.player

import android.content.Context
import okhttp3.HttpUrl.Companion.toHttpUrl
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.io.File
import java.util.Locale
import java.util.concurrent.TimeUnit

// Uma legenda achada na busca, pronta pra baixar.
data class LegendaInternet(
    val fileId: Long,
    val idioma: String,
    val release: String,
    val downloads: Int,
    val surdos: Boolean,
    val nomeArquivo: String,
)

data class ResultadoBuscaLegenda(
    val legendas: List<LegendaInternet> = emptyList(),
    val erro: String? = null,
)

data class ResultadoDownloadLegenda(
    val arquivo: File? = null,
    val nome: String? = null,
    val restantesHoje: Int? = null,
    val erro: String? = null,
)

object LegendasInternet {

    // Pagina oficial pra criar a conta gratuita e a chave
    // do aplicativo (New Consumer). A chave aparece uma vez
    // e e colada em Configuracoes -> Player.
    const val URL_CHAVE = "https://www.opensubtitles.com/consumers"

    private const val URL_API = "https://api.opensubtitles.com/api/v1"
    private const val CHAVE_PREF = "opensubtitles_api_key"
    private const val TOKEN_PREF = "opensubtitles_token"
    private const val TOKEN_ATE_PREF = "opensubtitles_token_ate"
    private const val USUARIO_PREF = "opensubtitles_usuario"
    private const val LIMITE_BYTES = 10 * 1024 * 1024

    private val cliente: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(15, TimeUnit.SECONDS)
            .readTimeout(30, TimeUnit.SECONDS)
            .callTimeout(45, TimeUnit.SECONDS)
            .build()
    }

    fun chave(context: Context): String {
        return PlayerPreferencias.textoLivre(context, CHAVE_PREF)
            .trim()
    }

    fun salvarChave(context: Context, chave: String): String? {
        return PlayerPreferencias.salvarTextoLivre(
            context,
            CHAVE_PREF,
            chave.trim(),
            maximo = 200,
        )
    }

    fun usuario(context: Context): String {
        return PlayerPreferencias.textoLivre(context, USUARIO_PREF)
    }

    // Logado = token guardado ainda dentro da validade.
    fun logado(context: Context): Boolean {
        return tokenValido(context) != null
    }

    fun sair(context: Context) {
        PlayerPreferencias.salvarTextoLivre(context, TOKEN_PREF, "")
        PlayerPreferencias.salvarTextoLivre(
            context,
            TOKEN_ATE_PREF,
            "",
        )
        PlayerPreferencias.salvarTextoLivre(context, USUARIO_PREF, "")
    }

    // Entra com a conta gratuita dele pra cota de download
    // maior. A senha vai so nesta consulta e nao e guardada;
    // fica o token (24 horas) e o nome de usuario.
    // Devolve erro em portugues ou null quando entrou.
    // Bloqueante: chamar em IO.
    fun entrar(
        context: Context,
        chave: String,
        usuario: String,
        senha: String,
    ): String? {
        if (chave.isBlank()) {
            return "Cole a chave do OpenSubtitles antes de entrar."
        }
        if (usuario.isBlank() || senha.isEmpty()) {
            return "Preencha usuario e senha do OpenSubtitles."
        }
        return runCatching {
            val corpo = JSONObject()
                .put("username", usuario.trim())
                .put("password", senha)
                .toString()
            val pedido = Request.Builder()
                .url("$URL_API/login")
                .header("Api-Key", chave.trim())
                .header("User-Agent", "INKVERSE v1.0")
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
                    return@runCatching erroHttp(
                        resposta.code,
                        texto,
                        login = true,
                    )
                }
                val token = JSONObject(texto)
                    .optString("token")
                    .trim()
                if (token.isEmpty()) {
                    return@runCatching "O OpenSubtitles nao " +
                        "devolveu a sessao. Tente de novo."
                }
                PlayerPreferencias.salvarTextoLivre(
                    context,
                    TOKEN_PREF,
                    token,
                )
                PlayerPreferencias.salvarTextoLivre(
                    context,
                    TOKEN_ATE_PREF,
                    (
                        System.currentTimeMillis() +
                            23L * 60L * 60L * 1000L
                        ).toString(),
                )
                PlayerPreferencias.salvarTextoLivre(
                    context,
                    USUARIO_PREF,
                    usuario.trim(),
                )
                null
            }
        }.getOrElse {
            "Não consegui falar com o OpenSubtitles. " +
                "Confira a internet e tente de novo."
        }
    }

    // Busca pelo titulo do anime e numero do episodio, nos
    // idiomas preferidos da legenda. Bloqueante: chamar em
    // IO. Sem resultado com o numero, tenta sem o numero
    // (temporada que a fonte numera diferente).
    fun buscar(
        context: Context,
        titulo: String?,
        numeroEpisodio: Int?,
        idiomasPreferidos: String,
    ): ResultadoBuscaLegenda {
        val chave = chave(context)
        if (chave.isBlank()) {
            return ResultadoBuscaLegenda(
                erro = "Falta a chave do OpenSubtitles. " +
                    "Pegue a gratuita e cole em " +
                    "Configurações -> Player.",
            )
        }
        val consulta = AniSkip.limparTitulo(titulo)
            ?: titulo?.trim().orEmpty()
        if (consulta.length < 2) {
            return ResultadoBuscaLegenda(
                erro = "Não achei o titulo deste episodio " +
                    "pra buscar a legenda.",
            )
        }
        val idiomas = idiomasOpenSubtitles(idiomasPreferidos)
        val primeira = buscarUmaVez(
            context,
            chave,
            consulta,
            numeroEpisodio,
            idiomas,
        )
        if (primeira.erro != null ||
            primeira.legendas.isNotEmpty() ||
            numeroEpisodio == null
        ) {
            return primeira
        }
        return buscarUmaVez(context, chave, consulta, null, idiomas)
    }

    private fun buscarUmaVez(
        context: Context,
        chave: String,
        consulta: String,
        numeroEpisodio: Int?,
        idiomas: String,
    ): ResultadoBuscaLegenda {
        return runCatching {
            val url = "$URL_API/subtitles".toHttpUrl()
                .newBuilder()
                .addQueryParameter("query", consulta)
                .addQueryParameter("languages", idiomas)
                .apply {
                    if (numeroEpisodio != null &&
                        numeroEpisodio in 1..1500
                    ) {
                        addQueryParameter("type", "episode")
                        addQueryParameter(
                            "episode_number",
                            numeroEpisodio.toString(),
                        )
                    }
                }
                .build()
            val pedido = pedidoApi(context, chave)
                .url(url)
                .get()
                .build()
            cliente.newCall(pedido).execute().use { resposta ->
                val texto = resposta.body?.string().orEmpty()
                if (!resposta.isSuccessful) {
                    return@runCatching ResultadoBuscaLegenda(
                        erro = erroHttp(resposta.code, texto),
                    )
                }
                val dados = JSONObject(texto).optJSONArray("data")
                val achadas = mutableListOf<LegendaInternet>()
                if (dados != null) {
                    for (i in 0 until dados.length()) {
                        val atributos = dados.optJSONObject(i)
                            ?.optJSONObject("attributes")
                            ?: continue
                        val arquivos = atributos
                            .optJSONArray("files")
                        val arquivo = arquivos?.optJSONObject(0)
                            ?: continue
                        val fileId = arquivo.optLong("file_id")
                        if (fileId <= 0) continue
                        achadas.add(
                            LegendaInternet(
                                fileId = fileId,
                                idioma = atributos
                                    .optString("language")
                                    .trim(),
                                release = atributos
                                    .optString("release")
                                    .trim(),
                                downloads = atributos
                                    .optInt("download_count"),
                                surdos = atributos
                                    .optBoolean("hearing_impaired"),
                                nomeArquivo = arquivo
                                    .optString("file_name")
                                    .trim(),
                            ),
                        )
                    }
                }
                ResultadoBuscaLegenda(
                    legendas = achadas
                        .sortedByDescending { it.downloads }
                        .take(30),
                )
            }
        }.getOrElse {
            ResultadoBuscaLegenda(
                erro = "Não consegui falar com o " +
                    "OpenSubtitles. Confira a internet " +
                    "e tente de novo.",
            )
        }
    }

    // Baixa a legenda escolhida pro cache, no mesmo lugar
    // da legenda de arquivo do celular, pronta pro MPV.
    // Bloqueante: chamar em IO.
    fun baixar(
        context: Context,
        legenda: LegendaInternet,
    ): ResultadoDownloadLegenda {
        val chave = chave(context)
        if (chave.isBlank()) {
            return ResultadoDownloadLegenda(
                erro = "Falta a chave do OpenSubtitles. " +
                    "Pegue a gratuita e cole em " +
                    "Configurações -> Player.",
            )
        }
        return runCatching {
            val corpo = JSONObject()
                .put("file_id", legenda.fileId)
                .put("sub_format", "srt")
                .toString()
            val pedido = pedidoApi(context, chave)
                .url("$URL_API/download")
                .post(
                    corpo.toRequestBody(
                        "application/json".toMediaType(),
                    ),
                )
                .build()
            val (link, nomeServidor, restantes) =
                cliente.newCall(pedido).execute().use { resposta ->
                    val texto = resposta.body?.string().orEmpty()
                    if (!resposta.isSuccessful) {
                        if (resposta.code == 401) sair(context)
                        return@runCatching ResultadoDownloadLegenda(
                            erro = erroHttp(resposta.code, texto),
                        )
                    }
                    val json = JSONObject(texto)
                    Triple(
                        json.optString("link").trim(),
                        json.optString("file_name").trim(),
                        if (json.has("remaining")) {
                            json.optInt("remaining")
                        } else {
                            null
                        },
                    )
                }
            if (!link.startsWith("https://")) {
                return@runCatching ResultadoDownloadLegenda(
                    erro = "O OpenSubtitles nao devolveu o " +
                        "arquivo da legenda. Tente outra.",
                )
            }
            // O link ja vem assinado: a chave nao vai junto
            // pra nao vazar pra outro servidor.
            val pedidoArquivo = Request.Builder()
                .url(link)
                .header("User-Agent", "INKVERSE v1.0")
                .get()
                .build()
            val bytes = cliente.newCall(pedidoArquivo).execute()
                .use { resposta ->
                    if (!resposta.isSuccessful) {
                        return@runCatching ResultadoDownloadLegenda(
                            erro = "Não consegui baixar o arquivo " +
                                "da legenda. Tente outra.",
                        )
                    }
                    val corpoArquivo = resposta.body
                        ?: return@runCatching ResultadoDownloadLegenda(
                            erro = "A legenda veio vazia. " +
                                "Tente outra.",
                        )
                    val lidos = corpoArquivo.bytes()
                    if (lidos.size > LIMITE_BYTES) {
                        return@runCatching ResultadoDownloadLegenda(
                            erro = "Essa legenda e grande demais " +
                                "pro player. Tente outra.",
                        )
                    }
                    lidos
                }
            val textoLegenda = String(bytes, Charsets.UTF_8)
                .removePrefix("\uFEFF")
            if (!textoLegenda.contains("-->")) {
                return@runCatching ResultadoDownloadLegenda(
                    erro = "Essa legenda nao veio num formato " +
                        "que o player le. Tente outra.",
                )
            }
            val nomeBase = nomeServidor.ifBlank {
                legenda.nomeArquivo
            }.ifBlank { legenda.release }
                .replace('/', '_')
                .replace('\\', '_')
                .trim()
                .ifBlank { "legenda-internet" }
            val nomeFinal = if (
                nomeBase.lowercase(Locale.ROOT).endsWith(".srt")
            ) {
                nomeBase
            } else {
                nomeBase.substringBeforeLast('.') + ".srt"
            }
            val pasta = File(context.cacheDir, "legendas-inkverse")
            pasta.mkdirs()
            val arquivo = File(pasta, nomeFinal)
            arquivo.writeText(textoLegenda, Charsets.UTF_8)
            ResultadoDownloadLegenda(
                arquivo = arquivo,
                nome = nomeFinal,
                restantesHoje = restantes,
            )
        }.getOrElse {
            ResultadoDownloadLegenda(
                erro = "Não consegui baixar a legenda. " +
                    "Confira a internet e tente de novo.",
            )
        }
    }

    fun nomeIdioma(codigo: String): String {
        return when (codigo.lowercase(Locale.ROOT)) {
            "pt-br" -> "Português (Brasil)"
            "pt-pt", "pt" -> "Português"
            "en" -> "Inglês"
            "es" -> "Espanhol"
            "ja" -> "Japonês"
            else -> codigo.uppercase(Locale.ROOT)
        }
    }

    private fun tokenValido(context: Context): String? {
        val token = PlayerPreferencias
            .textoLivre(context, TOKEN_PREF)
            .trim()
        val ate = PlayerPreferencias
            .textoLivre(context, TOKEN_ATE_PREF)
            .toLongOrNull() ?: 0L
        return token.takeIf {
            it.isNotEmpty() && ate > System.currentTimeMillis()
        }
    }

    private fun pedidoApi(
        context: Context,
        chave: String,
    ): Request.Builder {
        val construtor = Request.Builder()
            .header("Api-Key", chave)
            .header("User-Agent", "INKVERSE v1.0")
            .header("Accept", "application/json")
            .header("Content-Type", "application/json")
        val token = tokenValido(context)
        if (token != null) {
            construtor.header("Authorization", "Bearer $token")
        }
        return construtor
    }

    // Idiomas preferidos do player ("pt,por,pob,en") pros
    // codigos do OpenSubtitles ("pt-BR,en").
    private fun idiomasOpenSubtitles(preferidos: String): String {
        val codigos = preferidos.split(',')
            .map { it.trim().lowercase(Locale.ROOT) }
            .mapNotNull { codigo ->
                when (codigo) {
                    "pt", "por", "pob", "pt-br" -> "pt-BR"
                    "en", "eng" -> "en"
                    "es", "spa" -> "es"
                    "ja", "jpn" -> "ja"
                    else -> null
                }
            }
            .distinct()
        return codigos.ifEmpty { listOf("pt-BR", "en") }
            .joinToString(",")
    }

    // Erro do servico em portugues, sem nunca mostrar a
    // chave, a senha ou o token.
    private fun erroHttp(
        codigo: Int,
        corpo: String,
        login: Boolean = false,
    ): String {
        val mensagem = runCatching {
            JSONObject(corpo).optString("message").trim()
        }.getOrDefault("")
        return when {
            login && codigo == 401 ->
                "Usuário ou senha do OpenSubtitles nao " +
                    "conferem. Confira e tente de novo."
            codigo == 401 ->
                "A sessao do OpenSubtitles venceu. Entre " +
                    "de novo em Configuracoes -> Player."
            codigo == 403 ->
                "O OpenSubtitles recusou a chave. Confira " +
                    "se colou a chave do aplicativo inteira " +
                    "em Configuracoes -> Player."
            codigo == 406 ->
                "O limite de downloads de legenda de hoje " +
                    "acabou (sem entrar na conta sao 5 por " +
                    "dia; zera a meia-noite UTC). Entrar " +
                    "com a conta gratuita em Configuracoes " +
                    "-> Player aumenta a cota."
            codigo == 429 ->
                "Muitas consultas seguidas ao OpenSubtitles. " +
                    "Espere um pouco e tente de novo."
            mensagem.isNotEmpty() ->
                "O OpenSubtitles respondeu: $mensagem"
            else ->
                "O OpenSubtitles respondeu com erro " +
                    "$codigo. Tente de novo."
        }
    }
}
