#!/usr/bin/env python3
# INKVERSE pacote 160 - item 39 do PDF de sugestoes:
# baixar so carregando. Opcao em Mais -> Downloads de
# anime, desligada por padrao; ligada, a fila so baixa
# com o aparelho no carregador (estado novo "Aguardando
# o carregador", sem perder lugar nem parcial) e retoma
# sozinha ao plugar pela restricao de carregamento do
# WorkManager, mesmo com o app fechado. Wi-Fi, janela
# da madrugada (158) e limite de espaco (159) continuam
# valendo. Construido sobre o main com 11-159, sem
# desfazer nada. Idempotente e de estado parcial:
# confere tudo antes de escrever; ancora ausente ou
# repetida aborta sem escrever nada.
import pathlib
import sys

ROOT = pathlib.Path.cwd()

MOTOR = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeDownloads.kt"
)
TELA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeDownloadsScreen.kt"
)
DETALHES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "anime/AnimeDetailsScreen.kt"
)

EDITS = {
    MOTOR: [
        (
            "import android.content.Intent\n"
            "import android.content.SharedPreferences",
            "import android.content.Intent\n"
            "import android.content.IntentFilter\n"
            "import android.content.SharedPreferences",
        ),
        (
            "import android.os.Build\n"
            "import android.os.StatFs",
            "import android.os.BatteryManager\n"
            "import android.os.Build\n"
            "import android.os.StatFs",
        ),
        (
            """    // sozinho.
    AGUARDANDO_ESPACO,
    CONCLUIDO,""",
            """    // sozinho.
    AGUARDANDO_ESPACO,

    // INKVERSE pacote 160 (item 39 do PDF): baixar so
    // carregando ligado e aparelho fora do carregador;
    // a fila aguarda sem perder o lugar nem o parcial
    // e retoma sozinha ao plugar.
    AGUARDANDO_CARREGADOR,
    CONCLUIDO,""",
        ),
        (
            """                    EstadoDownloadAnime.AGUARDANDO_HORARIO,
                    EstadoDownloadAnime.AGUARDANDO_ESPACO,
                    -> return "Este episódio já está na fila de downloads.\"""",
            """                    EstadoDownloadAnime.AGUARDANDO_HORARIO,
                    EstadoDownloadAnime.AGUARDANDO_ESPACO,
                    EstadoDownloadAnime.AGUARDANDO_CARREGADOR,
                    -> return "Este episódio já está na fila de downloads.\"""",
        ),
        (
            """                EstadoDownloadAnime.AGUARDANDO_HORARIO,
                EstadoDownloadAnime.AGUARDANDO_ESPACO,
                -> atualizarLocked(app, id, salvar = true) {
                    it.copy(estado = EstadoDownloadAnime.PAUSADO)""",
            """                EstadoDownloadAnime.AGUARDANDO_HORARIO,
                EstadoDownloadAnime.AGUARDANDO_ESPACO,
                EstadoDownloadAnime.AGUARDANDO_CARREGADOR,
                -> atualizarLocked(app, id, salvar = true) {
                    it.copy(estado = EstadoDownloadAnime.PAUSADO)""",
        ),
        (
            """                EstadoDownloadAnime.AGUARDANDO_HORARIO,
                EstadoDownloadAnime.AGUARDANDO_ESPACO,
                -> atualizarLocked(app, id, salvar = true) {
                    it.copy(estado = estadoAoEnfileirar(app), erro = null)""",
            """                EstadoDownloadAnime.AGUARDANDO_HORARIO,
                EstadoDownloadAnime.AGUARDANDO_ESPACO,
                EstadoDownloadAnime.AGUARDANDO_CARREGADOR,
                -> atualizarLocked(app, id, salvar = true) {
                    it.copy(estado = estadoAoEnfileirar(app), erro = null)""",
        ),
        (
            """        return (
            !somenteWifi(context) ||
                emWifiOuCabo(context)
            ) &&
            !limiteEspacoAtingido(context)""",
            """        // INKVERSE pacote 160: com "baixar so
        // carregando" ligado e fora do carregador, o
        // automatico tambem nao resolve servidor nem
        // enfileira.
        return (
            !somenteWifi(context) ||
                emWifiOuCabo(context)
            ) &&
            !limiteEspacoAtingido(context) &&
            (
                !baixarSoCarregando(context) ||
                    carregando(context)
                )""",
        ),
        (
            "    // Chamado quando o episódio é marcado assistido: só apaga se a",
            """    // INKVERSE pacote 160 (item 39 do PDF): baixar so
    // carregando. Nasce desligado; ligado, a fila so
    // baixa com o aparelho no carregador e fora disso
    // aguarda sem perder o lugar nem o parcial. A
    // restricao de carregamento do WorkManager acorda
    // a fila sozinha ao plugar, mesmo com o app
    // fechado, sem permissao nova.
    fun baixarSoCarregando(context: Context): Boolean {
        return prefs(context)
            .getBoolean("baixar_so_carregando", false)
    }

    fun definirBaixarSoCarregando(
        context: Context,
        valor: Boolean,
    ) {
        val app = context.applicationContext
        inicializar(app)
        prefs(app).edit()
            .putBoolean("baixar_so_carregando", valor)
            .apply()
        reaplicarCarregando(app)
    }

    // Plugado (tomada, USB ou sem fio) ou carregando/
    // cheio no carregador, lido do broadcast sticky da
    // bateria. Sem leitura, nao trava a fila: a
    // restricao do WorkManager continua valendo quando
    // a opcao esta ligada.
    fun carregando(context: Context): Boolean {
        return try {
            val bateria = context.applicationContext
                .registerReceiver(
                    null,
                    IntentFilter(Intent.ACTION_BATTERY_CHANGED),
                ) ?: return true
            val plugado = bateria.getIntExtra(
                BatteryManager.EXTRA_PLUGGED,
                0,
            )
            val status = bateria.getIntExtra(
                BatteryManager.EXTRA_STATUS,
                -1,
            )
            plugado != 0 ||
                status == BatteryManager.BATTERY_STATUS_CHARGING ||
                status == BatteryManager.BATTERY_STATUS_FULL
        } catch (e: Exception) {
            true
        }
    }

    // Ligou/desligou, plugou ou abriu a tela: recoloca
    // cada pendente no estado certo na hora, sem
    // perder fila nem parcial, e reagenda o worker.
    fun reaplicarCarregando(context: Context) {
        val app = context.applicationContext
        inicializar(app)
        val aguardar = baixarSoCarregando(app) &&
            !carregando(app)
        var interromperAtual = false
        synchronized(trava) {
            registros = registros.map { registro ->
                val item = registro.item
                val novoEstado = when {
                    aguardar &&
                        item.estado ==
                        EstadoDownloadAnime.NA_FILA ->
                        EstadoDownloadAnime.AGUARDANDO_CARREGADOR
                    aguardar &&
                        item.estado ==
                        EstadoDownloadAnime.BAIXANDO -> {
                        interromperAtual = item.id == idBaixando
                        EstadoDownloadAnime.AGUARDANDO_CARREGADOR
                    }
                    !aguardar &&
                        item.estado ==
                        EstadoDownloadAnime.AGUARDANDO_CARREGADOR ->
                        estadoAoEnfileirar(app)
                    else -> item.estado
                }
                if (novoEstado == item.estado) {
                    registro
                } else {
                    registro.copy(
                        item = item.copy(estado = novoEstado),
                    )
                }
            }
            publicarLocked()
            salvarLocked(app)
        }
        if (interromperAtual) chamadaAtual?.cancel()
        agendar(app)
    }

    // Chamado quando o episódio é marcado assistido: só apaga se a""",
        ),
        (
            """                    reaplicarLimiteEspaco(app)
                    if (limiteEspacoAtingido(app)) {
                        break
                    }
                    baixarUm(app, proximo)""",
            """                    reaplicarLimiteEspaco(app)
                    if (limiteEspacoAtingido(app)) {
                        break
                    }
                    // INKVERSE pacote 160: fora do
                    // carregador a fila aguarda; a
                    // restricao do WorkManager retoma
                    // sozinha ao plugar.
                    if (baixarSoCarregando(app) &&
                        !carregando(app)
                    ) {
                        synchronized(trava) {
                            registros = registros.map { registro ->
                                if (pendente(registro.item)) {
                                    registro.copy(
                                        item = registro.item.copy(
                                            estado =
                                            EstadoDownloadAnime
                                                .AGUARDANDO_CARREGADOR,
                                        ),
                                    )
                                } else {
                                    registro
                                }
                            }
                            publicarLocked()
                            salvarLocked(app)
                        }
                        break
                    }
                    baixarUm(app, proximo)""",
        ),
        (
            """                    EstadoDownloadAnime.AGUARDANDO_HORARIO &&
                    it.item.estado !=
                    EstadoDownloadAnime.AGUARDANDO_ESPACO
            }""",
            """                    EstadoDownloadAnime.AGUARDANDO_HORARIO &&
                    it.item.estado !=
                    EstadoDownloadAnime.AGUARDANDO_ESPACO &&
                    it.item.estado !=
                    EstadoDownloadAnime.AGUARDANDO_CARREGADOR
            }""",
        ),
        (
            """        if (limiteEspacoAtingido(context)) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(
                        estado =
                        EstadoDownloadAnime.AGUARDANDO_ESPACO,
                    )
                }
            }
            throw ParadaDownloadException()
        }
    }""",
            """        if (limiteEspacoAtingido(context)) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(
                        estado =
                        EstadoDownloadAnime.AGUARDANDO_ESPACO,
                    )
                }
            }
            throw ParadaDownloadException()
        }
        // INKVERSE pacote 160: saiu do carregador no
        // meio do download; aguarda plugar de novo sem
        // perder o parcial.
        if (baixarSoCarregando(context) &&
            !carregando(context)
        ) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(
                        estado =
                        EstadoDownloadAnime.AGUARDANDO_CARREGADOR,
                    )
                }
            }
            throw ParadaDownloadException()
        }
    }""",
        ),
        (
            """            )
            .build()
        val pedido = OneTimeWorkRequestBuilder<AnimeDownloadWorker>()""",
            """            )
            // INKVERSE pacote 160: com a opcao ligada, o
            // WorkManager so roda carregando e retoma
            // sozinho ao plugar, mesmo com o app fechado.
            .setRequiresCharging(baixarSoCarregando(app))
            .build()
        val pedido = OneTimeWorkRequestBuilder<AnimeDownloadWorker>()""",
        ),
        (
            """            !dentroDaJanela(context) ->
                EstadoDownloadAnime.AGUARDANDO_HORARIO
            somenteWifi(context) && !emWifiOuCabo(context) ->""",
            """            !dentroDaJanela(context) ->
                EstadoDownloadAnime.AGUARDANDO_HORARIO
            baixarSoCarregando(context) &&
                !carregando(context) ->
                EstadoDownloadAnime.AGUARDANDO_CARREGADOR
            somenteWifi(context) && !emWifiOuCabo(context) ->""",
        ),
        (
            """            item.estado == EstadoDownloadAnime.AGUARDANDO_HORARIO ||
            item.estado == EstadoDownloadAnime.AGUARDANDO_ESPACO
    }""",
            """            item.estado == EstadoDownloadAnime.AGUARDANDO_HORARIO ||
            item.estado == EstadoDownloadAnime.AGUARDANDO_ESPACO ||
            item.estado == EstadoDownloadAnime.AGUARDANDO_CARREGADOR
    }""",
        ),
    ],
    TELA: [
        (
            "    var limiteEspacoGb by remember { mutableIntStateOf(0) }",
            "    var limiteEspacoGb by remember { mutableIntStateOf(0) }\n"
            "    var baixarSoCarregando by remember {\n"
            "        mutableStateOf(false)\n"
            "    }",
        ),
        (
            """        limiteEspacoGb = runCatching {
            AnimeDownloads.limiteEspacoGb(context)
        }.getOrDefault(0)""",
            """        limiteEspacoGb = runCatching {
            AnimeDownloads.limiteEspacoGb(context)
        }.getOrDefault(0)
        baixarSoCarregando = runCatching {
            AnimeDownloads.baixarSoCarregando(context)
        }.getOrDefault(false)""",
        ),
        (
            """        runCatching {
            withContext(Dispatchers.IO) {
                AnimeDownloads.reaplicarLimiteEspaco(context)
            }
        }""",
            """        runCatching {
            withContext(Dispatchers.IO) {
                AnimeDownloads.reaplicarLimiteEspaco(context)
            }
        }
        // INKVERSE pacote 160: abrir a tela recoloca a
        // fila no estado certo do carregador.
        runCatching {
            AnimeDownloads.reaplicarCarregando(context)
        }""",
        ),
        (
            """            // INKVERSE pacote 80: apagar de uma vez os""",
            """            // INKVERSE pacote 160 (item 39 do PDF):
            // baixar so carregando, desligado por
            // padrao; fora do carregador a fila fica
            // "Aguardando o carregador" e retoma
            // sozinha ao plugar.
            LinhaOpcaoDownload(
                titulo = stringResource(
                    MR.strings.ink_baixar_so_carregando,
                ),
                subtitulo = stringResource(
                    MR.strings.ink_a_fila_so_baixa_carregando,
                ),
                marcado = baixarSoCarregando,
                onMudar = { valor ->
                    baixarSoCarregando = valor
                    AnimeDownloads.definirBaixarSoCarregando(
                        context,
                        valor,
                    )
                },
            )
            // INKVERSE pacote 80: apagar de uma vez os""",
        ),
        (
            """                    EstadoDownloadAnime.AGUARDANDO_HORARIO,
                    EstadoDownloadAnime.AGUARDANDO_ESPACO,
                    -> {""",
            """                    EstadoDownloadAnime.AGUARDANDO_HORARIO,
                    EstadoDownloadAnime.AGUARDANDO_ESPACO,
                    EstadoDownloadAnime.AGUARDANDO_CARREGADOR,
                    -> {""",
        ),
        (
            """        EstadoDownloadAnime.AGUARDANDO_ESPACO to "Aguardando espaço",""",
            """        EstadoDownloadAnime.AGUARDANDO_ESPACO to "Aguardando espaço",
        EstadoDownloadAnime.AGUARDANDO_CARREGADOR to
            "Aguardando o carregador",""",
        ),
        (
            """        EstadoDownloadAnime.AGUARDANDO_ESPACO -> "Aguardando espaço\"""",
            """        EstadoDownloadAnime.AGUARDANDO_ESPACO -> "Aguardando espaço"
        EstadoDownloadAnime.AGUARDANDO_CARREGADOR ->
            "Aguardando o carregador\"""",
        ),
    ],
    DETALHES: [
        (
            """        EstadoDownloadAnime.AGUARDANDO_ESPACO -> "Aguardando espaço\"""",
            """        EstadoDownloadAnime.AGUARDANDO_ESPACO -> "Aguardando espaço"
        EstadoDownloadAnime.AGUARDANDO_CARREGADOR ->
            "Aguardando o carregador\"""",
        ),
        (
            """            EstadoDownloadAnime.AGUARDANDO_ESPACO -> Icon(
                imageVector = MaterialSymbols.Rounded.Schedule,
                contentDescription = "Aguardando espaço pra baixar",
                tint = MaterialTheme.colorScheme.tertiary,
            )""",
            """            EstadoDownloadAnime.AGUARDANDO_ESPACO -> Icon(
                imageVector = MaterialSymbols.Rounded.Schedule,
                contentDescription = "Aguardando espaço pra baixar",
                tint = MaterialTheme.colorScheme.tertiary,
            )
            EstadoDownloadAnime.AGUARDANDO_CARREGADOR -> Icon(
                imageVector = MaterialSymbols.Rounded.Schedule,
                contentDescription = "Aguardando o carregador pra baixar",
                tint = MaterialTheme.colorScheme.tertiary,
            )""",
        ),
    ],
}

