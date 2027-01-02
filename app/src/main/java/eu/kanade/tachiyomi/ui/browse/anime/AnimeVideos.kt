package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import eu.kanade.tachiyomi.animesource.model.Hoster
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.animesource.model.SEpisode
import eu.kanade.tachiyomi.animesource.model.Video
import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.launch
import kotlinx.coroutines.supervisorScope
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull
import org.json.JSONArray
import org.json.JSONObject

// INKVERSE: resolucao de servidores/qualidades de um episodio,
// compartilhada entre detalhes, historico e o proximo episodio do
// player (auditoria 6), no padrao AniZen/Aniyomi. So dados das
// fontes dos repositorios que o usuario cadastrou: nenhum site
// especifico e nenhuma fonte embutida.

/** Video de um servidor, ja resolvido e com headers prontos. */
data class VideoEscolhivel(
    val servidor: String,
    val video: Video,
    val headers: Map<String, String>,
)

// INKVERSE pacote 306: resultado da busca de
// servidores com o motivo quando nao vem
// video. Antes o erro de cada servidor era
// engolido em silencio e tudo virava o mesmo
// "nenhum servidor devolveu video", sem dizer
// se a fonte nao listou servidor, se nenhum
// respondeu (timeout, Cloudflare, login), se
// respondeu sem video ou se listou servidor
// sem link tocavel. podeTentarDeNovo marca o
// caso em que a fonte respondeu rapido e
// vazia: ai vale uma nova tentativa automatica
// sem dobrar espera de erro/demora.
data class ResultadoBuscaVideos(
    val videos: List<VideoEscolhivel>,
    val motivoSemVideo: String?,
    val podeTentarDeNovo: Boolean,
)

// INKVERSE pacote 306: lista de servidores do
// episodio, com a fonte antiga pre-hoster
// caindo pros videos direto do episodio, igual
// era nas duas buscas.
private suspend fun hostersDoEpisodio306(
    carregada: FonteAnimeCarregada,
    anime: SAnime,
    episodio: SEpisode,
): List<Hoster> {
    val fonte = carregada.fonte
    return try {
        chamarFonte { fonte.getHosterList(anime, episodio) }
    } catch (e: IllegalStateException) {
        listOf(
            Hoster(
                hosterName = carregada.nome,
                videoList = chamarFonte {
                    fonte.getVideoList(episodio)
                },
            ),
        )
    }
}

// INKVERSE pacote 306: fecha o resultado so
// com video tocavel e, se nao sobrou nenhum,
// o motivo de verdade em portugues.
private fun fecharResultadoVideos306(
    hosters: List<Hoster>,
    resultados: List<Pair<List<VideoEscolhivel>, Throwable?>>,
): ResultadoBuscaVideos {
    val todos = resultados.flatMap { it.first }
    val tocaveis = todos.filter {
        urlTocavel(it.video.videoUrl)
    }
    if (tocaveis.isNotEmpty()) {
        return ResultadoBuscaVideos(tocaveis, null, false)
    }
    if (todos.isNotEmpty()) {
        return ResultadoBuscaVideos(
            emptyList(),
            "A fonte listou servidor, mas nenhum " +
                "devolveu um link de vídeo tocável " +
                "pra este episódio. Tente de novo, " +
                "abra na WebView ou procure em " +
                "outra fonte.",
            true,
        )
    }
    if (hosters.isEmpty()) {
        return ResultadoBuscaVideos(
            emptyList(),
            "A fonte não listou nenhum servidor " +
                "pra este episódio. Pode ser " +
                "episódio removido, travado por " +
                "conta ou pagamento na fonte, ou a " +
                "fonte mudou. Tente de novo, abra " +
                "na WebView ou procure em outra " +
                "fonte.",
            true,
        )
    }
    val erros = resultados.mapNotNull { it.second }
    if (erros.size == hosters.size && erros.isNotEmpty()) {
        return ResultadoBuscaVideos(
            emptyList(),
            "Nenhum servidor respondeu pra este " +
                "episódio.\n" +
                mensagemErroFonte(erros.first()),
            false,
        )
    }
    return ResultadoBuscaVideos(
        emptyList(),
        "A fonte respondeu, mas não devolveu " +
            "vídeo pra este episódio. Tente de " +
            "novo, abra na WebView ou procure em " +
            "outra fonte.",
        true,
    )
}

