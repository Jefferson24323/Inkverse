#!/usr/bin/env python3
# INKVERSE pacote 41 - AniSkip (pular abertura/encerramento
# pelo tempo exato da comunidade): arquivo novo AniSkip.kt
# resolve o ID do MyAnimeList pelo titulo do anime na busca
# publica do AniList (sem login, cache local so de match
# aceito, pontuacao com temporada/parte) e busca os
# intervalos op/ed/mixed-op/mixed-ed na api.aniskip.com
# (sem chave), validados contra a duracao. O botao Pular
# abertura usa AniSkip primeiro, depois capitulo (38),
# depois o avanco configurado; rotulo acompanha o
# encerramento. Busca uma vez por episodio quando a
# duracao e conhecida, em IO com tempo curto, qualquer
# falha em silencio com fallback normal. Ligado por padrao
# em Configuracoes -> Player -> Reproducao, com aviso do
# que sai do aparelho; desligado ou com modo anonimo
# ligado, nada sai do aparelho. Sem dependencia nova
# (OkHttp e org.json ja sao do app). Idempotente e de
# estado parcialmente aplicado: edicao ja aplicada e
# reconhecida e pulada; ancora faltando sem a edicao
# aplicada aborta sem escrever nada. Construido sobre o
# pacote 40 (main bc241cd).
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
PREFS = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerPreferencias.kt"
SETTINGS = (
    "app/src/main/java/eu/kanade/presentation/more/settings/"
    "screen/SettingsPlayerScreen.kt"
)
PLAYER = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
ANISKIP = "app/src/main/java/eu/kanade/tachiyomi/ui/player/AniSkip.kt"

EDICOES = []


def edicao(arquivo, marcador, antigo, novo):
    EDICOES.append((arquivo, marcador, antigo, novo))


# --- PlayerPreferencias: campo novo (ligado) ---
edicao(
    PREFS,
    "val aniSkip: Boolean,",
    """    val contagemProximoSegundos: Int,""",
    """    val contagemProximoSegundos: Int,
    // INKVERSE (auditoria 41): AniSkip ligado por padrao,
    // igual a traducao automatica; desligado, nada sai do
    // aparelho e o pulo volta a capitulo/avanco fixo.
    val aniSkip: Boolean,""",
)
edicao(
    PREFS,
    'aniSkip = guardado.getBoolean("aniskip", true)',
    """            contagemProximoSegundos = guardado.getInt("contagem_proximo", 5)
                .takeIf { it in CONTAGENS } ?: 5,""",
    """            contagemProximoSegundos = guardado.getInt("contagem_proximo", 5)
                .takeIf { it in CONTAGENS } ?: 5,
            aniSkip = guardado.getBoolean("aniskip", true),""",
)
edicao(
    PREFS,
    "fun prefAniSkip",
    """    fun prefContagemProximo(context: Context): Preference<Int> {
        return prefInteiro(context, "contagem_proximo", 5)
    }""",
    """    fun prefContagemProximo(context: Context): Preference<Int> {
        return prefInteiro(context, "contagem_proximo", 5)
    }

    fun prefAniSkip(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "aniskip", true)
    }""",
)

# --- SettingsPlayerScreen: interruptor em Reproducao ---
edicao(
    SETTINGS,
    "prefAniSkip(context)",
    """                        title = "Tempo da contagem",
                        subtitle = "Espera antes do próximo episódio: %s",
                    ),""",
    """                        title = "Tempo da contagem",
                        subtitle = "Espera antes do próximo episódio: %s",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefAniSkip(context),
                        title = "AniSkip (pular abertura/encerramento)",
                        subtitle = "Busca os tempos exatos de abertura e " +
                            "encerramento na comunidade AniSkip. Pra achar " +
                            "o anime, envia só o título dele e o número " +
                            "do episódio. Desligado, nada sai do aparelho " +
                            "e o botão volta a usar capítulo ou o avanço " +
                            "configurado acima",
                    ),""",
)

