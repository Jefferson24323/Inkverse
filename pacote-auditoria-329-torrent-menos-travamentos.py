# Pacote 329 - torrent com menos
# travamentos, do arquivo de outra
# ferramenta que ele mandou em
# 2027-01-01 22:39
# (pacote-torrent-menos-travamentos.py).
#
# Conferido contra o main: as quatro
# mudancas ainda nao existiam, nenhuma
# era repeticao do 251, 272, 302 ou da
# tela Torrent do 316. O arquivo nao
# sobe como veio: ele ancorava no topo
# do NOVIDADES.md, nao era idempotente
# e nao tinha gate. Entra so a
# diferenca, neste pacote numerado:
#
# 1) Envio no Wi-Fi ganha teto de
#    512 KB/s. Antes era sem teto
#    (pacote 302); envio sem teto pode
#    afogar a conexao e atrapalhar o
#    proprio download. Dados moveis
#    continuam em 128 KB/s.
# 2) Depois de pausar esperando peca,
#    o player junta 8s de video antes
#    de retomar, em vez de 2s: uma
#    pausa um pouco maior, menos
#    pausinhas seguidas.
# 3) O cache do MPV no torrent para
#    em 128 MiB (32 MiB pra tras),
#    igual ao stream comum; o motor
#    ja guarda o cache dele na memoria
#    e o MPV nao precisa repetir tudo
#    em aparelho com muita RAM.
#
# Limite honesto: torrent continua
# dependendo de fontes e da internet;
# 0 fontes por minutos e torrent morto,
# e nenhum ajuste cria fonte.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 328" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 328 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, ancora, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(ancora) != 1:
        print(f"Ancora nao unica em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, novo), encoding="utf-8")


API = "core/common/src/main/kotlin/eu/kanade/tachiyomi/torrentServer/TorrentServerApi.kt"
PLAYER = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"

# 1) Teto de envio tambem no Wi-Fi.
editar(
    API,
    "        // INKVERSE pacote 302: rede nao medida\n"
    "        // (Wi-Fi) sem teto de envio, pra nao\n"
    "        // estrangular a troca de pecas; dados\n"
    "        // moveis continuam limitados.\n"
    "        return if (medido != false) 128 else 0\n",
    "        // INKVERSE pacote 329: rede nao medida\n"
    "        // (Wi-Fi) com teto de envio de 512 KB/s;\n"
    "        // sem teto o envio pode afogar a conexao\n"
    "        // e atrapalhar o proprio download. Dados\n"
    "        // moveis continuam em 128 KB/s.\n"
    "        return if (medido != false) 128 else 512\n",
)

# 2) Cache do MPV no torrent com teto,
#    igual ao stream comum.
editar(
    PLAYER,
    "                // INKVERSE pacote 272: cache do MPV\n"
    "                // conforme a memoria do aparelho,\n"
    "                // igual ao cache do motor.\n"
    "                val cacheMb = TorrentServerApi.cacheTorrentMb(context)\n"
    "                opcoes += \"cache\" to \"yes\"\n"
    "                opcoes += \"demuxer-max-bytes\" to \"${cacheMb}MiB\"\n"
    "                opcoes += \"demuxer-max-back-bytes\" to \"${cacheMb / 4}MiB\"\n",
    "                // INKVERSE pacote 272: cache do MPV\n"
    "                // conforme a memoria do aparelho,\n"
    "                // igual ao cache do motor. Pacote\n"
    "                // 329: teto de 128 MiB (32 pra tras),\n"
    "                // igual ao stream comum, porque o\n"
    "                // motor ja guarda o cache dele.\n"
    "                val cacheMb = TorrentServerApi.cacheTorrentMb(context)\n"
    "                opcoes += \"cache\" to \"yes\"\n"
    "                opcoes += \"demuxer-max-bytes\" to \"${minOf(cacheMb, 128)}MiB\"\n"
    "                opcoes += \"demuxer-max-back-bytes\" to \"${minOf(cacheMb / 4, 32)}MiB\"\n",
)

# 3) Retomar juntando mais video antes,
#    pra nao pausar de novo logo em seguida.
editar(
    PLAYER,
    "                // INKVERSE pacote 302: nao espera\n"
    "                // encher o cache pra comecar a tocar\n"
    "                // e retoma com 2s depois de pausar\n"
    "                // esperando peca.\n"
    "                opcoes += \"cache-pause-initial\" to \"no\"\n"
    "                opcoes += \"cache-pause-wait\" to \"2\"\n",
    "                // INKVERSE pacote 302: nao espera\n"
    "                // encher o cache pra comecar a tocar.\n"
    "                // Pacote 329: depois de pausar\n"
    "                // esperando peca, junta 8s de video\n"
    "                // antes de retomar, pra nao pausar de\n"
    "                // novo logo em seguida.\n"
    "                opcoes += \"cache-pause-initial\" to \"no\"\n"
    "                opcoes += \"cache-pause-wait\" to \"8\"\n",
)

# 4) Doc do pacote.
doc = raiz / "docs/architecture/INKVERSE-TORRENT-MENOS-TRAVAMENTOS-329.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# Torrent com menos travamentos (329)\n"
        "\n"
        "Arquivo de outra ferramenta mandado por\n"
        "Jefferson em 2027-01-01 22:39\n"
        "(pacote-torrent-menos-travamentos.py),\n"
        "conferido contra o main: as quatro\n"
        "mudancas ainda nao existiam e nenhuma\n"
        "repetia os pacotes 251, 272, 302 ou a\n"
        "tela Torrent do 316. O arquivo nao subiu\n"
        "como veio (ancora no topo do\n"
        "NOVIDADES.md, sem idempotencia e sem\n"
        "gate); entrou so a diferenca, aqui.\n"
        "\n"
        "- Envio no Wi-Fi com teto de 512 KB/s\n"
        "  (antes sem teto, pacote 302); dados\n"
        "  moveis seguem em 128 KB/s. Envio sem\n"
        "  teto pode afogar a conexao e\n"
        "  atrapalhar o proprio download.\n"
        "- Depois de pausar esperando peca, o\n"
        "  player junta 8s de video antes de\n"
        "  retomar, em vez de 2s: menos pausas\n"
        "  seguidas, uma pausa um pouco maior.\n"
        "- Cache do MPV no torrent com teto de\n"
        "  128 MiB e 32 MiB pra tras, igual ao\n"
        "  stream comum; o motor ja guarda o\n"
        "  cache dele na memoria.\n"
        "\n"
        "Limite honesto: torrent continua\n"
        "dependendo de fontes e da internet dele;\n"
        "0 fontes por minutos e torrent morto e\n"
        "nenhum ajuste cria fonte.\n",
        encoding="utf-8",
    )

