# Pacote 302 - torrent comeca antes (pedido dele:
# "Consegue deixa o play torrent carregar mais
# mais sem ter erro ele ta demorando uns 7 minutos
# pra carregar e a minha internet e muito rapida ou
# tenho que uma outro servidor torrent?").
# Onde os minutos se perdiam:
# - Adicionar e consultar o torrent usavam o
#   cliente longo (leitura 5 min, chamada 6 min):
#   uma chamada so podia segurar a tela por
#   minutos, sem progresso, antes mesmo da espera
#   dos metadados comecar a contar.
# - Preload de 10% de um cache de ate 256 MB =
#   ate ~25 MB baixados antes do primeiro quadro;
#   com poucas fontes isso e minutos, mesmo com
#   internet rapida (quem manda e quem envia).
# - Envio limitado a 1 MB/s mesmo no Wi-Fi:
#   torrent troca peca por peca, enviar pouco
#   pode baixar pouco de volta.
# O que muda, sem trocar o motor (nao precisa de
# outro servidor torrent: o TorrServer embutido e
# o mesmo dos apps de referencia):
# - Adicionar com prazo curto; se o motor demorar
#   a responder, segue consultando pelo hash do
#   magnet, mostrando fontes/velocidade na tela.
# - Consultas de estado pelo cliente rapido.
# - Preload 10% -> 2% do cache (comeca com
#   ~5 MB no aparelho forte; o resto enche
#   tocando, leitura adiantada continua 100%).
# - Conexoes 60 -> 100; DHT/PEX/UPnP/IPv6
#   ligados de forma explicita.
# - Envio sem teto em rede nao medida (Wi-Fi);
#   em dados moveis continua limitado.
# - MPV nao espera encher cache pra comecar
#   (cache-pause-initial=no) e retoma com 2s.
# Limite honesto: torrent com poucas fontes ou
# fontes lentas continua demorando; internet
# rapida nao cria fonte. A tela mostra fontes e
# velocidade pra ele conferir.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 301" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 301 ainda nao aplicado; abortando sem escrever.")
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


API = (
    "core/common/src/main/kotlin/eu/kanade/tachiyomi/"
    "torrentServer/TorrentServerApi.kt"
)
PLAYER = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"

# 1) Cliente medio: adicionar nao pode segurar a
#    tela por minutos numa chamada so.
editar(
    API,
    """    private val clienteLongo = OkHttpClient.Builder()
        .connectTimeout(30, TimeUnit.SECONDS)
        .readTimeout(5, TimeUnit.MINUTES)
        .callTimeout(6, TimeUnit.MINUTES)
        .build()
""",
    """    private val clienteLongo = OkHttpClient.Builder()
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
""",
)

# 2) Envio: sem teto no Wi-Fi, limitado nos dados
#    moveis. Enviar pouco pode baixar pouco.
editar(
    API,
    """        return if (medido != false) 64 else 1024
""",
    """        // INKVERSE pacote 302: rede nao medida
        // (Wi-Fi) sem teto de envio, pra nao
        // estrangular a troca de pecas; dados
        // moveis continuam limitados.
        return if (medido != false) 128 else 0
""",
)

# 3) Mais conexoes, preload bem menor e busca de
#    fontes ligada de forma explicita.
editar(
    API,
    """            novos["ConnectionsLimit"] = JsonPrimitive(60)
""",
    """            novos["ConnectionsLimit"] = JsonPrimitive(100)
""",
)
editar(
    API,
    """            novos["PreloadCache"] = JsonPrimitive(10)
""",
    """            // INKVERSE pacote 302: 2% do cache
            // antes de tocar (era 10%, ate ~25 MB
            // esperando o primeiro quadro). O
            // resto enche tocando.
            novos["PreloadCache"] = JsonPrimitive(2)
""",
)
editar(
    API,
    """            novos["ResponsiveMode"] = JsonPrimitive(true)
""",
    """            novos["ResponsiveMode"] = JsonPrimitive(true)
            // INKVERSE pacote 302: busca de fontes
            // ligada mesmo se um ajuste antigo tiver
            // desligado alguma via.
            novos["EnableIPv6"] = JsonPrimitive(true)
            novos["DisableDHT"] = JsonPrimitive(false)
            novos["DisablePEX"] = JsonPrimitive(false)
            novos["DisableUPNP"] = JsonPrimitive(false)
            novos["DisableTCP"] = JsonPrimitive(false)
            novos["DisableUTP"] = JsonPrimitive(false)
""",
)

# 4) postTorrents aceita o cliente da chamada:
#    consulta de estado nao usa mais o longo.
editar(
    API,
    """    private fun postTorrents(pedido: PedidoTorrent): String {
        val corpo = json.encodeToString(PedidoTorrent.serializer(), pedido)
            .toRequestBody("application/json".toMediaType())
        val requisicao = Request.Builder()
            .url("$HOST_URL/torrents")
            .post(corpo)
            .build()
        return clienteLongo.newCall(requisicao).execute().use { resposta ->
""",
    """    private fun postTorrents(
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
""",
)

# 5) Hash do magnet pra continuar a espera mesmo
#    se o adicionar demorar a responder.
editar(
    API,
    """    /**
     * Adiciona o torrent (magnet ou link .torrent) e espera os
""",
    """    // INKVERSE pacote 302: hash (btih) direto do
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
""",
)
editar(
    API,
    """        } else {
            decodificar(
                postTorrents(
                    PedidoTorrent(action = "add", link = limpo, title = titulo),
                ),
            )
        }
""",
    """        } else {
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
""",
)