STRINGS = {
    "i18n/src/commonMain/moko-resources/base/strings.xml": [
        '    <string name="ink_baixar_so_carregando">'
        "Download only while charging</string>",
        '    <string name="ink_a_fila_so_baixa_carregando">'
        "The queue only downloads while the device is "
        "charging. Unplugged, downloads wait without "
        "losing their place and resume on their own "
        "when plugged in</string>",
    ],
    "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml": [
        '    <string name="ink_baixar_so_carregando">'
        "Baixar só carregando</string>",
        '    <string name="ink_a_fila_so_baixa_carregando">'
        "A fila só baixa com o aparelho no carregador. "
        "Fora dele, os downloads aguardam sem perder o "
        "lugar e retomam sozinhos ao plugar</string>",
    ],
    "i18n/src/commonMain/moko-resources/pt/strings.xml": [
        '    <string name="ink_baixar_so_carregando">'
        "Baixar só carregando</string>",
        '    <string name="ink_a_fila_so_baixa_carregando">'
        "A fila só baixa com o aparelho no carregador. "
        "Fora dele, os downloads aguardam sem perder o "
        "lugar e retomam sozinhos ao plugar</string>",
    ],
}

CHANGELOG_SECTION = """
## INKVERSE pacote 160 — baixar só carregando (item 39 do PDF)

- Nova opção "Baixar só carregando" em Mais -> Downloads de anime, desligada por padrão. Ligada, a fila só baixa com o aparelho no carregador: fora dele os episódios ficam "Aguardando o carregador" sem perder o lugar nem o parcial, o download em andamento pausa ao desplugar e continua de onde parou ao plugar, e a retomada acontece sozinha mesmo com o app fechado. O "baixar só no Wi-Fi", a janela da madrugada, o limite de espaço e os demais limites continuam valendo.
"""