# --- PlayerActivity: estado, busca e botao ---
edicao(
    PLAYER,
    "var intervalosAniSkip",
    """    var capitulos by remember {
        mutableStateOf<List<CapituloPlayer>>(emptyList())
    }""",
    """    var capitulos by remember {
        mutableStateOf<List<CapituloPlayer>>(emptyList())
    }
    // INKVERSE (auditoria 41): intervalos da AniSkip do
    // episodio e a guarda da busca unica (episodio + numero
    // + duracao arredondada). Lista vazia = sem AniSkip, o
    // botao usa capitulo ou avanco configurado.
    var intervalosAniSkip by remember {
        mutableStateOf<List<IntervaloAniSkip>>(emptyList())
    }
    val buscasAniSkip = remember { mutableSetOf<String>() }""",
)
edicao(
    PLAYER,
    "val episodioAtualAniSkip",
    """    // Troca pra qualquer episodio da lista (vizinho ou escolhido""",
    """    // INKVERSE (auditoria 41): busca AniSkip uma vez por
    // episodio, quando a duracao e conhecida. Numero vem da
    // lista de episodios (inteiro) ou, sem ele, do titulo do
    // episodio; fracionario fica sem AniSkip. Desligado nas
    // configuracoes ou com o modo anonimo ligado, nada sai
    // do aparelho. Qualquer falha vira lista vazia, sem erro
    // na tela, e a guarda impede repetir a busca em loop.
    val episodioAtualAniSkip = episodiosLista.firstOrNull {
        it.id == episodioId
    }
    val numeroAniSkip: Int? = when {
        episodioAtualAniSkip == null ->
            AniSkip.numeroDoTitulo(titulo)
        episodioAtualAniSkip.numero > 0 &&
            episodioAtualAniSkip.numero % 1.0 == 0.0 ->
            episodioAtualAniSkip.numero.toInt()
        episodioAtualAniSkip.numero > 0 -> null
        else -> AniSkip.numeroDoTitulo(titulo)
    }
    val duracaoAniSkipSeg = duracaoMs / 1000.0
    LaunchedEffect(
        episodioId,
        numeroAniSkip,
        duracaoMs > 0,
        modoAnonimo,
    ) {
        if (modoAnonimo) {
            intervalosAniSkip = emptyList()
            return@LaunchedEffect
        }
        val numero = numeroAniSkip
        if (numero == null) {
            intervalosAniSkip = emptyList()
            return@LaunchedEffect
        }
        if (!configPlayer.aniSkip) return@LaunchedEffect
        if (animeTitulo.isNullOrBlank() || duracaoAniSkipSeg <= 0) {
            return@LaunchedEffect
        }
        val chave = episodioId.toString() + "|" + numero + "|" +
            AniSkip.duracaoArredondada(duracaoAniSkipSeg)
        if (!buscasAniSkip.add(chave)) return@LaunchedEffect
        intervalosAniSkip = emptyList()
        intervalosAniSkip = withContext(Dispatchers.IO) {
            AniSkip.buscar(
                context = context,
                tituloAnime = animeTitulo,
                numeroEpisodio = numero,
                duracaoSeg = duracaoAniSkipSeg,
            )
        }
    }

    // Troca pra qualquer episodio da lista (vizinho ou escolhido""",
)
edicao(
    PLAYER,
    "Pulou a abertura (AniSkip)",
    """        val destino = destinoPuloCapitulo(
            capitulos,
            posicaoSeg,
            duracaoSeg,
        )
        if (destino == null) {""",
    """        // AniSkip primeiro (tempo exato da comunidade),
        // depois capitulo, depois o avanco configurado.
        val destinoAniSkip = AniSkip.destino(
            intervalosAniSkip,
            posicaoSeg,
            duracaoSeg,
        )
        if (destinoAniSkip != null) {
            runCatching {
                motor.setPropertyDouble(
                    "time-pos",
                    destinoAniSkip.first,
                )
            }
            aviso = if (destinoAniSkip.second == "encerramento") {
                "Pulou o encerramento (AniSkip)"
            } else {
                "Pulou a abertura (AniSkip)"
            }
            mostrarControles()
            return
        }
        val destino = destinoPuloCapitulo(
            capitulos,
            posicaoSeg,
            duracaoSeg,
        )
        if (destino == null) {""",
)
edicao(
    PLAYER,
    "fun rotuloPuloAbertura(): String {\n        val destinoAniSkip",
    """    fun rotuloPuloAbertura(): String {
        val destino = destinoPuloCapitulo(""",
    """    fun rotuloPuloAbertura(): String {
        val destinoAniSkip = AniSkip.destino(
            intervalosAniSkip,
            posicaoMs / 1000.0,
            duracaoMs / 1000.0,
        )
        if (destinoAniSkip != null) {
            return if (destinoAniSkip.second == "encerramento") {
                "Pular encerramento"
            } else {
                "Pular abertura"
            }
        }
        val destino = destinoPuloCapitulo(""",
)

