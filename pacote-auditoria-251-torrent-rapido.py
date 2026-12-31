# Pacote 251 - play do torrent mais rapido (pedido
# dele: "Pode melhorar o play do torrent" / "Deixe a
# velocidade mais rapido").
# O que limitava no codigo atual:
# - O motor TorrServer subia sem nenhum ajuste de
#   velocidade: valiam os padroes dele (25 conexoes
#   com fontes, cache de 64 MB, preload de 50% do
#   cache antes de tocar, leitura adiantada de 95%).
# - A espera dos metadados consultava de 3 em 3
#   segundos, sem mostrar fontes nem velocidade:
#   tela parada com texto generico.
# - O MPV tocava o stream local sem cache reforçado.
# - A escolha do arquivo podia pegar sample/trailer
#   ou um arquivo que nao e video pelo index=.
# O que muda, sem trocar o motor:
# - Ajustes de velocidade no TorrServer ao subir o
#   motor (uma vez por abertura do app, falhando
#   macio se a versao do motor nao aceitar):
#   conexoes 25 -> 60, cache 64 MB -> 256 MB,
#   preload 50% -> 10% (comeca a tocar com menos
#   espera e o resto enche tocando), leitura
#   adiantada 95% -> 100%, modo responsivo ligado,
#   sem limite de baixar/subir, DHT ate 1000,
#   desconexao 30s -> 60s e mais trackers publicos.
# - Espera dos metadados consultando a cada 0,8s e
#   mostrando fontes, velocidade e tempo na tela.
# - MPV com cache maior so pro stream do torrent
#   (demuxer 256 MiB, volta 64 MiB, 120s adiantado).
# - Arquivo certo: sample/trailer/proof fora da
#   escolha e index= so vale se for video.
# Limite honesto: torrent sem fontes (peers) ou
# internet lenta nao tem conserto por pacote; a
# velocidade continua dependendo das fontes.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 250" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 250 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, antigo, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(antigo) != 1:
        print(f"Ancora nao unica ou ausente em {caminho}: {antigo[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(antigo, novo), encoding="utf-8")


def novo_arquivo(caminho, conteudo):
    p = raiz / caminho
    if p.exists():
        if p.read_text(encoding="utf-8") == conteudo:
            return
        print(f"Arquivo existente diferente: {caminho}")
        sys.exit(1)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


API = (
    "core/common/src/main/kotlin/eu/kanade/tachiyomi/"
    "torrentServer/TorrentServerApi.kt"
)
PLAYER = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"

# 1) Campos de estado do torrent (fontes e baixado)
#    pra mostrar progresso de verdade na tela.
editar(
    API,
    """import kotlinx.serialization.json.Json
""",
    """import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.jsonObject
""",
)
editar(
    API,
    """    val trackers: List<String>? = null,
)
""",
    """    val trackers: List<String>? = null,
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
""",
)

# 2) Ajustes de velocidade do motor, aplicados uma
#    vez por abertura do app, antes de adicionar o
#    torrent. Se o motor nao aceitar, segue como era.
editar(
    API,
    """    /**
     * Sobe o motor TorrServer se ainda nao estiver no ar e espera
""",
    """    @Volatile
    private var ajustesRapidosAplicados = false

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
        if (ajustesRapidosAplicados) return
        runCatching {
            torrServer.TorrServer.addTrackers(TRACKERS_PADRAO)
        }
        // Trackers extras que o usuario colou em
        // Configuracoes -> Player -> Player interno,
        // um por linha (auditoria 48).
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
                    extras.joinToString(",\\n"),
                )
            }
        }
        val aplicou = runCatching {
            val raizJson = json.parseToJsonElement(
                postSettings("{\\"action\\":\\"get\\"}"),
            ).jsonObject
            val sets = raizJson["sets"]?.jsonObject ?: raizJson
            if (!sets.containsKey("CacheSize")) {
                return@runCatching false
            }
            val novos = sets.toMutableMap()
            // Mais fontes baixando ao mesmo tempo.
            novos["ConnectionsLimit"] = JsonPrimitive(60)
            novos["DhtConnectionLimit"] = JsonPrimitive(1000)
            // Cache maior: mais pecas adiantadas, menos
            // pausa pra carregar no meio do episodio.
            novos["CacheSize"] = JsonPrimitive(256L * 1024 * 1024)
            // Preload menor em %: com o cache maior,
            // 10% ja e quase o que os 50% de antes
            // guardavam, e o video comeca antes.
            novos["PreloadCache"] = JsonPrimitive(10)
            novos["ReaderReadAHead"] = JsonPrimitive(100)
            novos["ResponsiveMode"] = JsonPrimitive(true)
            novos["RetrackersMode"] = JsonPrimitive(1)
            // Sem teto de velocidade de baixar/subir.
            novos["DownloadRateLimit"] = JsonPrimitive(0)
            novos["UploadRateLimit"] = JsonPrimitive(0)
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
        }
    }

    /**
     * Sobe o motor TorrServer se ainda nao estiver no ar e espera
""",
)

# 3) garantirMotor aplica os ajustes nos dois
#    caminhos (motor ja no ar ou subindo agora), sem
#    duplicar trackers extras.
editar(
    API,
    """    fun garantirMotor(): Boolean {
        if (echo().isNotBlank()) return true
""",
    """    fun garantirMotor(): Boolean {
        if (echo().isNotBlank()) {
            aplicarAjustesRapidos()
            return true
        }
""",
)
editar(
    API,
    """            if (echo().isNotBlank()) {
                runCatching {
                    torrServer.TorrServer.addTrackers(TRACKERS_PADRAO)
                }
                // INKVERSE (auditoria 48): trackers extras
                // que o usuario colou em Configuracoes ->
                // Player -> Player interno, um por linha.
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
                            extras.joinToString(",\\n"),
                        )
                    }
                }
                return true
            }
""",
    """            if (echo().isNotBlank()) {
                aplicarAjustesRapidos()
                return true
            }
""",
)

# 4) Espera dos metadados mais viva: consulta a cada
#    0,8s (antes 3s) pelo mesmo teto de ~2 minutos e
#    avisa a tela com fontes, velocidade e tempo.
editar(
    API,
    """    fun obterTorrent(link: String, titulo: String): TorrentResposta {
""",
    """    fun obterTorrent(
        link: String,
        titulo: String,
        aoProgresso: ((String) -> Unit)? = null,
    ): TorrentResposta {
""",
)
editar(
    API,
    """        // Metadados podem demorar: espera a lista de arquivos.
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
""",
    """        // Metadados podem demorar: espera a lista de
        // arquivos consultando de 0,8 em 0,8 segundo
        // (antes 3s), pelo mesmo teto de ~2 minutos,
        // mostrando fontes e velocidade na tela em
        // vez de texto parado (pacote 251).
        var tentativas = 0
        var ultimoCarregado = -1L
        var ultimoInstante = System.currentTimeMillis()
        while (torrent.fileStats.isNullOrEmpty() && tentativas < 150) {
            Thread.sleep(800)
            tentativas++
            torrent = runCatching {
                decodificar(
                    postTorrents(PedidoTorrent(action = "get", hash = hash)),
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
                    tentativas * 800 / 1000,
                    velocidadeMb,
                ),
            )
        }
""",
)
editar(
    API,
    """    private fun enviarTorrent(bytes: ByteArray, titulo: String): TorrentResposta {
""",
    """    // INKVERSE pacote 251: texto da tela de espera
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
            partes.joinToString(" \\u2022 ")
    }

    private fun enviarTorrent(bytes: ByteArray, titulo: String): TorrentResposta {
""",
)

# 5) prepararStream repassa o progresso e escolhe o
#    arquivo certo: index= so se for video, e
#    sample/trailer/proof fora quando ha o episodio.
editar(
    API,
    """    fun prepararStream(link: String, titulo: String): StreamTorrent {
        val torrent = obterTorrent(link, titulo)
""",
    """    fun prepararStream(
        link: String,
        titulo: String,
        aoProgresso: ((String) -> Unit)? = null,
    ): StreamTorrent {
        val torrent = obterTorrent(link, titulo, aoProgresso)
""",
)
editar(
    API,
    """        val escolhido = arquivos.firstOrNull { it.id == indicePedido }
            ?: arquivos
                .filter { arquivo ->
                    extensoesVideo.any { extensao ->
                        arquivo.path.endsWith(extensao, ignoreCase = true)
                    }
                }
                .maxByOrNull { it.length }
            ?: arquivos.maxByOrNull { it.length }
            ?: throw IllegalStateException("torrent sem arquivos")
""",
    """        val videos = arquivos.filter { arquivo ->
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
""",
)

# 6) Mais trackers publicos: mais caminho pra achar
#    fonte rapido, principalmente em torrent fraco.
editar(
    API,
    """        "udp://tracker.torrent.eu.org:451/announce",
    ).joinToString(",\\n")
""",
    """        "udp://tracker.torrent.eu.org:451/announce",
        // INKVERSE pacote 251: mais trackers publicos
        // pra achar fonte mais rapido.
        "udp://open.demonii.com:1337/announce",
        "udp://tracker.zer0day.to:1337/announce",
        "udp://tracker.tiny-vps.com:6969/announce",
        "udp://tracker.moeking.me:6969/announce",
        "udp://tracker.bittor.pw:1337/announce",
        "udp://public.popcorn-tracker.org:6969/announce",
        "udp://tracker.dler.org:6969/announce",
        "udp://tracker.srv00.com:6969/announce",
    ).joinToString(",\\n")
""",
)

# 7) Player: progresso do torrent na tela de espera
#    e cache do MPV reforcado so pro stream local
#    do torrent (link direto e download iguais).
editar(
    PLAYER,
    """                    TorrentServerApi.prepararStream(
                        urlEfetivaTexto,
                        titulo.orEmpty(),
                    )
""",
    """                    TorrentServerApi.prepararStream(
                        urlEfetivaTexto,
                        titulo.orEmpty(),
                    ) { texto ->
                        preparando = texto
                    }
""",
)
editar(
    PLAYER,
    """            if (caminho.contains(".mpd", ignoreCase = true)) {
                opcoes += "demuxer-lavf-format" to "dash"
            }
""",
    """            if (caminho.contains(".mpd", ignoreCase = true)) {
                opcoes += "demuxer-lavf-format" to "dash"
            }
            // INKVERSE pacote 251: stream local do
            // torrent com cache maior no MPV, pra
            // guardar mais video adiantado e pausar
            // menos esperando peca. So neste caminho:
            // link direto e download ficam como eram.
            if (ehTorrent) {
                opcoes += "cache" to "yes"
                opcoes += "demuxer-max-bytes" to "256MiB"
                opcoes += "demuxer-max-back-bytes" to "64MiB"
                opcoes += "demuxer-readahead-secs" to "120"
                opcoes += "cache-secs" to "120"
            }
""",
)

# 8) Documento da fatia, novidades e changelog.
novo_arquivo(
    "docs/architecture/INKVERSE-TORRENT-RAPIDO-251.md",
    """# INKVERSE pacote 251 - torrent mais rapido

Pedido do proprietario: "Pode melhorar o play do
torrent" / "Deixe a velocidade mais rapido".

## O que limitava

- O motor TorrServer embutido (pacote 22) subia sem
  nenhum ajuste: valiam os padroes dele, 25 conexoes
  com fontes, cache de 64 MB, preload de 50% do
  cache antes de tocar e leitura adiantada de 95%.
- A espera dos metadados consultava de 3 em 3
  segundos sem mostrar fontes nem velocidade.
- O MPV tocava o stream local sem cache reforcado.
- A escolha do arquivo podia pegar sample/trailer
  ou arquivo que nao e video pelo index= do magnet.

## Numeros que mudaram

- Conexoes com fontes: 25 -> 60 por torrent.
- Limite de conexoes DHT: padrao -> 1000.
- Cache do motor: 64 MB -> 256 MB.
- Preload antes de tocar: 50% -> 10% do cache
  (quase o mesmo tanto absoluto, comeca antes e o
  resto enche tocando).
- Leitura adiantada: 95% -> 100% do cache.
- Modo responsivo do leitor: ligado.
- Limite de baixar/subir: nenhum (0).
- Desconexao do torrent: 30s -> 60s.
- Trackers publicos: 14 -> 22, fora os extras que
  o proprietario cola nas configuracoes.
- Consulta da espera: 3s -> 0,8s, mesmo teto de
  ~2 minutos, mostrando fontes, fontes completas,
  velocidade e tempo na tela.
- Cache do MPV so no stream do torrent: demuxer
  256 MiB, volta 64 MiB, 120s de leitura adiantada.

Os ajustes sao aplicados uma vez por abertura do
app, antes de adicionar o torrent, e falham macio:
se a versao do motor nao aceitar algum campo, ele
ignora e o torrent toca como antes. Link direto,
download e servidor local nao mudam.

## Limite honesto

Velocidade de torrent depende das fontes (peers) e
da internet: torrent sem fonte completa nao toca
em aplicativo nenhum, e nenhum ajuste cria fonte.
O que o pacote faz e aproveitar melhor as fontes
que existem e comecar a tocar com menos espera.
""",
)

editar(
    "NOVIDADES.md",
    """## Português

- Extensão de anime instalada""",
    """## Português

- O episódio por torrent agora começa mais rápido e pausa menos: o app conecta em mais fontes ao mesmo tempo, guarda mais vídeo adiantado e mostra quantas fontes achou e a velocidade enquanto carrega. Torrent sem fontes continua dependendo de quem está compartilhando.

- Extensão de anime instalada""",
)
editar(
    "NOVIDADES.md",
    """## English

- An installed anime extension""",
    """## English

- Torrent episodes now start faster and pause less: the app connects to more sources at once, keeps more video buffered ahead and shows how many sources it found and the speed while loading. A torrent with no sources still depends on who is sharing it.

- An installed anime extension""",
)

texto_changelog = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 251" not in texto_changelog:
    changelog.write_text(
        texto_changelog.rstrip("\n")
        + """

## INKVERSE pacote 251

Play do torrent mais rapido (pedido dele: "Pode
melhorar o play do torrent" / "Deixe a velocidade
mais rapido"). O motor TorrServer subia sem ajuste
nenhum, nos padroes dele; agora, uma vez por
abertura do app e antes de adicionar o torrent:
conexoes 25 -> 60, cache 64 MB -> 256 MB, preload
50% -> 10%, leitura adiantada 95% -> 100%, modo
responsivo ligado, sem limite de baixar/subir, DHT
ate 1000, desconexao 30s -> 60s e trackers publicos
14 -> 22. Espera dos metadados consultando a cada
0,8s (antes 3s) mostrando fontes, velocidade e
tempo na tela. MPV com cache maior so no stream do
torrent (demuxer 256 MiB, volta 64 MiB, 120s
adiantado); link direto e download iguais. Escolha
do arquivo sem sample/trailer/proof e index= so
valendo pra video. Doc novo
`docs/architecture/INKVERSE-TORRENT-RAPIDO-251.md`,
NOVIDADES anotado pt+en. Limite honesto: torrent
sem fontes nao tem conserto por pacote.
""",
        encoding="utf-8",
    )

print("Pacote 251 aplicado: torrent mais rapido.")