/**
 * Busca os servidores do episodio na fonte e resolve cada video
 * (resolveVideo quando a fonte pede), servidores em paralelo e
 * cada um com seu timeout e erro isolado: um servidor lento ou
 * quebrado nao trava os outros.
 */
suspend fun buscarVideosEpisodio(
    carregada: FonteAnimeCarregada,
    anime: SAnime,
    episodio: SEpisode,
): List<VideoEscolhivel> =
    buscarVideosEpisodioDetalhado(
        carregada,
        anime,
        episodio,
    ).videos

// INKVERSE pacote 306: mesma busca, devolvendo
// tambem o motivo quando nao vem video.
suspend fun buscarVideosEpisodioDetalhado(
    carregada: FonteAnimeCarregada,
    anime: SAnime,
    episodio: SEpisode,
): ResultadoBuscaVideos = withContext(Dispatchers.IO) {
    val hosters = hostersDoEpisodio306(
        carregada,
        anime,
        episodio,
    )
    val resultados = coroutineScope {
        hosters.map { hoster ->
            async { resolverVideosDoHoster291(carregada, hoster) }
        }.awaitAll()
    }
    fecharResultadoVideos306(hosters, resultados)
}

// INKVERSE pacote 291: resolve os videos de um
// servidor so, com prazo e erro isolados: um
// servidor lento ou quebrado nao trava os
// outros. Compartilhado entre a busca comum e
// a progressiva.
private suspend fun resolverVideosDoHoster291(
    carregada: FonteAnimeCarregada,
    hoster: Hoster,
): Pair<List<VideoEscolhivel>, Throwable?> {
    val fonte = carregada.fonte
    var erroHoster: Throwable? = null
    val doHoster = try {
        chamarFonte {
            hoster.videoList ?: fonte.getVideoList(hoster)
        }
    } catch (e: CancellationException) {
        throw e
    } catch (e: Throwable) {
        // INKVERSE pacote 306: o erro deste
        // servidor sobe junto pra folha poder
        // dizer o motivo, em vez de sumir.
        erroHoster = e
        emptyList()
    }
    // INKVERSE pacote 320: videos do mesmo
    // servidor resolvem em paralelo; um atras
    // do outro somava a demora de cada qualidade
    // antes do play comecar.
    val videos = coroutineScope {
        doHoster.map { video ->
            async {
                val resolvido = if (!video.initialized &&
                    fonte is AnimeHttpSource
                ) {
                    try {
                        chamarFonte {
                            fonte.resolveVideo(video)
                        } ?: video
                    } catch (e: CancellationException) {
                        throw e
                    } catch (e: Throwable) {
                        video
                    }
                } else {
                    video
                }
                val headers = mutableMapOf<String, String>()
                val brutos = resolvido.headers
                    ?: (fonte as? AnimeHttpSource)?.headers
                brutos?.forEach { (nome, valor) ->
                    if (nome !in headers) {
                        headers[nome] = valor
                    }
                }
                VideoEscolhivel(
                    servidor = hoster.hosterName
                        .takeIf {
                            it.isNotBlank() &&
                                it != "no_hoster_list"
                        } ?: carregada.nome,
                    video = resolvido,
                    headers = headers,
                )
            }
        }.awaitAll()
    }
    return videos to erroHoster
}

// INKVERSE pacote 291: servidores chegando aos
// poucos (carregamento progressivo do Kiroku,
// codigo proprio): cada servidor entra na
// lista assim que responde, do mais rapido pro
// mais lento, e aoChegar recebe a lista parcial
// a cada chegada. A lista final devolvida e a
// mesma da busca comum; quem chama decide se
// espera tudo (toque direto na maior qualidade,
// pacote 259) ou ja mostra o que chegou (folha
// de baixar/manual).
suspend fun buscarVideosEpisodioProgressivo(
    carregada: FonteAnimeCarregada,
    anime: SAnime,
    episodio: SEpisode,
    aoChegar: (List<VideoEscolhivel>) -> Unit,
): List<VideoEscolhivel> =
    buscarVideosEpisodioProgressivoDetalhado(
        carregada,
        anime,
        episodio,
        aoChegar,
    ).videos

