#!/usr/bin/env python3
# INKVERSE pacote 270: pular no player nao trava.
# Relato dele de 2027-01-01: "E quando do o play e
# vou pular o play trava" (sem dizer toque duplo,
# barra, +85s, pular abertura ou setas, nem a
# fonte). Caminho inteiro conferido: todos os
# pulos mandavam o seek direto pro MPV na thread
# da tela, sem estado de "buscando o ponto", sem
# prazo e sem volta — ponto sem dado (stream,
# HLS, servidor local, torrent sem peca no ponto
# novo) congelava o quadro sem aviso, e toque
# repetido enfileirava seek em cima de seek.
# Correcao: todo pulo passa por um caminho so,
# fora da thread da tela, com toques seguidos
# juntados num destino so, posicao e carregando
# na hora, prazo de 15s e volta pro ponto de
# antes se o destino nao carregar. Sobre o 269,
# sem desfazer pacote anterior. Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — pular no player nao trava (pacote 270)

Relato do Jefferson em 2027-01-01: "E quando do o
play e vou pular o play trava". Ele nao disse se
era toque duplo, arrastar a barra, +85s, pular
abertura ou setas de 10s, nem qual fonte/servidor,
entao o caminho inteiro do seek foi conferido.

## Onde travava

- Todo pulo (toque duplo, setas, +85s, barra,
  capitulos, pular abertura/encerramento, busca
  horizontal, input.conf, controles de midia,
  pulo guardado da abertura e pular filler)
  mandava o seek direto pro MPV na thread da
  tela (`motor.command("seek", ...)` ou
  `setPropertyDouble("time-pos", ...)`), que pode
  esperar o nucleo/demuxer bem quando o ponto
  novo ainda nao tem dado.
- Nao existia estado de "buscando o ponto": o
  carregando so vinha de `paused-for-cache` ou
  duracao ainda desconhecida, e a posicao na
  barra nao andava ate o MPV responder — quadro
  congelado sem aviso, parecendo travamento.
- Nao existia prazo nem volta: seek pra ponto
  sem dado (stream/HLS lento, servidor local,
  torrent sem peca no ponto novo) podia ficar
  esperando pra sempre. O erro de 30s so valia
  pra abertura, com duracao desconhecida.
- Toque repetido enfileirava um seek relativo
  em cima do outro, cada um esperando o
  anterior, em vez de juntar num destino so.
- O salvamento periodico lia a posicao do MPV
  durante o pulo e podia gravar o destino ainda
  nao carregado como posicao pra retomar.
- Cache maior do MPV so existia no torrent
  (pacote 251); stream comum/HLS ficava no
  padrao pequeno, entao pular pra frente quase
  sempre caia fora do que ja tinha baixado.
- A miniatura da barra ja rodava fora da thread
  da tela e descartava pedido velho (pacote 65),
  mas o pedido em andamento continuava disputando
  rede com o seek ao soltar a barra.

## O que a correcao muda

- Caminho unico `executarPulo`: todo pulo do
  celular passa por ele (TV/Cast continua como
  estava). O comando pro MPV roda fora da thread
  da tela, com respiro de 120ms: toques seguidos
  (dois toques, setas, +85s) juntam num destino
  so, a partir do destino anterior, sem
  enfileirar seek em cima de seek.
- Resposta na hora: a posicao na barra anda pro
  destino no toque e, se o ponto demorar mais de
  600ms pra carregar, aparece o carregando —
  tela e controles continuam respondendo, da pra
  pular de novo, pausar ou voltar no meio.
- Prazo de 15s por pulo, conferido no ciclo de
  estado que ja existia: chegou perto do destino
  e saiu do cache, acabou. Nao carregou, volta
  sozinho pro ponto de onde ele pulou, com aviso
  "Nao consegui pular pra esse ponto. Voltei pra
  onde estava."; se nem a volta carregar em
  outro prazo, aviso pra tentar de novo ou
  trocar de servidor/qualidade no HQ, sem tela
  de erro e sem congelar.
- Durante o pulo, o salvamento grava a posicao
  de antes, nunca o destino nao carregado.
- Stream comum/HLS/servidor local ganha cache
  do MPV (128MiB, volta de 32MiB, 60s de leitura
  adiantada); torrent mantem o maior do 251 e
  arquivo baixado fica como estava.
- Soltar a barra invalida a miniatura em
  andamento, pra rede ir pro seek.