# 5) Novidades pra quem instala, pt+en,
#    com guarda em linha unica.
novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "Torrent com menos travamentos no meio do vídeo"
if guarda not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- " + guarda + ": o envio no Wi-Fi ganhou limite pra não afogar a conexão, o player junta mais vídeo antes de retomar depois de pausar esperando peça e o cache usa menos memória.\n",
        1,
    )
if "Torrent with fewer stutters during playback" not in texto:
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- Torrent with fewer stutters during playback: upload on Wi-Fi is now capped so it does not flood the connection, the player buffers more video before resuming after waiting for pieces, and the cache uses less memory.\n",
        1,
    )
texto = texto.replace("memória.\n\n\n", "memória.\n\n")
texto = texto.replace("memory.\n\n\n", "memory.\n\n")
novidades.write_text(texto, encoding="utf-8")

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 329" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 329\n"
        "- Torrent com menos travamentos, do\n"
        "  arquivo de outra ferramenta que ele\n"
        "  mandou em 2027-01-01 22:39, conferido\n"
        "  contra o main: as quatro mudancas\n"
        "  ainda nao existiam e o arquivo nao\n"
        "  subiu como veio. Envio no Wi-Fi com\n"
        "  teto de 512 KB/s (antes sem teto,\n"
        "  pacote 302; dados moveis seguem em\n"
        "  128), retomada depois de pausar\n"
        "  esperando peca juntando 8s de video\n"
        "  em vez de 2s, e cache do MPV no\n"
        "  torrent com teto de 128 MiB e 32 MiB\n"
        "  pra tras, igual ao stream comum.\n"
        "  Torrent continua dependendo de fontes\n"
        "  e da internet; 0 fontes e torrent\n"
        "  morto.\n",
        encoding="utf-8",
    )

print("Pacote 329 aplicado.")