# --- AniSkip.kt: arquivo novo ---
CONTEUDO_ANISKIP = r'''// INKVERSE (auditoria 41) - AniSkip: tempos de abertura e
// encerramento marcados pela comunidade AniSkip, pro botao
// Pular abertura pular pro fim exato em vez do avanco fixo.
// O player nao tem o ID do MyAnimeList que a AniSkip pede,
// entao o ID e resolvido pelo titulo do anime na busca
// publica do AniList (sem login) e guardado em cache local.
// Qualquer falha (sem rede, titulo que nao casa, episodio
// sem dados) devolve lista vazia em silencio e o player
// segue com capitulo ou avanco configurado, igual a antes.
// So sai do aparelho o titulo do anime (pra achar o ID) e,
// na AniSkip, o ID, o numero do episodio e a duracao.
package eu.kanade.tachiyomi.ui.player

import android.content.Context
import okhttp3.HttpUrl.Companion.toHttpUrl
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.text.Normalizer
import java.util.Locale
import java.util.concurrent.TimeUnit
import kotlin.math.roundToInt

// Intervalo de abertura/encerramento em segundos, ja
// validado contra a duracao do episodio.
data class IntervaloAniSkip(
    val inicioSeg: Double,
    val fimSeg: Double,
    val encerramento: Boolean,
)

object AniSkip {

    private const val PREFS_CACHE = "inkverse_aniskip"
    private const val URL_ANILIST = "https://graphql.anilist.co"
    private const val URL_ANISKIP = "https://api.aniskip.com/v2/skip-times"

    // Cliente proprio, sem cookie nem cabecalho do app: as
    // duas consultas sao publicas e nao precisam de conta.
    // Tempo curto pra nunca segurar o player esperando rede.
    private val cliente: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(8, TimeUnit.SECONDS)
            .readTimeout(8, TimeUnit.SECONDS)
            .callTimeout(8, TimeUnit.SECONDS)
            .build()
    }

    // Busca os intervalos do episodio. Bloqueante: chamar em
    // IO. Nunca lanca; sem match ou sem dados, lista vazia.
    fun buscar(
        context: Context,
        tituloAnime: String?,
        numeroEpisodio: Int,
        duracaoSeg: Double,
    ): List<IntervaloAniSkip> {
        if (numeroEpisodio !in 1..1500 || duracaoSeg <= 0) {
            return emptyList()
        }
        val tituloLimpo = limparTitulo(tituloAnime) ?: return emptyList()
        val malId = resolverMalId(context, tituloLimpo) ?: return emptyList()
        return buscarIntervalos(malId, numeroEpisodio, duracaoSeg)
    }

    // Destino do pulo: fim do intervalo atual, ou do proximo
    // se ele comeca em ate 2 min (mesma janela do capitulo,
    // prologo antes da abertura). Devolve fim + tipo
    // ("abertura"/"encerramento"), ou null sem intervalo na
    // janela. Intervalo ja passado nao volta.
    fun destino(
        intervalos: List<IntervaloAniSkip>,
        posicaoSeg: Double,
        duracaoSeg: Double,
    ): Pair<Double, String>? {
        val ordenados = intervalos.sortedWith(
            compareBy<IntervaloAniSkip> { it.inicioSeg }
                .thenByDescending { it.fimSeg },
        )
        for (intervalo in ordenados) {
            if (intervalo.fimSeg <= posicaoSeg + 1) continue
            if (intervalo.inicioSeg - posicaoSeg > 120.0) continue
            val fim = if (duracaoSeg > 2) {
                minOf(intervalo.fimSeg, duracaoSeg - 1)
            } else {
                intervalo.fimSeg
            }
            if (fim <= posicaoSeg + 1) continue
            val tipo = if (intervalo.encerramento) {
                "encerramento"
            } else {
                "abertura"
            }
            return fim to tipo
        }
        return null
    }

    // Numero do episodio a partir do titulo do episodio
    // ("Episodio 5", "Ep. 5", "E05", "Episode 12"). Cuidado
    // pra nao pegar ano (4 digitos) nem temporada ("2a
    // Temporada - Episodio 5" pega o 5, nao o 2) e pra nao
    // transformar fracionario (5.5) em inteiro. Sem padrao
    // claro, null e o episodio fica sem AniSkip.
    fun numeroDoTitulo(titulo: String?): Int? {
        val texto = titulo?.trim().orEmpty()
        if (texto.isEmpty()) return null
        val semAcento = removerAcentos(texto.lowercase())
        val padroes = listOf(
            Regex("""\b(?:episodio|episode|ep|capitulo|cap)\.?\s*#?\s*(\d{1,4})(?![\d.,])"""),
            Regex("""\bs\d{1,2}e(\d{1,4})(?![\d.,])"""),
            Regex("""\b\d{1,2}x(\d{1,4})(?![\d.,])"""),
            Regex("""\be(\d{1,4})(?![\d.,])"""),
            Regex("""#\s*(\d{1,4})(?![\d.,])"""),
        )
        for (padrao in padroes) {
            val numero = padrao.find(semAcento)
                ?.groupValues?.getOrNull(1)?.toIntOrNull()
            if (numero != null && numero in 1..1500) return numero
        }
        return null
    }

    // Tira do titulo o que a fonte costuma colar e nao faz
    // parte do nome (colchetes, dublado/legendado, ano entre
    // parenteses), sem remover temporada/parte, que mudam o
    // ID. Titulo vazio depois da limpeza vira null.
    fun limparTitulo(titulo: String?): String? {
        var texto = titulo?.trim().orEmpty()
        if (texto.isEmpty()) return null
        texto = texto.replace(Regex("""\[[^\]]*]"""), " ")
        texto = texto.replace(Regex("""\{[^}]*}"""), " ")
        texto = texto.replace(Regex("""\(([^)]*)\)""")) { achado ->
            val dentro = removerAcentos(
                achado.groupValues[1].lowercase(),
            ).trim()
            val ruido = dentro.split(Regex("""[^a-z0-9]+"""))
                .filter { it.isNotEmpty() }
                .all { parte ->
                    parte in RUIDOS ||
                        parte.matches(Regex("""(19|20)\d\d"""))
                }
            if (ruido) " " else " " + achado.groupValues[1] + " "
        }
        val palavras = texto.split(Regex("""\s+"""))
            .map { it.trim(' ', '-', '|', ':', '·', '•') }
            .filter { palavra ->
                palavra.isNotEmpty() &&
                    removerAcentos(palavra.lowercase()) !in RUIDOS
            }
        val limpo = palavras.joinToString(" ")
            .trim(' ', '-', '|', ':', '·', '•')
        return limpo.takeIf { it.length >= 2 }
    }

    private val RUIDOS = setOf(
        "dublado", "dublada", "legendado", "legendada",
        "dub", "sub", "dubbed", "subbed", "pt-br", "ptbr",
        "portugues", "completo", "completa", "hd", "fullhd",
        "1080p", "720p", "480p", "bluray", "webrip",
    )

    // ID do MyAnimeList pelo titulo: cache local primeiro
    // (so guarda match aceito), senao busca no AniList e
    // pontua os candidatos. Sem match razoavel, null.
    private fun resolverMalId(context: Context, titulo: String): Int? {
        val chave = normalizar(titulo)
        if (chave.isEmpty()) return null
        val prefs = runCatching {
            context.getSharedPreferences(
                PREFS_CACHE,
                Context.MODE_PRIVATE,
            )
        }.getOrNull()
        val guardado = runCatching {
            prefs?.getInt(chave, 0) ?: 0
        }.getOrDefault(0)
        if (guardado > 0) return guardado
        val malId = buscarMalIdNoAniList(titulo) ?: return null
        runCatching {
            prefs?.edit()?.putInt(chave, malId)?.apply()
        }
        return malId
    }

    private fun buscarMalIdNoAniList(titulo: String): Int? {
        val consulta = "query (\$busca: String) { " +
            "Page(page: 1, perPage: 10) { " +
            "media(search: \$busca, type: ANIME, " +
            "sort: SEARCH_MATCH) { idMal " +
            "title { romaji english native } synonyms } } }"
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
        val texto = executar(requisicao) ?: return null
        val midias = runCatching {
            JSONObject(texto)
                .optJSONObject("data")
                ?.optJSONObject("Page")
                ?.optJSONArray("media")
        }.getOrNull() ?: return null
        val buscado = normalizar(titulo)
        var melhorId: Int? = null
        var melhorPontos = 0.0
        for (indice in 0 until midias.length()) {
            val midia = midias.optJSONObject(indice) ?: continue
            val malId = midia.optInt("idMal", 0)
            if (malId <= 0) continue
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
                pontuar(buscado, normalizar(nome))
            } ?: 0.0
            if (pontos > melhorPontos) {
                melhorPontos = pontos
                melhorId = malId
            }
        }
        // So aceita match razoavel: igualdade, contencao com
        // quase o mesmo tamanho ou palavras quase iguais.
        // Abaixo disso e outro anime (temporada/remake) e
        // pular pelo tempo dele seria pior que nao pular.
        return if (melhorPontos >= 78.0) melhorId else null
    }

    private fun buscarIntervalos(
        malId: Int,
        numeroEpisodio: Int,
        duracaoSeg: Double,
    ): List<IntervaloAniSkip> {
        val url = (URL_ANISKIP + "/" + malId + "/" + numeroEpisodio)
            .toHttpUrl()
            .newBuilder()
            .addQueryParameter("types[]", "op")
            .addQueryParameter("types[]", "ed")
            .addQueryParameter("types[]", "mixed-op")
            .addQueryParameter("types[]", "mixed-ed")
            .addQueryParameter(
                "episodeLength",
                String.format(Locale.US, "%.3f", duracaoSeg),
            )
            .build()
        val requisicao = Request.Builder()
            .url(url)
            .header("Accept", "application/json")
            .header("User-Agent", "INKVERSE (Android)")
            .get()
            .build()
        // 404 e o "sem dados" da AniSkip: lista vazia.
        val texto = executar(requisicao) ?: return emptyList()
        val raiz = runCatching { JSONObject(texto) }.getOrNull()
            ?: return emptyList()
        if (!raiz.optBoolean("found", false)) return emptyList()
        val resultados = raiz.optJSONArray("results")
            ?: return emptyList()
        val intervalos = mutableListOf<IntervaloAniSkip>()
        for (indice in 0 until resultados.length()) {
            val item = resultados.optJSONObject(indice) ?: continue
            val tipo = item.optString("skipType")
            val encerramento = when (tipo) {
                "op", "mixed-op" -> false
                "ed", "mixed-ed" -> true
                else -> continue
            }
            val intervalo = item.optJSONObject("interval") ?: continue
            val inicio = intervalo.optDouble("startTime", -1.0)
            val fim = intervalo.optDouble("endTime", -1.0)
            if (inicio.isNaN() || fim.isNaN()) continue
            // Validacao: dentro do episodio (com folga de 5s
            // no fim) e tamanho de abertura/encerramento.
            if (inicio < 0 || fim <= inicio) continue
            if (fim > duracaoSeg + 5) continue
            val tamanho = fim - inicio
            if (tamanho < 5 || tamanho > 600) continue
            intervalos.add(
                IntervaloAniSkip(
                    inicioSeg = inicio,
                    fimSeg = fim,
                    encerramento = encerramento,
                ),
            )
        }
        return intervalos.sortedBy { it.inicioSeg }
    }

    // Executa e devolve o corpo em texto, ou null em qualquer
    // falha (rede, tempo esgotado, erro HTTP, corpo vazio).
    private fun executar(requisicao: Request): String? {
        return runCatching {
            cliente.newCall(requisicao).execute().use { resposta ->
                if (!resposta.isSuccessful) return@use null
                resposta.body.string().takeIf { it.isNotBlank() }
            }
        }.getOrNull()
    }

    // Pontuacao do candidato contra o titulo buscado, os
    // dois ja normalizados. Igualdade vale 100; um contido
    // no outro vale conforme a semelhanca de tamanho (titulo
    // curto contido num bem maior e outro anime, tipo
    // "Naruto" dentro de "Naruto Shippuden"); palavras quase
    // iguais em outra ordem valem um pouco menos.
    private fun pontuar(buscado: String, candidato: String): Double {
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
            // Temporada/parte a mais ou a menos e outro
            // anime, mesmo com o resto do titulo igual.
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

    // Normaliza pra comparar e pra chave do cache: sem
    // acento/caixa/pontuacao, temporada/parte/cour viram um
    // token so ("2nd Season", "Temporada 2" e "Season 2"
    // viram "season2") e numero romano solto vira digito,
    // porque fonte e AniList escrevem isso de jeitos
    // diferentes pro mesmo anime.
    fun normalizar(titulo: String): String {
        val base = removerAcentos(titulo.lowercase())
            .replace(Regex("""[^a-z0-9]+"""), " ")
            .trim()
        if (base.isEmpty()) return ""
        val tokens = base.split(" ").mapNotNull { token ->
            when {
                token in setOf("the", "a", "an") -> null
                // Letra solta e resto de pontuacao ("'s").
                token.length == 1 && !token[0].isDigit() -> null
                token == "temporada" -> "season"
                token == "parte" -> "part"
                token in ROMANOS -> ROMANOS[token]
                token.matches(Regex("""\d+(st|nd|rd|th)""")) ->
                    token.dropLast(2)
                token.matches(Regex("""\d+a""")) -> token.dropLast(1)
                else -> token
            }
        }
        val juntos = mutableListOf<String>()
        var indice = 0
        while (indice < tokens.size) {
            val token = tokens[indice]
            val proximo = tokens.getOrNull(indice + 1)
            when {
                token in MARCADORES && proximo != null &&
                    proximo.all { it.isDigit() } -> {
                    juntos.add(token + proximo)
                    indice += 2
                }
                token.all { it.isDigit() } && proximo != null &&
                    proximo in MARCADORES -> {
                    juntos.add(proximo + token)
                    indice += 2
                }
                token == "final" && proximo == "season" -> {
                    juntos.add("finalseason")
                    indice += 2
                }
                token == "season" && proximo == "final" -> {
                    juntos.add("finalseason")
                    indice += 2
                }
                else -> {
                    juntos.add(token)
                    indice += 1
                }
            }
        }
        return juntos.joinToString(" ")
    }

    private val MARCADORES = setOf("season", "part", "cour")

    private val ROMANOS = mapOf(
        "ii" to "2",
        "iii" to "3",
        "iv" to "4",
        "vi" to "6",
        "vii" to "7",
        "viii" to "8",
        "ix" to "9",
        "x" to "10",
    )

    private fun removerAcentos(texto: String): String {
        val decomposto = Normalizer.normalize(
            texto,
            Normalizer.Form.NFD,
        )
        return decomposto.replace(Regex("""\p{Mn}+"""), "")
    }

    // Duracao arredondada pra guarda de busca unica do
    // player (episodio + numero + duracao).
    fun duracaoArredondada(duracaoSeg: Double): Int {
        return duracaoSeg.roundToInt()
    }
}
'''


