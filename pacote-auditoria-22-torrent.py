#!/usr/bin/env python3
"""INKVERSE auditoria 22: torrent tocando no player (streaming).

Print do Jefferson (2026-12-27 23:50): item torrent com erro
"DeadTorrentException" nos detalhes. Causa: TorrentUtils era um
stub que sempre lancava DeadTorrentException, e o player recusava
magnet/.torrent.

Igual ao AniZen/Aniyomi (Apache 2.0, adaptado com credito): motor
TorrServer embutido (com.github.Diegopyl1209:torrentserver-aniyomi,
a mesma dependencia do AniZen; AAR conferido: libgojni.so nas 4
ABIs, regras keep de consumidor go.**/torrServer.** no proprio
AAR). O motor sobe sob demanda em 127.0.0.1:8090, baixa os
pedacos do torrent e serve o arquivo por HTTP local pro MPV,
sem baixar o arquivo inteiro antes de tocar. TorrentUtils passa
a resolver de verdade (a extensao lista os arquivos), o player
aceita magnet (com index= de arquivo) e link .torrent, escolhe o
maior arquivo de video quando nao ha indice, mostra o estado em
portugues e remove o torrent ao sair. Torrent morto vira
mensagem clara, sem detalhe tecnico cru.

Depende do pacote 21 (estado "preparando" no player). Idempotente
e de estado parcialmente aplicado. Nao desfaz player Netflix,
servidor local, proximo episodio nem historico.
"""

from pathlib import Path
import sys

BASE = "app/src/main/java/eu/kanade/tachiyomi"
PLAYER = Path(BASE + "/ui/player/PlayerActivity.kt")
DETALHES = Path(BASE + "/ui/browse/anime/AnimeDetailsScreen.kt")
VIDEOS = Path(BASE + "/ui/browse/anime/AnimeVideos.kt")
LOADER = Path(BASE + "/ui/browse/anime/AnimeExtensionLoader.kt")
CATALOGO = Path("gradle/libs.versions.toml")
CORE_BUILD = Path("core/common/build.gradle.kts")
PROGUARD = Path("app/proguard-rules.pro")
README = Path("README.md")
TORRENT_UTILS = Path(
    "source-api/src/main/kotlin/eu/kanade/tachiyomi/"
    "torrentutils/TorrentUtils.kt"
)
API_TORRENT = Path(
    "core/common/src/main/kotlin/eu/kanade/tachiyomi/"
    "torrentServer/TorrentServerApi.kt"
)


def aplicar(texto, antigo, novo, marcador, rotulo, remocao=False):
    if remocao:
        if antigo not in texto:
            print(f"  ja removido: {rotulo}")
            return texto
    elif marcador in texto:
        print(f"  ja aplicado: {rotulo}")
        return texto
    if antigo not in texto:
        print(f"ERRO: trecho nao encontrado: {rotulo}")
        sys.exit(1)
    print(f"  aplicando: {rotulo}")
    return texto.replace(antigo, novo, 1)