// INKVERSE pacote 306: progressiva devolvendo
// tambem o motivo quando nao vem video, e
// parcial so com video tocavel.
suspend fun buscarVideosEpisodioProgressivoDetalhado(
    carregada: FonteAnimeCarregada,
    anime: SAnime,
    episodio: SEpisode,
    aoChegar: (List<VideoEscolhivel>) -> Unit,
): ResultadoBuscaVideos = withContext(Dispatchers.IO) {
    val hosters = hostersDoEpisodio306(
        carregada,
        anime,
        episodio,
    )
    coroutineScope {
        val chegadas =
            Channel<Pair<List<VideoEscolhivel>, Throwable?>>(
                hosters.size,
            )
        hosters.forEach { hoster ->
            launch {
                chegadas.send(
                    resolverVideosDoHoster291(carregada, hoster),
                )
            }
        }
        val resultados =
            mutableListOf<Pair<List<VideoEscolhivel>, Throwable?>>()
        repeat(hosters.size) {
            resultados += chegadas.receive()
            val parciais = resultados
                .flatMap { it.first }
                .filter { urlTocavel(it.video.videoUrl) }
            if (parciais.isNotEmpty()) {
                aoChegar(parciais)
            }
        }
        fecharResultadoVideos306(hosters, resultados)
    }
}

// INKVERSE (auditoria 52): o Video da fonte traz mais do
// que link e legenda, e o player ignorava: audio externo
// separado (audioTracks, fonte que manda o som em outro
// arquivo tocava sem som), opcoes do MPV da propria fonte
// (mpvArgs) e tempos de abertura/encerramento
// (timestamps). Aqui viram JSON no mesmo formato das
// legendas, pra ir no Intent e na troca de episodio.
fun audiosDoVideoJson(video: Video): String {
    val lista = JSONArray()
    runCatching { video.audioTracks }.getOrDefault(emptyList())
        .forEach { audio ->
            if (audio.url.isNotBlank()) {
                lista.put(
                    JSONObject().put("url", audio.url)
                        .put("lang", audio.lang),
                )
            }
        }
    return lista.toString()
}

fun mpvArgsDoVideoJson(video: Video): String {
    val lista = JSONArray()
    runCatching { video.mpvArgs }.getOrDefault(emptyList())
        .forEach { (chave, valor) ->
            if (chave.isNotBlank()) {
                lista.put(
                    JSONObject().put("chave", chave)
                        .put("valor", valor),
                )
            }
        }
    return lista.toString()
}

fun timestampsDoVideoJson(video: Video): String {
    val lista = JSONArray()
    runCatching { video.timestamps }.getOrDefault(emptyList())
        .forEach { tempo ->
            lista.put(
                JSONObject().put("inicio", tempo.start)
                    .put("fim", tempo.end)
                    .put("tipo", tempo.type.name),
            )
        }
    return lista.toString()
}

/** Qualidade em p (720, 1080...) do video, se a fonte informar. */
fun qualidadeDoVideo(video: Video): Int? {
    video.resolution?.takeIf { it > 0 }?.let { return it }
    return Regex("""(\d{3,4})\s*p""", RegexOption.IGNORE_CASE)
        .find(video.videoTitle)
        ?.groupValues
        ?.getOrNull(1)
        ?.toIntOrNull()
}

/** URL que o player consegue tentar tocar (torrent incluso). */
fun urlTocavel(url: String): Boolean {
    val limpa = url.trim()
    return limpa.isNotBlank() && limpa != "null"
}

/** Video de torrent (magnet ou arquivo .torrent). */
fun usaTorrent(escolhivel: VideoEscolhivel): Boolean {
    val url = escolhivel.video.videoUrl.trim()
    return url.startsWith("magnet:", ignoreCase = true) ||
        url.substringBefore("?").endsWith(".torrent", ignoreCase = true)
}