Limite honesto: ponto que a fonte/servidor nao
entrega (torrent sem peca, segmento que nao vem)
continua nao tocando naquele ponto — agora com
carregando, prazo e volta, em vez de congelar.
"""

CHANGELOG = """
## INKVERSE pacote 270
- Pular no player nao trava: todo seek (toque
  duplo, setas, +85s, barra, capitulos, pular
  abertura, busca horizontal, midia) passa por
  um caminho so, fora da thread da tela, com
  toques seguidos juntados num destino, posicao
  e carregando na hora, prazo de 15s e volta pro
  ponto de antes se o destino nao carregar;
  salvamento durante o pulo grava a posicao de
  antes; stream/HLS ganha cache maior no MPV.
"""

NOV_PT = "- Pular no episodio nao trava mais o player:\n  a posicao anda na hora, aparece carregando\n  se o ponto novo demorar, e se ele nao\n  carregar o episodio volta pra onde estava,\n  com aviso, em vez de congelar.\n"
NOV_EN = "- Skipping in the episode no longer freezes\n  the player: the position moves right away,\n  loading shows if the new point takes a\n  while, and if it does not load the episode\n  returns to where it was, with a notice,\n  instead of freezing.\n"

RAIZ = pathlib.Path.cwd()
GATE = RAIZ / "docs/architecture/INKVERSE-FONTE-NAO-TRAVA-269.md"
if not GATE.exists():
    print("Pacote 269 ainda nao aplicado; abortando sem escrever.")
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


PLAYER = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
    "PlayerActivity.kt"
)

# 1. Import do Job, na ordem da casa.
trocar(
    PLAYER,
    "import kotlinx.coroutines.Dispatchers\n"
    "import kotlinx.coroutines.delay\n",
    "import kotlinx.coroutines.Dispatchers\n"
    "import kotlinx.coroutines.Job\n"
    "import kotlinx.coroutines.delay\n",
    "import kotlinx.coroutines.Job",
)

# 2. Estado do pulo em andamento, junto do pulo
# pendente da abertura.
trocar(
    PLAYER,
    "    var puloPendenteSeg by remember { mutableStateOf(0) }\n",
    "    var puloPendenteSeg by remember { mutableStateOf(0) }\n"
    "    // INKVERSE pacote 270: pulo em andamento.\n"
    "    // destinoPuloMs e pra onde ele pulou,\n"
    "    // posicaoAntesPuloMs e de onde saiu (pra\n"
    "    // voltar se o ponto nao carregar e pra nao\n"
    "    // salvar destino nao carregado), inicioPuloMs\n"
    "    // marca o prazo e voltandoDoPulo distingue a\n"
    "    // volta automatica do pulo dele.\n"
    "    var buscandoPulo by remember { mutableStateOf(false) }\n"
    "    var destinoPuloMs by remember { mutableLongStateOf(0L) }\n"
    "    var posicaoAntesPuloMs by remember {\n"
    "        mutableLongStateOf(0L)\n"
    "    }\n"
    "    var inicioPuloMs by remember { mutableLongStateOf(0L) }\n"
    "    var voltandoDoPulo by remember { mutableStateOf(false) }\n"
    "    var trabalhoPulo by remember { mutableStateOf<Job?>(null) }\n",
    "buscandoPulo",
)

# 3. Salvamento durante o pulo grava a posicao de
# antes, nunca o destino ainda nao carregado.
trocar(
    PLAYER,
    "        } else {\n"
    "            runCatching {\n"
    "                salvarPosicao(context, uri, motor, animeId, episodioId)\n"
    "            }\n"
    "        }\n",
    "        } else if (buscandoPulo) {\n"
    "            // INKVERSE pacote 270: no meio do pulo,\n"
    "            // salva de onde ele saiu; o destino so\n"
    "            // vira posicao depois de carregar.\n"
    "            runCatching {\n"
    "                salvarPosicaoValores(\n"
    "                    context,\n"
    "                    uri,\n"
    "                    posicaoAntesPuloMs,\n"
    "                    duracaoMs,\n"
    "                    animeId,\n"
    "                    episodioId,\n"
    "                )\n"
    "            }\n"
    "        } else {\n"
    "            runCatching {\n"
    "                salvarPosicao(context, uri, motor, animeId, episodioId)\n"
    "            }\n"
    "        }\n",
    "no meio do pulo",
)

# 4. Caminho unico do pulo: buscarParaSegundos
# (barra, capitulos, pular abertura) passa por
# executarPulo, fora da thread da tela, juntando
# toques seguidos num destino so.
trocar(
    PLAYER,
    "    // Buscar pra um tempo em segundos, na TV ou no\n"
    "    // celular, conforme onde o episodio esta tocando.\n"
    "    fun buscarParaSegundos(segundos: Double) {\n"
    "        if (castAtivo) {\n"
    "            controladorCast.buscar((segundos * 1000).toLong())\n"
    "        } else {\n"
    "            runCatching {\n"
    "                motor.setPropertyDouble(\"time-pos\", segundos)\n"
    "            }\n"
    "        }\n"
    "    }\n",
    "    // INKVERSE pacote 270: caminho unico de todo\n"
    "    // pulo no celular. A posicao anda na hora, o\n"
    "    // comando pro MPV roda fora da thread da tela\n"
    "    // e toques seguidos juntam num destino so\n"
    "    // (o respiro de 120ms cancela o pedido\n"
    "    // anterior), em vez de enfileirar seek em\n"
    "    // cima de seek esperando o demuxer. O prazo\n"
    "    // e a volta ficam no ciclo de estado.\n"
    "    fun executarPulo(destinoMs: Long, voltando: Boolean = false) {\n"
    "        if (destruido || duracaoMs <= 0) return\n"
    "        val destino = destinoMs.coerceIn(0L, duracaoMs)\n"
    "        if (!buscandoPulo && !voltando) {\n"
    "            posicaoAntesPuloMs = posicaoMs\n"
    "        }\n"
    "        voltandoDoPulo = voltando\n"
    "        buscandoPulo = true\n"
    "        destinoPuloMs = destino\n"
    "        inicioPuloMs = System.currentTimeMillis()\n"
    "        posicaoMs = destino\n"
    "        // A miniatura da barra nao disputa rede com\n"
    "        // o seek ao soltar o dedo.\n"
    "        extratorMiniatura.novoPedido()\n"
    "        trabalhoPulo?.cancel()\n"
    "        trabalhoPulo = escopoTroca.launch {\n"
    "            delay(120)\n"
    "            withContext(Dispatchers.IO) {\n"
    "                if (!destruido) {\n"
    "                    runCatching {\n"
    "                        motor.command(\n"
    "                            \"seek\",\n"
    "                            (destino / 1000.0).toString(),\n"
    "                            \"absolute\",\n"
    "                        )\n"
    "                    }\n"
    "                }\n"
    "            }\n"
    "        }\n"
    "    }\n"
    "\n"
    "    // Buscar pra um tempo em segundos, na TV ou no\n"
    "    // celular, conforme onde o episodio esta tocando.\n"
    "    fun buscarParaSegundos(segundos: Double) {\n"
    "        if (castAtivo) {\n"
    "            controladorCast.buscar((segundos * 1000).toLong())\n"
    "        } else {\n"
    "            executarPulo((segundos * 1000).toLong())\n"
    "        }\n"
    "    }\n",
    "fun executarPulo",
)

# 5. Cache maior tambem no stream comum/HLS/
# servidor local; torrent mantem o do 251.
trocar(
    PLAYER,
    "            if (ehTorrent) {\n"
    "                opcoes += \"cache\" to \"yes\"\n"
    "                opcoes += \"demuxer-max-bytes\" to \"256MiB\"\n"
    "                opcoes += \"demuxer-max-back-bytes\" to \"64MiB\"\n"
    "                opcoes += \"demuxer-readahead-secs\" to \"120\"\n"
    "                opcoes += \"cache-secs\" to \"120\"\n"
    "            }\n",
    "            if (ehTorrent) {\n"
    "                opcoes += \"cache\" to \"yes\"\n"
    "                opcoes += \"demuxer-max-bytes\" to \"256MiB\"\n"
    "                opcoes += \"demuxer-max-back-bytes\" to \"64MiB\"\n"
    "                opcoes += \"demuxer-readahead-secs\" to \"120\"\n"
    "                opcoes += \"cache-secs\" to \"120\"\n"
    "            } else if (caminho.startsWith(\"http\")) {\n"
    "                // INKVERSE pacote 270: stream comum,\n"
    "                // HLS e servidor local com cache maior\n"
    "                // no MPV, pra pular pra frente e pra\n"
    "                // tras cair mais vezes no que ja\n"
    "                // baixou. Arquivo baixado fica como\n"
    "                // estava.\n"
    "                opcoes += \"cache\" to \"yes\"\n"
    "                opcoes += \"demuxer-max-bytes\" to \"128MiB\"\n"
    "                opcoes += \"demuxer-max-back-bytes\" to \"32MiB\"\n"
    "                opcoes += \"demuxer-readahead-secs\" to \"60\"\n"
    "                opcoes += \"cache-secs\" to \"60\"\n"
    "            }\n",
    "stream comum,",
)

# 6. Pulo guardado da abertura pelo caminho unico.
trocar(
    PLAYER,
    "                    if (!castAtivo && puloPendenteSeg != 0) {\n"
    "                        val pulo = puloPendenteSeg\n"
    "                        puloPendenteSeg = 0\n"
    "                        runCatching {\n"
    "                            motor.command(\n"
    "                                \"seek\",\n"
    "                                pulo.toString(),\n"
    "                                \"relative\",\n"
    "                            )\n"
    "                        }\n"
    "                    }\n",
    "                    if (!castAtivo && puloPendenteSeg != 0) {\n"
    "                        val pulo = puloPendenteSeg\n"
    "                        puloPendenteSeg = 0\n"
    "                        executarPulo(posicaoMs + pulo * 1000L)\n"
    "                    }\n",
    "executarPulo(posicaoMs + pulo",
)

# 7. Prazo do pulo e carregando no ciclo de
# estado: chegou, acabou; nao carregou em 15s,
# volta pro ponto de antes com aviso; nem a
# volta carregou, avisa sem congelar.
trocar(
    PLAYER,
    "                carregando = leitura.pausadoCache ||\n"
    "                    (duracaoMs <= 0 && erroPlayer == null)\n",
    "                // INKVERSE pacote 270: prazo do pulo.\n"
    "                // Chegou perto do destino e saiu do\n"
    "                // cache, o pulo acabou. Passou de 15s\n"
    "                // sem carregar, volta pro ponto de\n"
    "                // antes com aviso; se nem a volta\n"
    "                // carregar, avisa e destrava, sem tela\n"
    "                // de erro nem quadro congelado.\n"
    "                if (buscandoPulo && !castAtivo) {\n"
    "                    val distanciaPulo =\n"
    "                        kotlin.math.abs(posicaoMs - destinoPuloMs)\n"
    "                    if (!leitura.pausadoCache &&\n"
    "                        distanciaPulo <= 4000\n"
    "                    ) {\n"
    "                        buscandoPulo = false\n"
    "                        voltandoDoPulo = false\n"
    "                    } else if (\n"
    "                        System.currentTimeMillis() -\n"
    "                        inicioPuloMs > 15_000\n"
    "                    ) {\n"
    "                        if (!voltandoDoPulo &&\n"
    "                            posicaoAntesPuloMs != destinoPuloMs\n"
    "                        ) {\n"
    "                            aviso = context.stringResource(\n"
    "                                MR.strings.ink_pulo_nao_carregou_voltei,\n"
    "                            )\n"
    "                            mostrarControles()\n"
    "                            executarPulo(\n"
    "                                posicaoAntesPuloMs,\n"
    "                                voltando = true,\n"
    "                            )\n"
    "                        } else {\n"
    "                            buscandoPulo = false\n"
    "                            voltandoDoPulo = false\n"
    "                            aviso = context.stringResource(\n"
    "                                MR.strings.ink_pulo_nao_carregou,\n"
    "                            )\n"
    "                            mostrarControles()\n"
    "                        }\n"
    "                    }\n"
    "                }\n"
    "                carregando = leitura.pausadoCache ||\n"
    "                    (\n"
    "                        buscandoPulo &&\n"
    "                            System.currentTimeMillis() -\n"
    "                            inicioPuloMs > 600\n"
    "                        ) ||\n"
    "                    (duracaoMs <= 0 && erroPlayer == null)\n",
    "prazo do pulo",
)

# 8. Pular filler pelo caminho unico.
trocar(
    PLAYER,
    "                        if (proximo != null) {\n"
    "                            runCatching {\n"
    "                                motor.command(\n"
    "                                    \"seek\",\n"
    "                                    proximo.tempoSeg.toString(),\n"
    "                                    \"absolute\",\n"
    "                                )\n"
    "                            }\n"
    "                            aviso = \"Filler/recap pulado\"\n"
    "                        }\n",
    "                        if (proximo != null) {\n"
    "                            executarPulo(\n"
    "                                (proximo.tempoSeg * 1000).toLong(),\n"
    "                            )\n"
    "                            aviso = \"Filler/recap pulado\"\n"
    "                        }\n",
    "executarPulo(\n                                (proximo.tempoSeg",
)

# 9. Pular relativo (toque duplo, setas, +85s,
# busca horizontal, midia) a partir do destino
# do pulo em andamento, juntando os toques.
trocar(
    PLAYER,
    "        runCatching { motor.command(\"seek\", segundos.toString(), \"relative\") }\n"
    "        aviso = if (segundos > 0) \"+${segundos}s\" else \"${segundos}s\"\n"
    "        mostrarControles()\n"
    "    }\n",
    "        // INKVERSE pacote 270: a partir do destino\n"
    "        // do pulo em andamento, pra toque seguido\n"
    "        // somar no mesmo destino em vez de\n"
    "        // enfileirar seek relativo no MPV.\n"
    "        val basePulo = if (buscandoPulo) {\n"
    "            destinoPuloMs\n"
    "        } else {\n"
    "            posicaoMs\n"
    "        }\n"
    "        executarPulo(basePulo + segundos * 1000L)\n"
    "        aviso = if (segundos > 0) \"+${segundos}s\" else \"${segundos}s\"\n"
    "        mostrarControles()\n"
    "    }\n",
    "basePulo",
)

# 10. Buscar pelos controles de midia pelo
# caminho unico.
trocar(
    PLAYER,
    "            } else {\n"
    "                runCatching {\n"
    "                    motor.command(\n"
    "                        \"seek\",\n"
    "                        (destino / 1000.0).toString(),\n"
    "                        \"absolute\",\n"
    "                    )\n"
    "                }\n"
    "            }\n"
    "            posicaoMs = destino\n",
    "            } else {\n"
    "                executarPulo(destino)\n"
    "            }\n"
    "            posicaoMs = destino\n",
    "executarPulo(destino)",
)

# 11. Seek absoluto do input.conf pelo caminho
# unico.
trocar(
    PLAYER,
    "                    if (partes.getOrNull(2) == \"absolute\") {\n"
    "                        motor.command(\n"
    "                            \"seek\",\n"
    "                            segundos.toString(),\n"
    "                            \"absolute\",\n"
    "                        )\n"
    "                    } else {\n",
    "                    if (partes.getOrNull(2) == \"absolute\") {\n"
    "                        executarPulo(segundos * 1000L)\n"
    "                    } else {\n",
    "executarPulo(segundos * 1000L)",
)

# 12. Textos novos nos tres idiomas, junto do
# carregando.
trocar(
    "i18n/src/commonMain/moko-resources/base/strings.xml",
    '    <string name="ink_carregando">Loading...</string>\n',
    '    <string name="ink_carregando">Loading...</string>\n'
    '    <string name="ink_pulo_nao_carregou_voltei">Could not skip to that point. Returned to where you were.</string>\n'
    '    <string name="ink_pulo_nao_carregou">That point did not load. Try again or pick another server/quality on HQ.</string>\n',
    "ink_pulo_nao_carregou_voltei",
)
for idioma in ("pt-rBR", "pt"):
    trocar(
        "i18n/src/commonMain/moko-resources/" + idioma + "/strings.xml",
        '    <string name="ink_carregando">Carregando...</string>\n',
        '    <string name="ink_carregando">Carregando...</string>\n'
        '    <string name="ink_pulo_nao_carregou_voltei">Não consegui pular pra esse ponto. Voltei pra onde estava.</string>\n'
        '    <string name="ink_pulo_nao_carregou">Esse ponto não carregou. Tente de novo ou escolha outro servidor/qualidade no HQ.</string>\n',
        "ink_pulo_nao_carregou_voltei",
    )

# 13. Doc, CHANGELOG e NOVIDADES com guarda, sem
# ancorar no topo mutavel (licao da correcao 253).
gravar(
    "docs/architecture/INKVERSE-PULO-NAO-TRAVA-270.md",
    DOC,
)
if "## INKVERSE pacote 270" not in ler("CHANGELOG.md"):
    gravar("CHANGELOG.md", ler("CHANGELOG.md").rstrip() + "\n" + CHANGELOG)
novidades = ler("NOVIDADES.md")
if "nao trava mais o player" not in novidades:
    novidades = novidades.replace(
        "## Português\n", "## Português\n\n" + NOV_PT, 1,
    )
if "no longer freezes" not in novidades:
    novidades = novidades.replace(
        "## English\n", "## English\n\n" + NOV_EN, 1,
    )
gravar("NOVIDADES.md", novidades)

print("Pacote 270 aplicado.")