API_KOTLIN = '''// Adaptado do AniZen (https://github.com/salmanbappi/AniZen),
// Apache 2.0. Motor TorrServer embutido, igual ao AniZen/Aniyomi:
// baixa os pedacos do torrent e serve o arquivo por HTTP local
// pro player, sem baixar o arquivo inteiro antes de tocar.
package eu.kanade.tachiyomi.torrentServer

import android.content.Context
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.MultipartBody
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import java.io.File
import java.net.URLEncoder
import java.util.concurrent.TimeUnit

@Serializable
data class ArquivoTorrent(
    val id: Int? = null,
    val path: String = "",
    val length: Long = 0,
)

@Serializable
data class TorrentResposta(
    val title: String = "",
    val hash: String? = null,
    @SerialName("torrent_size")
    val torrentSize: Long? = null,
    @SerialName("file_stats")
    val fileStats: List<ArquivoTorrent>? = null,
    val trackers: List<String>? = null,
)

@Serializable
private data class PedidoTorrent(
    val action: String,
    val hash: String = "",
    val link: String = "",
    val title: String = "",
    val poster: String = "",
    val data: String = "",
    @SerialName("save_to_db")
    val saveToDb: Boolean = false,
)

/** Link de stream pronto pro MPV, com o hash pra limpar ao sair. */
data class StreamTorrent(
    val url: String,
    val hash: String,
    val nomeArquivo: String,
)

object TorrentServerApi {
    const val HOST_URL = "http://127.0.0.1:8090"

    private val json = Json { ignoreUnknownKeys = true }

    // Echo precisa falhar rapido (polling de subida do motor).
    private val clienteRapido = OkHttpClient.Builder()
        .connectTimeout(2, TimeUnit.SECONDS)
        .readTimeout(2, TimeUnit.SECONDS)
        .callTimeout(3, TimeUnit.SECONDS)
        .build()

    // Metadados do torrent podem levar minutos pra chegar da
    // rede de peers; timeout curto abortaria antes da hora.
    private val clienteLongo = OkHttpClient.Builder()
        .connectTimeout(30, TimeUnit.SECONDS)
        .readTimeout(5, TimeUnit.MINUTES)
        .callTimeout(6, TimeUnit.MINUTES)
        .build()

    @Volatile
    private var contextoApp: Context? = null

    /** O app registra o contexto pra o motor saber onde guardar. */
    fun registrarContexto(context: Context) {
        contextoApp = context.applicationContext
    }

    private fun echo(): String {
        return try {
            val pedido = Request.Builder().url("$HOST_URL/echo").build()
            clienteRapido.newCall(pedido).execute().use { resposta ->
                if (resposta.isSuccessful) {
                    resposta.body?.string().orEmpty()
                } else {
                    ""
                }
            }
        } catch (e: Exception) {
            ""
        }
    }

    /**
     * Sobe o motor TorrServer se ainda nao estiver no ar e espera
     * ele responder. Devolve false se nao conseguir (sem contexto
     * registrado ou biblioteca nativa indisponivel).
     */
    @Synchronized
    fun garantirMotor(): Boolean {
        if (echo().isNotBlank()) return true
        val contexto = contextoApp ?: return false
        val pasta = File(contexto.filesDir, "torrserver")
        runCatching { pasta.mkdirs() }
        val fio = Thread {
            runCatching {
                torrServer.TorrServer.startTorrentServer(pasta.absolutePath)
            }
        }
        fio.isDaemon = true
        fio.start()
        repeat(150) {
            if (echo().isNotBlank()) {
                runCatching {
                    torrServer.TorrServer.addTrackers(TRACKERS_PADRAO)
                }
                return true
            }
            Thread.sleep(100)
        }
        return echo().isNotBlank()
    }

    private fun postTorrents(pedido: PedidoTorrent): String {
        val corpo = json.encodeToString(PedidoTorrent.serializer(), pedido)
            .toRequestBody("application/json".toMediaType())
        val requisicao = Request.Builder()
            .url("$HOST_URL/torrents")
            .post(corpo)
            .build()
        return clienteLongo.newCall(requisicao).execute().use { resposta ->
            val texto = resposta.body?.string().orEmpty()
            if (!resposta.isSuccessful || texto.isBlank()) {
                throw IllegalStateException("torrent sem resposta")
            }
            texto
        }
    }

    private fun decodificar(texto: String): TorrentResposta {
        return json.decodeFromString(TorrentResposta.serializer(), texto)
    }

    /**
     * Adiciona o torrent (magnet ou link .torrent) e espera os
     * metadados com a lista de arquivos. Lanca excecao se o
     * torrent estiver morto ou sem peers.
     */
    fun obterTorrent(link: String, titulo: String): TorrentResposta {
        if (!garantirMotor()) {
            throw IllegalStateException("motor de torrent indisponivel")
        }
        val limpo = link.trim()
        var torrent = if (
            limpo.startsWith("http", ignoreCase = true) &&
            limpo.substringBefore("?").endsWith(".torrent", ignoreCase = true)
        ) {
            val pedido = Request.Builder().url(limpo).build()
            val bytes = clienteLongo.newCall(pedido).execute().use { resposta ->
                if (!resposta.isSuccessful) {
                    throw IllegalStateException("arquivo torrent nao baixou")
                }
                resposta.body?.bytes()
                    ?: throw IllegalStateException("arquivo torrent vazio")
            }
            enviarTorrent(bytes, titulo)
        } else {
            decodificar(
                postTorrents(
                    PedidoTorrent(action = "add", link = limpo, title = titulo),
                ),
            )
        }
        val hash = torrent.hash
        if (hash.isNullOrBlank()) {
            throw IllegalStateException("torrent sem hash")
        }
        // Metadados podem demorar: espera a lista de arquivos.
        var tentativas = 0
        while (torrent.fileStats.isNullOrEmpty() && tentativas < 40) {
            Thread.sleep(3000)
            tentativas++
            torrent = runCatching {
                decodificar(
                    postTorrents(PedidoTorrent(action = "get", hash = hash)),
                )
            }.getOrDefault(torrent)
        }
        if (torrent.fileStats.isNullOrEmpty()) {
            throw IllegalStateException("torrent sem arquivos")
        }
        return torrent
    }

    private fun enviarTorrent(bytes: ByteArray, titulo: String): TorrentResposta {
        val corpo = MultipartBody.Builder()
            .setType(MultipartBody.FORM)
            .addFormDataPart("title", titulo)
            .addFormDataPart("poster", "")
            .addFormDataPart("data", "")
            .addFormDataPart("save", "false")
            .addFormDataPart(
                "file1",
                "filename",
                bytes.toRequestBody("application/x-bittorrent".toMediaType()),
            )
            .build()
        val requisicao = Request.Builder()
            .url("$HOST_URL/torrent/upload")
            .post(corpo)
            .build()
        val texto = clienteLongo.newCall(requisicao).execute().use { resposta ->
            val corpoResposta = resposta.body?.string().orEmpty()
            if (!resposta.isSuccessful || corpoResposta.isBlank()) {
                throw IllegalStateException("torrent sem resposta")
            }
            corpoResposta
        }
        return decodificar(texto)
    }

    /**
     * Prepara o stream: adiciona o torrent, escolhe o arquivo
     * (index= do magnet, senao o maior arquivo de video) e
     * devolve o link HTTP local que o MPV toca em streaming.
     */
    fun prepararStream(link: String, titulo: String): StreamTorrent {
        val torrent = obterTorrent(link, titulo)
        val hash = torrent.hash.orEmpty()
        val arquivos = torrent.fileStats.orEmpty()
        val indicePedido = Regex("[?&]index=(\\\\d+)")
            .find(link)
            ?.groupValues
            ?.getOrNull(1)
            ?.toIntOrNull()
        val extensoesVideo = listOf(
            ".mkv", ".mp4", ".avi", ".webm", ".mov", ".m4v", ".ts",
        )
        val escolhido = arquivos.firstOrNull { it.id == indicePedido }
            ?: arquivos
                .filter { arquivo ->
                    extensoesVideo.any { extensao ->
                        arquivo.path.endsWith(extensao, ignoreCase = true)
                    }
                }
                .maxByOrNull { it.length }
            ?: arquivos.maxByOrNull { it.length }
            ?: throw IllegalStateException("torrent sem arquivos")
        val indice = escolhido.id ?: arquivos.indexOf(escolhido)
        val nome = File(escolhido.path).name.ifBlank { torrent.title }
        val nomeCodificado = URLEncoder.encode(nome, "UTF-8")
            .replace("+", "%20")
        return StreamTorrent(
            url = "$HOST_URL/stream/$nomeCodificado" +
                "?link=$hash&index=$indice&play",
            hash = hash,
            nomeArquivo = nome,
        )
    }

    /** Remove o torrent do motor ao sair do player. */
    fun removerTorrent(hash: String) {
        if (hash.isBlank()) return
        runCatching {
            postTorrents(PedidoTorrent(action = "rem", hash = hash))
        }
    }

    // Trackers publicos padrao, os mesmos do AniZen.
    private val TRACKERS_PADRAO = listOf(
        "http://nyaa.tracker.wf:7777/announce",
        "http://anidex.moe:6969/announce",
        "udp://tracker.uw0.xyz:6969/announce",
        "http://t.nyaatracker.com:80/announce",
        "udp://exodus.desync.com:6969/announce",
        "udp://explodie.org:6969/announce",
        "udp://open.stealth.si:80/announce",
        "udp://opentracker.i2p.rocks:6969/announce",
        "udp://tracker.cyberia.is:6969/announce",
        "udp://tracker.dler.org:6969/announce",
        "udp://tracker.internetwarriors.net:1337",
        "udp://tracker.openbittorrent.com:6969/announce",
        "udp://tracker.opentrackr.org:1337/announce",
        "udp://tracker.torrent.eu.org:451/announce",
    ).joinToString(",\\n")
}
'''