def main():
    textos = {}
    erros = []
    aplicadas = 0
    ja = 0
    for arquivo, marcador, antigo, novo in EDICOES:
        if arquivo not in textos:
            caminho = RAIZ / arquivo
            if not caminho.exists():
                erros.append("arquivo nao encontrado: " + arquivo)
                textos[arquivo] = None
                continue
            textos[arquivo] = caminho.read_text(encoding="utf-8")
        texto = textos[arquivo]
        if texto is None:
            continue
        if marcador in texto:
            ja += 1
            continue
        if antigo not in texto:
            erros.append(
                "ancora nao encontrada em " + arquivo + ": " + marcador
            )
            continue
        textos[arquivo] = texto.replace(antigo, novo, 1)
        aplicadas += 1
    caminho_aniskip = RAIZ / ANISKIP
    aniskip_novo = False
    if caminho_aniskip.exists():
        atual = caminho_aniskip.read_text(encoding="utf-8")
        if (
            "auditoria 41" in atual
            and "object AniSkip" in atual
            and "fun duracaoArredondada" in atual
        ):
            if atual == CONTEUDO_ANISKIP:
                ja += 1
            else:
                # Mesmo pacote, conteudo diferente (execucao
                # interrompida/revisao): converge pro atual.
                aniskip_novo = True
        else:
            erros.append(
                "AniSkip.kt ja existe sem ser deste pacote; "
                "nada foi sobrescrito"
            )
    else:
        aniskip_novo = True
    if erros:
        print("Pacote 41 NAO aplicado, nada foi escrito:")
        for erro in erros:
            print(" - " + erro)
        return 1
    for arquivo, texto in textos.items():
        if texto is not None:
            (RAIZ / arquivo).write_text(texto, encoding="utf-8")
    if aniskip_novo:
        caminho_aniskip.write_text(CONTEUDO_ANISKIP, encoding="utf-8")
        aplicadas += 1
    print(
        "Pacote 41 aplicado: %d edicoes novas, %d ja estavam."
        % (aplicadas, ja)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
