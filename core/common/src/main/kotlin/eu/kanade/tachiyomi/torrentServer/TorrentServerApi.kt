// Adaptado do AniZen (https://github.com/salmanbappi/AniZen),
// Apache 2.0. Motor TorrServer embutido, igual ao AniZen/Aniyomi:
// baixa os pedacos do torrent e serve o arquivo por HTTP local
// pro player, sem baixar o arquivo inteiro antes de tocar.
package eu.kanade.tachiyomi.torrentServer

import android.app.ActivityManager
import android.content.Context
import android.net.ConnectivityManager
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.jsonObject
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
    // INKVERSE pacote 251: estado pra tela de espera
    // mostrar fontes e velocidade enquanto carrega.
    @SerialName("active_peers")
    val activePeers: Int? = null,
    @SerialName("total_peers")
    val totalPeers: Int? = null,
    @SerialName("connected_seeders")
    val connectedSeeders: Int? = null,
    @SerialName("loaded_size")
    val loadedSize: Long? = null,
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

    // INKVERSE pacote 302: adicionar o torrent com
    // prazo curto. Antes era o cliente longo e uma
    // chamada so segurava a tela por minutos, sem
    // progresso; estourado o prazo, a espera segue
    // consultando pelo hash do magnet.
    private val clienteMedio = OkHttpClient.Builder()
        .connectTimeout(5, TimeUnit.SECONDS)
        .readTimeout(20, TimeUnit.SECONDS)
        .callTimeout(25, TimeUnit.SECONDS)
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

    @Volatile
    private var ajustesRapidosAplicados = false

    @Volatile
    private var envioAplicado = -1

    // INKVERSE pacote 316: assinatura dos ajustes
    // que o usuario escolheu na tela Torrent
    // (envio, porta e proxy). Mudou a assinatura
    // e o motor esta sem torrent, reaplica.
    @Volatile
    private var assinaturaAplicada = ""

    private fun prefsTorrent() = contextoApp
        ?.getSharedPreferences("inkverse_player", 0)

    /** Motor ligado na tela Torrent (padrao: ligado). */
    fun motorLigado(): Boolean {
        return prefsTorrent()
            ?.getBoolean("torrent_motor_ligado", true)
            ?: true
    }

    private fun portaTorrent(): Int {
        val porta = prefsTorrent()
            ?.getString("torrent_porta", "")
            ?.trim()
            ?.toIntOrNull()
        return if (porta != null && porta in 1024..65535) {
            porta
        } else {
            0
        }
    }

    // Proxy efetivo: so no modo Completo e com
    // endereco valido. O motor tem um ProxyURL
    // so, valendo pra tudo; nao separa tracker
    // de peers.
    private fun proxyTorrent(): String {
        val prefs = prefsTorrent() ?: return ""
        if (prefs.getString("torrent_proxy_modo", "nenhum") !=
            "completo"
        ) {
            return ""
        }
        val endereco = prefs
            .getString("torrent_proxy_endereco", "")
            .orEmpty()
            .trim()
        val valido = Regex(
            "^(socks5|https?)://[^\\s/:@]+(:[^\\s/@]+)?@" +
                "[^\\s/:]+:[0-9]{1,5}$|" +
                "^(socks5|https?)://[^\\s/:]+:[0-9]{1,5}$",
        ).matches(endereco)
        return if (valido) endereco else ""
    }

    // INKVERSE pacote 272: memoria (em MB) pro
    // cache do torrent, conforme o aparelho.
    // Aparelho fraco nao segura 256 MB de pecas
    // mais o cache do MPV sem o sistema matar o
    // app; aparelho forte fica como no 251.
    fun cacheTorrentMb(context: Context?): Int {
        return runCatching {
            val gerente = context
                ?.getSystemService(Context.ACTIVITY_SERVICE)
                as? ActivityManager ?: return@runCatching 128
            val info = ActivityManager.MemoryInfo()
            gerente.getMemoryInfo(info)
            val totalMb = info.totalMem / (1024 * 1024)
            when {
                gerente.isLowRamDevice || totalMb < 4608 -> 64
                totalMb < 6656 -> 128
                else -> 256
            }
        }.getOrDefault(128)
    }

    // INKVERSE pacote 272: limite de envio em
    // KB por segundo (unidade do TorrServer; zero
    // no motor significa sem limite). Rede medida
    // ou desconhecida envia pouco, pra nao gastar
    // dados moveis nem saturar a subida; baixar
    // continua sem teto.
    private fun limiteEnvioKb(): Int {
        val medido = runCatching {
            val rede = contextoApp
                ?.getSystemService(Context.CONNECTIVITY_SERVICE)
                as? ConnectivityManager
            rede?.isActiveNetworkMetered
        }.getOrNull()
        // INKVERSE pacote 329: rede nao medida
        // (Wi-Fi) com teto de envio de 512 KB/s;
        // sem teto o envio pode afogar a conexao
        // e atrapalhar o proprio download. Dados
        // moveis continuam em 128 KB/s.
        return if (medido != false) 128 else 512
    }

    // INKVERSE pacote 272: mudar ajustes pode
    // derrubar torrent ativo, entao reaplicar so
    // quando o motor esta sem nenhum. Cliente
    // rapido de proposito: motor travado nao pode
    // segurar a subida por minutos.
    private fun semTorrentAtivo(): Boolean {
        return runCatching {
            val corpo = json.encodeToString(
                PedidoTorrent.serializer(),
                PedidoTorrent(action = "list"),
            ).toRequestBody("application/json".toMediaType())
            val requisicao = Request.Builder()
                .url("$HOST_URL/torrents")
                .post(corpo)
                .build()
            clienteRapido.newCall(requisicao).execute().use { resposta ->
                val texto = resposta.body?.string().orEmpty().trim()
                resposta.isSuccessful &&
                    (texto.isEmpty() || texto == "[]" || texto == "null")
            }
        }.getOrDefault(false)
    }

    private fun postSettings(corpo: String): String {
        val requisicao = Request.Builder()
            .url("$HOST_URL/settings")
            .post(corpo.toRequestBody("application/json".toMediaType()))
            .build()
        return clienteRapido.newCall(requisicao).execute().use { resposta ->
            val texto = resposta.body?.string().orEmpty()
            if (!resposta.isSuccessful || texto.isBlank()) {
                throw IllegalStateException("settings sem resposta")
            }
            texto
        }
    }

    // INKVERSE pacote 251: velocidade do torrent.
    // O motor subia com os padroes dele (25 conexoes,
    // cache de 64 MB, preload de metade do cache
    // antes de tocar). Aqui ele passa a conectar em
    // mais fontes ao mesmo tempo, guardar mais
    // pecas adiantadas e comecar a tocar com menos
    // espera. Campo que a versao do motor nao
    // conhece e ignorado por ele; qualquer falha
    // aqui nao impede o torrent de tocar.
    private fun aplicarAjustesRapidos() {
        val envio = limiteEnvioKb()
        // INKVERSE pacote 316: porta e proxy da
        // tela Torrent entram na assinatura; mudar
        // qualquer um reaplica quando nao ha
        // torrent tocando, sem derrubar episodio.
        val assinatura = "$envio|${portaTorrent()}|" +
            proxyTorrent()
        if (ajustesRapidosAplicados &&
            (
                assinatura == assinaturaAplicada ||
                    !semTorrentAtivo()
                )
        ) {
            return
        }
        val primeiraVez = !ajustesRapidosAplicados
        if (primeiraVez) {
            runCatching {
                torrServer.TorrServer.addTrackers(TRACKERS_PADRAO)
            }
        }
        // Trackers extras que o usuario colou em
        // Configuracoes -> Player -> Player interno,
        // um por linha (auditoria 48).
        if (primeiraVez) {
            runCatching {
                val extras = contextoApp
                    ?.getSharedPreferences("inkverse_player", 0)
                    ?.getString("trackers_torrent", "")
                    .orEmpty()
                    .lines()
                    .map { it.trim() }
                    .filter {
                        it.startsWith("udp://") ||
                            it.startsWith("http://") ||
                            it.startsWith("https://")
                    }
                if (extras.isNotEmpty()) {
                    torrServer.TorrServer.addTrackers(
                        extras.joinToString(",\n"),
                    )
                }
            }
        }
        val aplicou = runCatching {
            val raizJson = json.parseToJsonElement(
                postSettings("{\"action\":\"get\"}"),
            ).jsonObject
            val sets = raizJson["sets"]?.jsonObject ?: raizJson
            if (!sets.containsKey("CacheSize")) {
                return@runCatching false
            }
            val novos = sets.toMutableMap()
            // Mais fontes baixando ao mesmo tempo.
            novos["ConnectionsLimit"] = JsonPrimitive(100)
            novos["DhtConnectionLimit"] = JsonPrimitive(1000)
            // Cache maior: mais pecas adiantadas, menos
            // pausa pra carregar no meio do episodio.
            // INKVERSE pacote 272: tamanho conforme
            // a memoria do aparelho (64/128/256 MB).
            novos["CacheSize"] = JsonPrimitive(
                cacheTorrentMb(contextoApp) * 1024L * 1024,
            )
            // Preload menor em %: com o cache maior,
            // 10% ja e quase o que os 50% de antes
            // guardavam, e o video comeca antes.
            // INKVERSE pacote 302: 2% do cache
            // antes de tocar (era 10%, ate ~25 MB
            // esperando o primeiro quadro). O
            // resto enche tocando.
            novos["PreloadCache"] = JsonPrimitive(2)
            novos["ReaderReadAHead"] = JsonPrimitive(100)
            novos["ResponsiveMode"] = JsonPrimitive(true)
            // INKVERSE pacote 302: busca de fontes
            // ligada mesmo se um ajuste antigo tiver
            // desligado alguma via.
            novos["EnableIPv6"] = JsonPrimitive(true)
            novos["DisableDHT"] = JsonPrimitive(false)
            novos["DisablePEX"] = JsonPrimitive(false)
            novos["DisableUPNP"] = JsonPrimitive(false)
            novos["DisableTCP"] = JsonPrimitive(false)
            novos["DisableUTP"] = JsonPrimitive(false)
            novos["RetrackersMode"] = JsonPrimitive(1)
            // INKVERSE pacote 316: porta e proxy da
            // tela Torrent, so nos campos que esta
            // versao do motor conhece. Porta 0 =
            // automatica, como era antes.
            if (sets.containsKey("PeersListenPort")) {
                novos["PeersListenPort"] =
                    JsonPrimitive(portaTorrent())
            }
            if (sets.containsKey("ProxyURL")) {
                novos["ProxyURL"] =
                    JsonPrimitive(proxyTorrent())
            }
            // Baixar sem teto; enviar com limite,
            // menor ainda em dados moveis (272).
            novos["DownloadRateLimit"] = JsonPrimitive(0)
            novos["UploadRateLimit"] = JsonPrimitive(envio)
            // Segura as fontes por mais tempo em pausa
            // e ao arrastar a barra de tempo.
            novos["TorrentDisconnectTimeout"] = JsonPrimitive(60)
            val corpo = JsonObject(
                mapOf(
                    "action" to JsonPrimitive("set"),
                    "sets" to JsonObject(novos),
                ),
            )
            postSettings(corpo.toString())
            true
        }.getOrDefault(false)
        if (aplicou) {
            ajustesRapidosAplicados = true
            envioAplicado = envio
            assinaturaAplicada = assinatura
        }
    }

    /**
     * Sobe o motor TorrServer se ainda nao estiver no ar e espera
     * ele responder. Devolve false se nao conseguir (sem contexto
     * registrado ou biblioteca nativa indisponivel).
     */
    @Synchronized
    fun garantirMotor(): Boolean {
        // INKVERSE pacote 316: motor desligado na
        // tela Torrent nao sobe; se ja estava no
        // ar sem torrent, para de verdade. Com
        // torrent tocando, nao derruba o episodio:
        // o desligar vale na proxima abertura.
        if (!motorLigado()) {
            if (echo().isNotBlank() && semTorrentAtivo()) {
                runCatching {
                    torrServer.TorrServer.stopTorrentServer()
                }
                ajustesRapidosAplicados = false
                assinaturaAplicada = ""
            }
            return false
        }
        if (echo().isNotBlank()) {
            aplicarAjustesRapidos()
            return true
        }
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
                aplicarAjustesRapidos()
                return true
            }
            Thread.sleep(100)
        }
        return echo().isNotBlank()
    }

    private fun postTorrents(
        pedido: PedidoTorrent,
        cliente: OkHttpClient = clienteLongo,
    ): String {
        val corpo = json.encodeToString(PedidoTorrent.serializer(), pedido)
            .toRequestBody("application/json".toMediaType())
        val requisicao = Request.Builder()
            .url("$HOST_URL/torrents")
            .post(corpo)
            .build()
        return cliente.newCall(requisicao).execute().use { resposta ->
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

    // INKVERSE pacote 302: hash (btih) direto do
    // magnet, pra consultar o torrent mesmo se a
    // chamada de adicionar estourar o prazo.
    private fun hashDoMagnet(link: String): String? {
        return Regex(
            "btih:([0-9a-fA-F]{40})",
            RegexOption.IGNORE_CASE,
        ).find(link)?.groupValues?.getOrNull(1)?.lowercase()
    }

    /**
     * Adiciona o torrent (magnet ou link .torrent) e espera os
     * metadados com a lista de arquivos. Lanca excecao se o
     * torrent estiver morto ou sem peers.
     */
    fun obterTorrent(
        link: String,
        titulo: String,
        aoProgresso: ((String) -> Unit)? = null,
    ): TorrentResposta {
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
            // INKVERSE pacote 302: prazo curto no
            // adicionar; se o motor demorar, o
            // torrent ja entrou nele e a espera
            // continua pelo hash, com progresso.
            runCatching {
                decodificar(
                    postTorrents(
                        PedidoTorrent(
                            action = "add",
                            link = limpo,
                            title = titulo,
                        ),
                        clienteMedio,
                    ),
                )
            }.getOrElse { erro ->
                val hashMagnet = hashDoMagnet(limpo)
                    ?: throw erro
                TorrentResposta(hash = hashMagnet)
            }
        }
        val hash = torrent.hash
        if (hash.isNullOrBlank()) {
            throw IllegalStateException("torrent sem hash")
        }
        // Metadados podem demorar: espera a lista de
        // arquivos consultando de 0,8 em 0,8 segundo
        // (antes 3s), pelo mesmo teto de ~2 minutos,
        // mostrando fontes e velocidade na tela em
        // vez de texto parado (pacote 251).
        var tentativas = 0
        var ultimoCarregado = -1L
        var ultimoInstante = System.currentTimeMillis()
        while (torrent.fileStats.isNullOrEmpty() && tentativas < 360) {
            Thread.sleep(500)
            tentativas++
            torrent = runCatching {
                decodificar(
                    postTorrents(
                        PedidoTorrent(action = "get", hash = hash),
                        clienteRapido,
                    ),
                )
            }.getOrDefault(torrent)
            val agora = System.currentTimeMillis()
            val carregado = torrent.loadedSize ?: -1L
            val velocidadeMb = if (
                carregado >= 0 && ultimoCarregado >= 0 &&
                agora > ultimoInstante
            ) {
                (carregado - ultimoCarregado).coerceAtLeast(0L) *
                    1000.0 / (agora - ultimoInstante) /
                    (1024.0 * 1024.0)
            } else {
                0.0
            }
            if (carregado >= 0) {
                ultimoCarregado = carregado
                ultimoInstante = agora
            }
            aoProgresso?.invoke(
                textoProgressoTorrent(
                    torrent,
                    tentativas * 500 / 1000,
                    velocidadeMb,
                ),
            )
        }
        if (torrent.fileStats.isNullOrEmpty()) {
            throw IllegalStateException("torrent sem arquivos")
        }
        return torrent
    }

    // INKVERSE pacote 251: texto da tela de espera
    // do torrent, com o que esta acontecendo de
    // verdade (fontes conectadas e velocidade).
    private fun textoProgressoTorrent(
        torrent: TorrentResposta,
        segundos: Int,
        velocidadeMb: Double,
    ): String {
        val fontes = torrent.activePeers ?: torrent.totalPeers ?: 0
        val partes = mutableListOf<String>()
        if (fontes > 0) {
            partes += "$fontes fonte(s)"
        }
        val completas = torrent.connectedSeeders ?: 0
        if (completas > 0) {
            partes += "$completas completa(s)"
        }
        if (velocidadeMb >= 0.05) {
            val texto = "%.1f".format(velocidadeMb)
                .replace(".", ",")
            partes += "$texto MB/s"
        }
        partes += "${segundos}s"
        return "Conectando ao torrent... " +
            partes.joinToString(" \u2022 ")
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
    fun prepararStream(
        link: String,
        titulo: String,
        aoProgresso: ((String) -> Unit)? = null,
    ): StreamTorrent {
        val torrent = obterTorrent(link, titulo, aoProgresso)
        val hash = torrent.hash.orEmpty()
        val arquivos = torrent.fileStats.orEmpty()
        val indicePedido = Regex("[?&]index=(\\d+)")
            .find(link)
            ?.groupValues
            ?.getOrNull(1)
            ?.toIntOrNull()
        val extensoesVideo = listOf(
            ".mkv",
            ".mp4",
            ".avi",
            ".webm",
            ".mov",
            ".m4v",
            ".ts",
        )
        val videos = arquivos.filter { arquivo ->
            extensoesVideo.any { extensao ->
                arquivo.path.endsWith(extensao, ignoreCase = true)
            }
        }
        // INKVERSE pacote 251: amostra e trailer nao
        // sao o episodio; fora da escolha quando o
        // torrent traz o arquivo de verdade junto.
        val videosReais = videos.filterNot { arquivo ->
            val nomeBaixo = File(arquivo.path).name.lowercase()
            "sample" in nomeBaixo ||
                "trailer" in nomeBaixo ||
                "proof" in nomeBaixo
        }
        val escolhido = arquivos.firstOrNull {
            it.id == indicePedido && it in videos
        }
            ?: videosReais.maxByOrNull { it.length }
            ?: videos.maxByOrNull { it.length }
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
        // INKVERSE pacote 251: mais trackers publicos
        // pra achar fonte mais rapido.
        "udp://open.demonii.com:1337/announce",
        "udp://tracker.zer0day.to:1337/announce",
        "udp://tracker.tiny-vps.com:6969/announce",
        "udp://tracker.moeking.me:6969/announce",
        "udp://tracker.bittor.pw:1337/announce",
        "udp://public.popcorn-tracker.org:6969/announce",
        "udp://tracker.srv00.com:6969/announce",
    ).joinToString(",\n")
}