TORRENT_UTILS_KOTLIN = '''// Adaptado do AniZen (https://github.com/salmanbappi/AniZen),
// Apache 2.0.
package eu.kanade.tachiyomi.torrentutils

import eu.kanade.tachiyomi.torrentServer.TorrentServerApi
import eu.kanade.tachiyomi.torrentutils.model.DeadTorrentException
import eu.kanade.tachiyomi.torrentutils.model.TorrentFile
import eu.kanade.tachiyomi.torrentutils.model.TorrentInfo

/**
 * INKVERSE (auditoria 22): resolve torrent de verdade pelo motor
 * TorrServer embutido, igual ao AniZen. A extensao lista os
 * arquivos e devolve magnet com index=, que o player toca em
 * streaming. Torrent morto ou sem peers vira DeadTorrentException,
 * que a tela traduz pra portugues simples.
 */
object TorrentUtils {
    fun getTorrentInfo(
        url: String,
        title: String,
    ): TorrentInfo {
        return try {
            val torrent = TorrentServerApi.obterTorrent(url, title)
            TorrentInfo(
                torrent.title,
                torrent.fileStats.orEmpty().map { arquivo ->
                    TorrentFile(
                        arquivo.path,
                        arquivo.id ?: 0,
                        arquivo.length,
                        torrent.hash.orEmpty(),
                        torrent.trackers ?: emptyList(),
                    )
                },
                torrent.hash.orEmpty(),
                torrent.torrentSize ?: 0L,
                torrent.trackers ?: emptyList(),
            )
        } catch (e: Exception) {
            throw DeadTorrentException()
        }
    }
}
'''