private fun usaServidorLocal(escolhivel: VideoEscolhivel): Boolean {
    val url = escolhivel.video.videoUrl
    return url.contains("localhost:1") || url.contains("127.0.0.1:1")
}

/**
 * Escolha automatica ao trocar de episodio: mesmo servidor de
 * antes primeiro, depois a qualidade mais proxima da escolhida,
 * depois o recomendado da fonte. Com evitarLocal, video de
 * servidor local da fonte so entra se nao houver outro.
 */
// INKVERSE (auditoria 54): qualidade preferida guardada
// na tela de configuracoes da fonte (engrenagem). Zero ou
// ausente = automatica, sem preferencia da fonte.
fun qualidadePreferidaDaFonte(context: Context, pacote: String?): Int? {
    if (pacote.isNullOrBlank()) return null
    return context
        .getSharedPreferences("inkverse_anime", Context.MODE_PRIVATE)
        .getInt("qualidade_fonte_" + pacote, 0)
        .takeIf { it > 0 }
}

// INKVERSE pacote 298: servidor preferido desta
// fonte (engrenagem), igual aos prints de outro
// app que ele mandou. Ausente = automatico, maior
// qualidade primeiro como ele escolheu no 259.
fun servidorPreferidoDaFonte(
    context: Context,
    pacote: String?,
): String? {
    if (pacote.isNullOrBlank()) return null
    return context
        .getSharedPreferences("inkverse_anime", Context.MODE_PRIVATE)
        .getString("servidor_fonte_" + pacote, null)
        ?.takeIf { it.isNotBlank() }
}

// INKVERSE pacote 298: servidores que esta fonte
// ja mostrou num episodio, pra lista da
// engrenagem nao inventar nome nenhum.
fun servidoresConhecidosDaFonte(
    context: Context,
    pacote: String?,
): List<String> {
    if (pacote.isNullOrBlank()) return emptyList()
    return context
        .getSharedPreferences("inkverse_anime", Context.MODE_PRIVATE)
        .getStringSet("servidores_fonte_" + pacote, emptySet())
        .orEmpty()
        .sorted()
}

fun registrarServidoresDaFonte(
    context: Context,
    pacote: String?,
    videos: List<VideoEscolhivel>,
) {
    if (pacote.isNullOrBlank() || videos.isEmpty()) return
    val prefs = context.getSharedPreferences(
        "inkverse_anime",
        Context.MODE_PRIVATE,
    )
    val chave = "servidores_fonte_" + pacote
    val conhecidos = prefs.getStringSet(chave, emptySet())
        .orEmpty()
    val novos = (conhecidos + videos.map { it.servidor })
        .filter { it.isNotBlank() }
        .distinct()
        .sorted()
        .take(30)
    if (novos.toSet() != conhecidos) {
        prefs.edit().putStringSet(chave, novos.toSet()).apply()
    }
}

// INKVERSE pacote 298: ordem do toque direto.
// Sem preferencia na fonte, maior qualidade
// primeiro (259). Com servidor e/ou qualidade
// preferidos, a escolha dele entra primeiro e o
// resto segue na maior qualidade, pra folha HQ
// e pra queda quando o preferido falha.
fun ordenarVideosPreferenciaFonte(
    videos: List<VideoEscolhivel>,
    servidorPreferido: String?,
    qualidadePreferida: Int?,
): List<VideoEscolhivel> {
    val ordenados = ordenarVideosMaiorQualidade(videos)
    if (servidorPreferido == null &&
        qualidadePreferida == null
    ) {
        return ordenados
    }
    val escolhido = escolherVideoAutomatico(
        videos = ordenados,
        servidorPreferido = servidorPreferido,
        qualidadePreferida = qualidadePreferida,
    ) ?: return ordenados
    return listOf(escolhido) +
        ordenados.filter { it !== escolhido }
}