def abortar(mensagem):
    print("ABORTADO sem escrever nada: " + mensagem)
    sys.exit(1)


def ler(relativo):
    caminho = ROOT / relativo
    if not caminho.exists():
        abortar("arquivo nao encontrado: " + relativo)
    return caminho.read_text(encoding="utf-8")


def main():
    changelog = ler("CHANGELOG.md")
    if "INKVERSE pacote 159" not in changelog:
        abortar("pacote 159 ainda nao aplicado")
    planejados = {}
    for relativo, edicoes in EDITS.items():
        texto = ler(relativo)
        for antigo, novo in edicoes:
            if novo in texto:
                continue
            if texto.count(antigo) != 1:
                abortar(
                    "ancora ausente ou repetida em "
                    + relativo
                    + ": "
                    + antigo[:80].replace("\n", " / "),
                )
            texto = texto.replace(antigo, novo, 1)
        planejados[relativo] = texto
    for relativo, linhas in STRINGS.items():
        texto = ler(relativo)
        if "ink_baixar_so_carregando" not in texto:
            marcador = 'name="ink_limite_espaco_atingido_aviso"'
            posicao = texto.find(marcador)
            if posicao < 0:
                abortar("ancora de strings ausente em " + relativo)
            fim_linha = texto.find("\n", posicao)
            if fim_linha < 0:
                abortar("linha de strings sem fim em " + relativo)
            texto = (
                texto[: fim_linha + 1]
                + "\n".join(linhas)
                + "\n"
                + texto[fim_linha + 1 :]
            )
        planejados[relativo] = texto
    if "INKVERSE pacote 160" not in changelog:
        if not changelog.endswith("\n"):
            changelog += "\n"
        changelog += CHANGELOG_SECTION
    planejados["CHANGELOG.md"] = changelog
    for relativo, texto in planejados.items():
        (ROOT / relativo).write_text(texto, encoding="utf-8")
        print("aplicado: " + relativo)
    print("Pacote 160 aplicado (baixar so carregando).")


if __name__ == "__main__":
    main()