def dependencia_e_motor() -> None:
    texto = CATALOGO.read_text(encoding="utf-8")
    texto = aplicar(
        texto,
        'ffmpeg-kit = { module = "io.github.animiruorg:ffmpeg-kit-next", version = "1.0.0" }\n',
        'ffmpeg-kit = { module = "io.github.animiruorg:ffmpeg-kit-next", version = "1.0.0" }\n'
        "# INKVERSE: motor TorrServer embutido pra tocar torrent em\n"
        "# streaming, a mesma dependencia do AniZen/Aniyomi\n"
        'torrentserver = { module = "com.github.Diegopyl1209:torrentserver-aniyomi", version = "c18f58e51b" }\n',
        "torrentserver-aniyomi",
        "catalogo: dependencia torrentserver",
    )
    CATALOGO.write_text(texto, encoding="utf-8")

    texto = CORE_BUILD.read_text(encoding="utf-8")
    texto = aplicar(
        texto,
        "    implementation(libs.metro.runtime)\n",
        "    implementation(libs.metro.runtime)\n\n"
        "    // INKVERSE (auditoria 22): motor TorrServer (torrent)\n"
        "    implementation(libs.torrentserver)\n",
        "libs.torrentserver",
        "core/common: dependencia torrentserver",
    )
    CORE_BUILD.write_text(texto, encoding="utf-8")

    if API_TORRENT.exists() and "prepararStream" in API_TORRENT.read_text(
        encoding="utf-8"
    ):
        print("  ja aplicado: TorrentServerApi.kt")
    else:
        API_TORRENT.parent.mkdir(parents=True, exist_ok=True)
        API_TORRENT.write_text(API_KOTLIN, encoding="utf-8")
        print("  aplicando: TorrentServerApi.kt (motor + API)")

    atual = TORRENT_UTILS.read_text(encoding="utf-8")
    if "obterTorrent" in atual:
        print("  ja aplicado: TorrentUtils real")
    else:
        TORRENT_UTILS.write_text(TORRENT_UTILS_KOTLIN, encoding="utf-8")
        print("  aplicando: TorrentUtils real (sem stub)")

    texto = PROGUARD.read_text(encoding="utf-8")
    if "torrServer" not in texto:
        texto = texto.rstrip() + """

# INKVERSE (auditoria 22): motor TorrServer (Go/JNI). O AAR ja
# traz estas regras de consumidor; ficam explicitas aqui tambem
# pra release nao renomear o que o codigo nativo chama pelo nome.
-keep class go.** { *; }
-keep class torrServer.** { *; }
"""
        PROGUARD.write_text(texto, encoding="utf-8")
        print("  aplicando: proguard keep TorrServer")
    else:
        print("  ja aplicado: proguard keep TorrServer")

    texto = README.read_text(encoding="utf-8")
    texto = aplicar(
        texto,
        "o mesmo motor do AniZen/Aniyomi. Distribuído sob a",
        "o mesmo motor do AniZen/Aniyomi. Torrent toca em streaming "
        "pelo motor [TorrServer](https://github.com/YouROK/TorrServer) "
        "embutido via "
        "[torrentserver-aniyomi](https://github.com/Diegopyl1209/torrentserver-aniyomi), "
        "igual ao AniZen/Aniyomi. Distribuído sob a",
        "torrentserver-aniyomi",
        "README: credito do motor de torrent",
    )
    README.write_text(texto, encoding="utf-8")