// INKVERSE pacote 164 (item 46 do PDF): qualidade
// automatica pela internet. Desligada (padrao),
// vale o de sempre: escolha manual/lembrada, senao
// a qualidade preferida padrao. Ligada, a escolha
// manual dele continua mandando por cima; sem
// escolha manual, Wi-Fi sem custo pega a maior
// qualidade disponivel (null) e rede medida
// (dados moveis ou Wi-Fi cobrado, mesma leitura
// do contador do pacote 162) pega a mais perto
// de 480p, a economica. Vale ao abrir pela
// resolucao automatica e ao trocar de episodio;
// nunca troca no meio do episodio sozinho.
fun qualidadeEfetivaPelaInternet(
    context: Context,
    qualidadeManual: Int?,
    qualidadePadrao: Int? = null,
): Int? {
    val automatica = context.getSharedPreferences(
        "inkverse_player",
        Context.MODE_PRIVATE,
    ).getBoolean("qualidade_automatica_internet", false)
    if (!automatica) {
        return qualidadeManual ?: qualidadePadrao
    }
    if (qualidadeManual != null) return qualidadeManual
    return if (ContadorDadosMoveis.redeMedidaAgora(context)) {
        480
    } else {
        null
    }
}

fun escolherVideoAutomatico(
    videos: List<VideoEscolhivel>,
    servidorPreferido: String?,
    qualidadePreferida: Int?,
    evitarLocal: Boolean = false,
): VideoEscolhivel? {
    val tocaveis: List<VideoEscolhivel> =
        videos.filter { urlTocavel(it.video.videoUrl) }
    return tocaveis.sortedWith(
        compareByDescending<VideoEscolhivel> {
            servidorPreferido != null &&
                it.servidor.equals(servidorPreferido, ignoreCase = true)
        }.thenBy {
            if (evitarLocal && usaServidorLocal(it)) 1 else 0
        }.thenBy {
            if (usaTorrent(it)) 1 else 0
        }.thenBy {
            val qualidade = qualidadeDoVideo(it.video)
            when {
                qualidadePreferida == null -> 0
                qualidade == null -> 10_000
                else -> kotlin.math.abs(qualidade - qualidadePreferida)
            }
        }.thenByDescending {
            it.video.preferred
        }.thenByDescending {
            qualidadeDoVideo(it.video) ?: 0
        },
    ).firstOrNull()
}

// INKVERSE pacote 259: maior qualidade primeiro
// (resolucao, depois bitrate, depois o recomendado
// da fonte; torrent por ultimo no empate). E a ordem
// do toque direto nos detalhes, da folha HQ do
// player e da queda pra proxima quando uma falha.
fun ordenarVideosMaiorQualidade(
    videos: List<VideoEscolhivel>,
): List<VideoEscolhivel> {
    return videos
        .filter { urlTocavel(it.video.videoUrl) }
        .sortedWith(
            compareByDescending<VideoEscolhivel> {
                qualidadeDoVideo(it.video) ?: -1
            }.thenByDescending {
                it.video.bitrate ?: -1
            }.thenByDescending {
                it.video.preferred
            }.thenBy {
                if (usaTorrent(it)) 1 else 0
            },
        )
}

