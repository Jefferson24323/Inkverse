#!/usr/bin/env python3
# INKVERSE pacote 272: torrent conforme a memoria
# do aparelho e com envio limitado.
# Arquivo dele de outra ferramenta
# (pacote-torrent-memoria-envio.py, 2027-01-01),
# conferido contra o main atual e adaptado, nunca
# subido como veio. O que ja existia nao se refaz:
# velocidade do torrent do pacote 251 (conexoes,
# preload, trackers, espera viva) e cache de
# stream do 270 ficam como estao. O novo: cache do
# motor e do MPV pelo tamanho da RAM (64/128/256
# MB em vez de 256 fixo), envio limitado (64 KB/s
# em rede medida, 1024 KB/s fora dela; baixar sem
# teto) e reaplicacao quando a rede muda, so sem
# torrent ativo. Reforcos sobre o original: a
# checagem de torrent ativo usa o cliente rapido
# (o original usava o cliente longo, de minutos,
# e podia segurar a subida do motor), leitura de
# rede/memoria falha macio sem derrubar o player
# e trackers so entram na primeira aplicacao, pra
# reaplicar nao duplicar tracker no motor.
# Sobre o 271, sem desfazer pacote anterior.
# Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — torrent: memoria e envio (pacote 272)

Arquivo do Jefferson de outra ferramenta
(`pacote-torrent-memoria-envio.py`, 2027-01-01),
conferido contra o codigo atual e adaptado no
padrao da casa, nunca subido como veio. Copia
datada guardada em
`workspace/inkverse/repo-zip/pacote-torrent-memoria-envio-2027-01-01.py`.

## O que o arquivo propunha

- Cache do torrent conforme a RAM do aparelho:
  aparelho fraco ou com menos de ~4,5 GB usa
  64 MB, ate ~6,5 GB usa 128 MB, acima disso
  256 MB — valendo pro motor (CacheSize) e pro
  cache do MPV no stream do torrent (demuxer,
  com um quarto pra voltar).
- Envio (upload) limitado: 64 KB/s em rede
  medida (dados moveis), 1024 KB/s fora dela.
  Baixar continua sem teto. Unidade conferida:
  UploadRateLimit do TorrServer e KB/s, 0 e sem
  limite.
- Reaplicar os ajustes quando o limite muda
  (trocou de rede), so quando nao ha torrent
  ativo, pra nao derrubar torrent tocando.

## O que ja existia (nao se refaz)

- Pacote 251: conexoes 25 para 60, cache fixo
  de 256 MB, preload 10%, leitura adiantada
  100%, trackers 14 para 22, espera viva com
  fontes/velocidade, MPV com cache 256/64 MiB
  so no torrent. Este pacote so troca o tamanho
  fixo pelo tamanho conforme a RAM; o resto do
  251 fica igual.
- Pacote 270: cache de stream comum/HLS
  (128 MiB) e pulo sem travar; nao mexido.
- Permissao ACCESS_NETWORK_STATE ja existe no
  manifesto e isActiveNetworkMetered ja e usado
  no contador de dados moveis.

## Adaptacoes sobre o original

- A checagem "sem torrent ativo" do original
  usava o cliente longo (leitura de 5 minutos,
  teto de 6): motor travado seguraria a subida
  por minutos. Aqui ela usa o cliente rapido
  (teto de 3 segundos) e aceita lista vazia,
  `null` ou corpo vazio como "sem torrent".
- Leitura de rede e de memoria com falha macia:
  se o sistema nao responder, vale o limite
  conservador (64 KB/s) e o cache do meio
  (128 MB), sem derrubar o player.
- Trackers padrao e extras so entram na
  primeira aplicacao; reaplicar por troca de
  rede nao duplica tracker no motor.
- Comentarios em `//`, no padrao da casa.

## Limites honestos

- Limitar o envio economiza dados moveis e nao
  satura a subida da conexao, mas torrent vive
  de troca entre fontes: em fonte fraca, enviar
  menos pode baixar um pouco mais devagar. O
  teto no Wi-Fi (1 MB/s) e generoso de
  proposito.
- Aparelho com RAM de sobra continua com
  256 MB, igual ao pacote 251; a mudanca so
  alivia aparelho com menos memoria.
- A reaplicacao acontece na proxima subida do
  motor sem torrent ativo; torrent tocando nao
  e interrompido pra trocar o limite.
"""

CHANGELOG = """
## INKVERSE pacote 272
- Torrent conforme a memoria do aparelho e com
  envio limitado, do arquivo dele de outra
  ferramenta conferido e adaptado: cache do
  motor e do MPV 64/128/256 MB pela RAM (antes
  256 fixo do pacote 251), envio 64 KB/s em
  rede medida e 1024 KB/s fora dela (baixar sem
  teto), reaplicacao ao trocar de rede so sem
  torrent ativo, checagem com cliente rapido e
  leitura de rede/memoria com falha macia.
"""

NOV_PT = "- O torrent ficou mais leve em celular com\n  menos memoria e gasta menos dados moveis:\n  o cache se ajusta ao aparelho e o envio fica\n  limitado nos dados moveis.\n"
NOV_EN = "- Torrents got lighter on phones with less\n  memory and use less mobile data: the cache\n  adapts to the device and uploading stays\n  limited on mobile data.\n"

RAIZ = pathlib.Path.cwd()
GATE = RAIZ / "docs/architecture/INKVERSE-VELOCIDADE-271.md"
if not GATE.exists():
    print("Pacote 271 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


def trocar(caminho, antigo, novo, marca):
    texto = ler(caminho)
    if marca in texto:
        return
    if texto.count(antigo) != 1:
        print("Ancora nao unica ou ausente em " + caminho)
        sys.exit(1)
    gravar(caminho, texto.replace(antigo, novo, 1))


API = (
    "core/common/src/main/kotlin/eu/kanade/tachiyomi/"
    "torrentServer/TorrentServerApi.kt"
)
PLAYER = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"

# 1. Imports novos, na ordem da casa.
trocar(
    API,
    "import android.content.Context\n",
    "import android.app.ActivityManager\n"
    "import android.content.Context\n"
    "import android.net.ConnectivityManager\n",
    "import android.app.ActivityManager",
)

# 2. Cache pela RAM, limite de envio pela rede e
# checagem de torrent ativo com cliente rapido.
trocar(
    API,
    """    @Volatile
    private var ajustesRapidosAplicados = false