def registrar_contexto() -> None:
    texto = LOADER.read_text(encoding="utf-8")
    texto = aplicar(
        texto,
        "import eu.kanade.tachiyomi.animesource.model.SEpisode\n",
        "import eu.kanade.tachiyomi.animesource.model.SEpisode\n"
        "import eu.kanade.tachiyomi.torrentServer.TorrentServerApi\n"
        "import eu.kanade.tachiyomi.torrentutils.model.DeadTorrentException\n",
        "import eu.kanade.tachiyomi.torrentServer.TorrentServerApi",
        "loader: imports do torrent",
    )
    texto = aplicar(
        texto,
        "    suspend fun carregar(context: Context, forcar: Boolean = false) {\n"
        "        mutex.withLock {\n",
        "    suspend fun carregar(context: Context, forcar: Boolean = false) {\n"
        "        // INKVERSE (auditoria 22): o motor de torrent precisa\n"
        "        // do contexto antes de a extensao pedir TorrentUtils.\n"
        "        TorrentServerApi.registrarContexto(context)\n"
        "        mutex.withLock {\n",
        "TorrentServerApi.registrarContexto(context)",
        "loader: registra contexto pro motor de torrent",
    )
    # Erro de torrent morto em portugues simples, sem detalhe cru.
    texto = aplicar(
        texto,
        """    val principal = when (e) {
""",
        """    if (e is DeadTorrentException) {
        return "Este torrent está sem fontes (peers) no momento, " +
            "então não dá pra tocar agora. Tente de novo mais " +
            "tarde ou escolha outro servidor."
    }
    val principal = when (e) {
""",
        "Este torrent está sem fontes",
        "loader: erro de torrent morto em portugues",
    )
    LOADER.write_text(texto, encoding="utf-8")
    print("AnimeExtensionLoader.kt: contexto e erro de torrent.")


def liberar_telas() -> None:
    texto = DETALHES.read_text(encoding="utf-8")
    bloco = """            url.startsWith("magnet:") || url.endsWith(".torrent", ignoreCase = true) -> {
                erroVideos = "Este vídeo é torrent, e o player do INKVERSE ainda " +
                    "não toca torrent. Escolha outro servidor."
                return
            }
"""
    texto = aplicar(
        texto,
        bloco,
        "",
        "ainda não toca torrent",
        "detalhes: libera torrent (player faz streaming)",
        remocao=True,
    )
    DETALHES.write_text(texto, encoding="utf-8")

    texto = VIDEOS.read_text(encoding="utf-8")
    texto = aplicar(
        texto,
        """/** URL que o player consegue tentar tocar (torrent nao toca). */
fun urlTocavel(url: String): Boolean {
    val limpa = url.trim()
    return limpa.isNotBlank() && limpa != "null" &&
        !limpa.startsWith("magnet:") &&
        !limpa.endsWith(".torrent", ignoreCase = true)
}
""",
        """/** URL que o player consegue tentar tocar (torrent incluso). */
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
""",
        "fun usaTorrent",
        "videos: torrent tocavel",
    )
    # Escolha automatica prefere servidor direto a torrent (torrent
    # depende de peers); servidor preferido continua vencendo.
    texto = aplicar(
        texto,
        """        }.thenBy {
            if (evitarLocal && usaServidorLocal(it)) 1 else 0
        }.thenBy {
""",
        """        }.thenBy {
            if (evitarLocal && usaServidorLocal(it)) 1 else 0
        }.thenBy {
            if (usaTorrent(it)) 1 else 0
        }.thenBy {
""",
        "if (usaTorrent(it)) 1 else 0",
        "videos: automatico prefere direto a torrent",
    )
    VIDEOS.write_text(texto, encoding="utf-8")
    print("Detalhes/videos: torrent liberado.")