// INKVERSE pacote 320: busca rapida do toque
// direto, mirando o play em ate uns 10s. Antes
// ele esperava todos os servidores responderem
// (cada chamada com prazo de 90s) e um servidor
// lento segurava o comeco por dezenas de
// segundos, mesmo com servidor rapido ja
// respondido. Agora: chegou o que ele prefere
// (suficiente), entra na hora; chegou outro
// video tocavel, espera ate 2,5s a mais por um
// melhor, com teto de 8s desde o comeco da
// busca, e entra no melhor que respondeu,
// cancelando o resto. Sem nenhum tocavel ainda,
// continua esperando: ai a demora e da fonte e
// da internet, nao ha video pra tocar. As
// alternativas que responderam vao junto pra
// folha HQ e pra queda, como antes.
suspend fun buscarVideosEpisodioRapidoDetalhado(
    carregada: FonteAnimeCarregada,
    anime: SAnime,
    episodio: SEpisode,
    aoChegar: (List<VideoEscolhivel>) -> Unit,
    suficiente: (List<VideoEscolhivel>) -> Boolean,
): ResultadoBuscaVideos = withContext(Dispatchers.IO) {
    val hosters = hostersDoEpisodio306(
        carregada,
        anime,
        episodio,
    )
    if (hosters.isEmpty()) {
        return@withContext fecharResultadoVideos306(
            hosters,
            emptyList(),
        )
    }
    supervisorScope {
        val chegadas =
            Channel<Pair<List<VideoEscolhivel>, Throwable?>>(
                hosters.size,
            )
        val tarefas = hosters.map { hoster ->
            launch {
                chegadas.send(
                    resolverVideosDoHoster291(carregada, hoster),
                )
            }
        }
        val resultados =
            mutableListOf<Pair<List<VideoEscolhivel>, Throwable?>>()
        val inicioMs = System.currentTimeMillis()
        var primeiroTocavelMs: Long? = null
        try {
            while (resultados.size < hosters.size) {
                val tocaveis = resultados
                    .flatMap { it.first }
                    .filter { urlTocavel(it.video.videoUrl) }
                if (tocaveis.isEmpty()) {
                    resultados += chegadas.receive()
                } else {
                    if (suficiente(tocaveis)) break
                    val agoraMs = System.currentTimeMillis()
                    val limiteMs = minOf(
                        inicioMs + 8_000,
                        (primeiroTocavelMs ?: agoraMs) + 2_500,
                    )
                    val esperaMs = limiteMs - agoraMs
                    if (esperaMs <= 0) break
                    val chegada = withTimeoutOrNull(esperaMs) {
                        chegadas.receive()
                    } ?: break
                    resultados += chegada
                }
                val parciais = resultados
                    .flatMap { it.first }
                    .filter { urlTocavel(it.video.videoUrl) }
                if (parciais.isNotEmpty()) {
                    if (primeiroTocavelMs == null) {
                        primeiroTocavelMs =
                            System.currentTimeMillis()
                    }
                    aoChegar(parciais)
                }
            }
        } finally {
            tarefas.forEach { it.cancel() }
        }
        fecharResultadoVideos306(hosters, resultados)
    }
}

/**
 * Lista completa de servidores/qualidades do episodio
 * em exibicao, maior qualidade primeiro. Pro botao HQ
 * do player e pra queda automatica quando o servidor
 * atual falha; vazio se a fonte nao estiver instalada
 * ou nenhum servidor devolver video tocavel.
 */
suspend fun listarVideosEpisodioAtual(
    context: Context,
    fonteId: Long,
    animeUrl: String,
    animeTitulo: String,
    episodio: EpisodioSalvo,
): List<VideoEscolhivel> {
    if (AnimeFontes.fonte(fonteId) == null) {
        AnimeFontes.carregar(context)
    }
    val carregada = AnimeFontes.fonte(fonteId) ?: return emptyList()
    val anime = SAnime.create().apply {
        url = animeUrl
        title = animeTitulo
    }
    val episodioFonte = SEpisode.create().apply {
        url = episodio.url
        name = episodio.nome
        episode_number = episodio.numero.toFloat()
    }
    return ordenarVideosMaiorQualidade(
        buscarVideosEpisodio(carregada, anime, episodioFonte),
    )
}

/**
 * Resolve o episodio vizinho pro player: carrega a fonte se
 * precisar, busca os servidores e escolhe lembrando servidor e
 * qualidade. Devolve null se nenhum servidor devolver video
 * tocavel; erro da fonte sobe pra quem chamou mostrar em PT.
 */
suspend fun resolverEpisodioVizinho(
    context: Context,
    fonteId: Long,
    animeUrl: String,
    animeTitulo: String,
    episodio: EpisodioSalvo,
    servidorPreferido: String?,
    qualidadePreferida: Int?,
): VideoEscolhivel? {
    if (AnimeFontes.fonte(fonteId) == null) {
        AnimeFontes.carregar(context)
    }
    val carregada = AnimeFontes.fonte(fonteId) ?: return null
    val anime = SAnime.create().apply {
        url = animeUrl
        title = animeTitulo
    }
    val episodioFonte = SEpisode.create().apply {
        url = episodio.url
        name = episodio.nome
        episode_number = episodio.numero.toFloat()
    }
    val videos = buscarVideosEpisodio(carregada, anime, episodioFonte)
    return escolherVideoAutomatico(
        videos = videos,
        servidorPreferido = servidorPreferido,
        qualidadePreferida = qualidadePreferida,
    )
}