""",
    """    @Volatile
    private var ajustesRapidosAplicados = false

    @Volatile
    private var envioAplicado = -1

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
        return if (medido != false) 64 else 1024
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
""",
    "fun cacheTorrentMb",
)

# 3. Reaplicar quando o limite de envio muda
# (trocou de rede), so sem torrent ativo.
trocar(
    API,
    """    private fun aplicarAjustesRapidos() {
        if (ajustesRapidosAplicados) return
""",
    """    private fun aplicarAjustesRapidos() {
        val envio = limiteEnvioKb()
        if (ajustesRapidosAplicados &&
            (envio == envioAplicado || !semTorrentAtivo())
        ) {
            return
        }
        val primeiraVez = !ajustesRapidosAplicados
""",
    "val envio = limiteEnvioKb()",
)

# 4. Trackers so na primeira aplicacao, pra
# reaplicar nao duplicar tracker no motor.
trocar(
    API,
    """        runCatching {
            torrServer.TorrServer.addTrackers(TRACKERS_PADRAO)
        }
""",
    """        if (primeiraVez) {
            runCatching {
                torrServer.TorrServer.addTrackers(TRACKERS_PADRAO)
            }
        }
""",
    "primeiraVez) {\n            runCatching {\n                torrServer",
)
trocar(
    API,
    """        runCatching {
            val extras = contextoApp
""",
    """        if (primeiraVez) {
            runCatching {
                val extras = contextoApp
""",
    "primeiraVez) {\n            runCatching {\n                val extras",
)
trocar(
    API,
    """            if (extras.isNotEmpty()) {
                torrServer.TorrServer.addTrackers(
                    extras.joinToString(",\\n"),
                )
            }
        }
        val aplicou = runCatching {
""",
    """                if (extras.isNotEmpty()) {
                    torrServer.TorrServer.addTrackers(
                        extras.joinToString(",\\n"),
                    )
                }
            }
        }
        val aplicou = runCatching {
""",
    "                if (extras.isNotEmpty()) {",
)

# 5. Cache do motor conforme a RAM.
trocar(
    API,
    '            novos["CacheSize"] = JsonPrimitive(256L * 1024 * 1024)\n',
    "            // INKVERSE pacote 272: tamanho conforme\n"
    "            // a memoria do aparelho (64/128/256 MB).\n"
    '            novos["CacheSize"] = JsonPrimitive(\n'
    "                cacheTorrentMb(contextoApp) * 1024L * 1024,\n"
    "            )\n",
    "cacheTorrentMb(contextoApp)",
)

# 6. Envio limitado, baixar sem teto.
trocar(
    API,
    "            // Sem teto de velocidade de baixar/subir.\n",
    "            // Baixar sem teto; enviar com limite,\n"
    "            // menor ainda em dados moveis (272).\n",
    "enviar com limite",
)
trocar(
    API,
    '            novos["UploadRateLimit"] = JsonPrimitive(0)\n',
    '            novos["UploadRateLimit"] = JsonPrimitive(envio)\n',
    "JsonPrimitive(envio)",
)

# 7. Lembrar o limite aplicado.
trocar(
    API,
    """        if (aplicou) {
            ajustesRapidosAplicados = true
        }
""",
    """        if (aplicou) {
            ajustesRapidosAplicados = true
            envioAplicado = envio
        }
""",
    "envioAplicado = envio",
)

# 8. Cache do MPV no torrent conforme a RAM.
trocar(
    PLAYER,
    """                opcoes += "cache" to "yes"
                opcoes += "demuxer-max-bytes" to "256MiB"
                opcoes += "demuxer-max-back-bytes" to "64MiB"
""",
    """                // INKVERSE pacote 272: cache do MPV
                // conforme a memoria do aparelho,
                // igual ao cache do motor.
                val cacheMb = TorrentServerApi.cacheTorrentMb(context)
                opcoes += "cache" to "yes"
                opcoes += "demuxer-max-bytes" to "${cacheMb}MiB"
                opcoes += "demuxer-max-back-bytes" to "${cacheMb / 4}MiB"
""",
    "cacheTorrentMb(context)",
)

# 9. Doc, CHANGELOG e NOVIDADES com guarda, sem
# ancorar no topo mutavel (licao da correcao 253).
gravar(
    "docs/architecture/INKVERSE-TORRENT-MEMORIA-ENVIO-272.md",
    DOC,
)
if "## INKVERSE pacote 272" not in ler("CHANGELOG.md"):
    gravar("CHANGELOG.md", ler("CHANGELOG.md").rstrip() + "\n" + CHANGELOG)
novidades = ler("NOVIDADES.md")
if "gasta menos dados moveis" not in novidades:
    novidades = novidades.replace(
        "## Português\n", "## Português\n\n" + NOV_PT, 1,
    )
if "use less mobile data" not in novidades:
    novidades = novidades.replace(
        "## English\n", "## English\n\n" + NOV_EN, 1,
    )
gravar("NOVIDADES.md", novidades)

print("Pacote 272 aplicado.")