def corrigir_player() -> None:
    texto = PLAYER.read_text(encoding="utf-8")
    if "Abrindo o servidor local da fonte" not in texto:
        print("ERRO: aplique o pacote 21 (servidor local) antes do 22.")
        sys.exit(1)

    texto = aplicar(
        texto,
        "import eu.kanade.tachiyomi.animesource.model.HttpServer\n",
        "import eu.kanade.tachiyomi.animesource.model.HttpServer\n"
        "import eu.kanade.tachiyomi.torrentServer.TorrentServerApi\n",
        "import eu.kanade.tachiyomi.torrentServer.TorrentServerApi",
        "player: import do motor de torrent",
    )
    texto = aplicar(
        texto,
        """    val servidorLocalHolder = remember {
        arrayOfNulls<HttpServer>(1)
    }
""",
        """    val servidorLocalHolder = remember {
        arrayOfNulls<HttpServer>(1)
    }
    // INKVERSE (auditoria 22): hash do torrent em exibicao, pra
    // remover do motor ao sair do player.
    val hashTorrentHolder = remember { arrayOfNulls<String>(1) }
""",
        "val hashTorrentHolder",
        "player: hash do torrent pra limpeza",
    )

    antigo = """        val caminho = resolverCaminho(context, uriEfetiva)
"""
    novo = """        // INKVERSE (auditoria 22): magnet/.torrent toca em
        // streaming pelo motor TorrServer embutido, igual ao
        // AniZen: ele baixa os pedacos e serve por HTTP local
        // pro MPV, sem baixar o arquivo inteiro antes.
        val urlEfetivaTexto = uriEfetiva.toString()
        val ehTorrent = urlEfetivaTexto.startsWith(
            "magnet:",
            ignoreCase = true,
        ) || urlEfetivaTexto.substringBefore("?")
            .endsWith(".torrent", ignoreCase = true)
        if (ehTorrent) {
            preparando = "Conectando ao torrent... procurando " +
                "fontes (peers), pode demorar um pouco."
            try {
                val stream = withContext(Dispatchers.IO) {
                    TorrentServerApi.registrarContexto(context)
                    TorrentServerApi.prepararStream(
                        urlEfetivaTexto,
                        titulo.orEmpty(),
                    )
                }
                hashTorrentHolder[0] = stream.hash
                uriEfetiva = stream.url.toUri()
                preparando = "Torrent conectado. Carregando o vídeo..."
            } catch (e: kotlinx.coroutines.CancellationException) {
                throw e
            } catch (e: Throwable) {
                preparando = null
                erroPlayer = "Não consegui conectar neste torrent. " +
                    "Ele pode estar sem fontes (peers) agora. " +
                    "Tente de novo mais tarde ou escolha outro servidor."
                return@LaunchedEffect
            }
        }
        val caminho = resolverCaminho(context, uriEfetiva)
"""
    texto = aplicar(
        texto,
        antigo,
        novo,
        "Conectando ao torrent",
        "player: magnet/.torrent em streaming",
    )
    # Preparacao some quando o video abre (duracao conhecida).
    texto = aplicar(
        texto,
        """                if (duracaoMs > 0) {
                    ciclosSemDuracao = 0
""",
        """                if (duracaoMs > 0) {
                    ciclosSemDuracao = 0
                    if (preparando != null) preparando = null
""",
        "if (preparando != null) preparando = null",
        "player: limpa preparacao ao abrir o video",
    )
    texto = aplicar(
        texto,
        """            runCatching { servidorLocalHolder[0]?.stop() }
            servidorLocalHolder[0] = null
""",
        """            runCatching { servidorLocalHolder[0]?.stop() }
            servidorLocalHolder[0] = null
            // INKVERSE (auditoria 22): tira o torrent do motor
            // ao sair, pra nao continuar baixando em segundo plano.
            val hashTorrent = hashTorrentHolder[0]
            hashTorrentHolder[0] = null
            if (!hashTorrent.isNullOrBlank()) {
                Thread {
                    TorrentServerApi.removerTorrent(hashTorrent)
                }.apply { isDaemon = true }.start()
            }
""",
        "TorrentServerApi.removerTorrent(hashTorrent)",
        "player: remove o torrent ao sair",
    )
    # Link colado aceita magnet tambem.
    texto = aplicar(
        texto,
        """    return when (uri.scheme?.lowercase()) {
        "http", "https" -> uri.takeIf { !it.host.isNullOrBlank() }
        "content", "file" -> uri
        else -> null
    }
""",
        """    return when (uri.scheme?.lowercase()) {
        "http", "https" -> uri.takeIf { !it.host.isNullOrBlank() }
        "content", "file", "magnet" -> uri
        else -> null
    }
""",
        '"content", "file", "magnet" -> uri',
        "player: link colado aceita magnet",
    )
    PLAYER.write_text(texto, encoding="utf-8")
    print("PlayerActivity.kt: torrent em streaming.")


def main() -> int:
    print("INKVERSE auditoria 22: torrent em streaming")
    dependencia_e_motor()
    registrar_contexto()
    liberar_telas()
    corrigir_player()
    print("Pronto. Rode o Montar INKVERSE e teste um torrent.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