# 6) Espera dos metadados: consulta rapida, de
#    meio em meio segundo, teto de ~3 minutos.
editar(
    API,
    """        while (torrent.fileStats.isNullOrEmpty() && tentativas < 150) {
            Thread.sleep(800)
            tentativas++
            torrent = runCatching {
                decodificar(
                    postTorrents(PedidoTorrent(action = "get", hash = hash)),
                )
            }.getOrDefault(torrent)
""",
    """        while (torrent.fileStats.isNullOrEmpty() && tentativas < 360) {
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
""",
)
editar(
    API,
    """                    tentativas * 800 / 1000,
""",
    """                    tentativas * 500 / 1000,
""",
)

# 7) Tracker repetido na lista padrao sai.
editar(
    API,
    """        "udp://public.popcorn-tracker.org:6969/announce",
        "udp://tracker.dler.org:6969/announce",
        "udp://tracker.srv00.com:6969/announce",
""",
    """        "udp://public.popcorn-tracker.org:6969/announce",
        "udp://tracker.srv00.com:6969/announce",
""",
)

# 8) MPV comeca sem esperar encher o cache e
#    retoma rapido depois de uma pausa de rede.
editar(
    PLAYER,
    """                opcoes += "cache-secs" to "120"
""",
    """                opcoes += "cache-secs" to "120"
                // INKVERSE pacote 302: nao espera
                // encher o cache pra comecar a tocar
                // e retoma com 2s depois de pausar
                // esperando peca.
                opcoes += "cache-pause-initial" to "no"
                opcoes += "cache-pause-wait" to "2"
""",
)

# Doc, CHANGELOG e NOVIDADES.
doc = raiz / "docs/architecture/INKVERSE-TORRENT-COMECA-ANTES-302.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Torrent comeca antes (pacote 302)\n\n"
        "Pedido do Jefferson: play de torrent demorando\n"
        "uns 7 minutos com internet rapida, e se\n"
        "precisa de outro servidor torrent. Nao\n"
        "precisa: o motor TorrServer embutido e o\n"
        "mesmo dos apps de referencia; o que segurava\n"
        "era espera do app, nao o servidor.\n\n"
        "Onde os minutos se perdiam: adicionar e\n"
        "consultar o torrent usavam o cliente longo\n"
        "(leitura 5 min, chamada 6 min), entao uma\n"
        "chamada so podia segurar a tela por minutos\n"
        "sem progresso; o preload era 10% de um cache\n"
        "de ate 256 MB, ate ~25 MB antes do primeiro\n"
        "quadro; e o envio era limitado a 1 MB/s\n"
        "mesmo no Wi-Fi, o que pode baixar pouco de\n"
        "volta na troca de pecas.\n\n"
        "Entrou: adicionar com prazo curto e, se o\n"
        "motor demorar, espera continua pelo hash do\n"
        "magnet mostrando fontes e velocidade;\n"
        "consultas de estado pelo cliente rapido, de\n"
        "meio em meio segundo; preload 2% do cache;\n"
        "conexoes 60 -> 100; DHT/PEX/UPnP/IPv6/TCP/\n"
        "UTP ligados de forma explicita; envio sem\n"
        "teto em rede nao medida e limitado nos dados\n"
        "moveis; MPV sem esperar encher o cache pra\n"
        "comecar (cache-pause-initial=no,\n"
        "cache-pause-wait=2); tracker repetido fora\n"
        "da lista padrao. A tela Torrent completa\n"
        "(ligar/desligar, porta, proxy) continua na\n"
        "fila do pacote 298, sem duplicar.\n\n"
        "Limite honesto: torrent depende de quem esta\n"
        "enviando. Poucas fontes ou fontes lentas\n"
        "continuam demorando mesmo com internet\n"
        "rapida; a tela de espera mostra fontes,\n"
        "completas e velocidade pra conferir. Se\n"
        "mostrar 0 fontes por minutos, o torrent esta\n"
        "morto ou quase, e outro servidor do mesmo\n"
        "episodio resolve mais que qualquer ajuste.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 302" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 302\n"
        "- Play de torrent demorando minutos com\n"
        "  internet rapida. Adicionar/consultar\n"
        "  usavam o cliente longo (uma chamada podia\n"
        "  segurar a tela por minutos sem progresso),\n"
        "  preload era 10% de ate 256 MB antes do\n"
        "  primeiro quadro e o envio era limitado\n"
        "  mesmo no Wi-Fi. Agora adicionar tem prazo\n"
        "  curto e a espera segue pelo hash do magnet\n"
        "  com fontes/velocidade na tela, consultas\n"
        "  sao rapidas, preload e 2%, conexoes 100,\n"
        "  busca de fontes ligada, envio sem teto no\n"
        "  Wi-Fi e o MPV comeca sem encher o cache.\n"
        "  Sem trocar o motor: nao precisa de outro\n"
        "  servidor torrent.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "- O episodio por torrent comeca a tocar bem antes."
if guarda not in texto:
    novidades.write_text(
        texto.rstrip() + "\n\n" + guarda + "\n"
        "  Antes o app podia ficar minutos esperando\n"
        "  antes do primeiro quadro, mesmo com\n"
        "  internet rapida. Agora ele conecta nas\n"
        "  fontes mais rapido, mostra quantas achou\n"
        "  e a velocidade enquanto carrega, e comeca\n"
        "  a tocar com bem menos espera. Torrent com\n"
        "  poucas fontes continua dependendo de quem\n"
        "  esta compartilhando.\n"
        "- Torrent episodes now start playing much sooner.\n"
        "  Before, the app could wait minutes before\n"
        "  the first frame, even on fast internet. Now\n"
        "  it reaches sources faster, shows how many\n"
        "  it found and the speed while loading, and\n"
        "  starts playing with far less waiting. A\n"
        "  torrent with few sources still depends on\n"
        "  who is sharing it.\n",
        encoding="utf-8",
    )

print("Pacote 302 aplicado.")
