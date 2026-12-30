# Pacote 158 - item 37 do PDF de sugestoes: agendar
# downloads de anime pra madrugada.
#
# Sobre o main com 11-157, sem desfazer nada. Opcao nova
# "Agendar downloads pra madrugada" em Mais -> Downloads
# de anime, DESLIGADA por padrao, com janela configuravel
# (comeca/termina, padrao 2h-7h, toque pra mudar a hora).
# Ligada, a fila que ja existe (pacotes 29-30, 157) so
# baixa dentro da janela: fora dela os itens ficam
# "Aguardando horario", o worker acorda com atraso ate a
# janela abrir (WorkManager, sobrevive a fechar o app) e
# download em andamento pausa no fim da janela retomando
# de onde parou (Range/segmentos). Wi-Fi, limite de
# velocidade e demais limites continuam valendo; fila
# nao se perde nem duplica. Textos novos como recurso de
# idioma (pacote 75). Nao altera .github/workflows/.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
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

STRINGS_EN = (
    '    <string name="ink_agendar_downloads_madrugada">'
    "Schedule downloads for the early hours</string>\n"
    '    <string name="ink_a_fila_so_baixa_dentro">'
    "The queue only downloads inside the time window "
    "below. Outside it, downloads wait without losing "
    "their place</string>\n"
    '    <string name="ink_janela_comeca">'
    "Window starts at</string>\n"
    '    <string name="ink_janela_termina">'
    "Window ends at</string>\n"
    '    <string name="ink_toque_pra_mudar_hora">'
    "Tap to change the hour</string>\n"
)

STRINGS_PT = (
    '    <string name="ink_agendar_downloads_madrugada">'
    "Agendar downloads pra madrugada</string>\n"
    '    <string name="ink_a_fila_so_baixa_dentro">'
    "A fila só baixa dentro da janela de horário "
    "abaixo. Fora dela, os downloads aguardam sem "
    "perder o lugar</string>\n"
    '    <string name="ink_janela_comeca">'
    "A janela começa às</string>\n"
    '    <string name="ink_janela_termina">'
    "A janela termina às</string>\n"
    '    <string name="ink_toque_pra_mudar_hora">'
    "Toque pra mudar a hora</string>\n"
)

EDICOES = [
    # ---- Motor: estado novo ----
    (
        MOTOR,
        """enum class EstadoDownloadAnime {
    NA_FILA,
    BAIXANDO,
    PAUSADO,
    AGUARDANDO_WIFI,
    CONCLUIDO,
    ERRO,
}
""",
        """enum class EstadoDownloadAnime {
    NA_FILA,
    BAIXANDO,
    PAUSADO,
    AGUARDANDO_WIFI,

    // INKVERSE pacote 158 (item 37 do PDF): fora da
    // janela de madrugada configurada; a fila espera
    // sem perder o lugar nem o parcial ja baixado.
    AGUARDANDO_HORARIO,
    CONCLUIDO,
    ERRO,
}
""",
    ),
    # Import do Calendar pra janela.
    (
        MOTOR,
        "import java.util.UUID\n",
        "import java.util.Calendar\nimport java.util.UUID\n",
    ),
    # Reabrir o app: quem estava baixando volta pro estado
    # certo (fila, Wi-Fi ou horario), nao sempre pra fila.
    (
        MOTOR,
        """                        if (registro.item.estado == EstadoDownloadAnime.BAIXANDO) {
                            registro.copy(
                                item = registro.item.copy(
                                    estado = EstadoDownloadAnime.NA_FILA,
                                ),
                            )
""",
        """                        if (registro.item.estado == EstadoDownloadAnime.BAIXANDO) {
                            registro.copy(
                                item = registro.item.copy(
                                    estado = estadoAoEnfileirar(app),
                                ),
                            )
""",
    ),
    # Duplicado aguardando horario ja esta na fila.
    (
        MOTOR,
        """                    EstadoDownloadAnime.NA_FILA,
                    EstadoDownloadAnime.BAIXANDO,
                    EstadoDownloadAnime.AGUARDANDO_WIFI,
                    -> return "Este episódio já está na fila de downloads."
""",
        """                    EstadoDownloadAnime.NA_FILA,
                    EstadoDownloadAnime.BAIXANDO,
                    EstadoDownloadAnime.AGUARDANDO_WIFI,
                    EstadoDownloadAnime.AGUARDANDO_HORARIO,
                    -> return "Este episódio já está na fila de downloads."
""",
    ),
    # Pausar/retomar tambem no aguardando horario.
    (
        MOTOR,
        """            when (registro.item.estado) {
                EstadoDownloadAnime.BAIXANDO,
                EstadoDownloadAnime.NA_FILA,
                EstadoDownloadAnime.AGUARDANDO_WIFI,
                -> atualizarLocked(app, id, salvar = true) {
""",
        """            when (registro.item.estado) {
                EstadoDownloadAnime.BAIXANDO,
                EstadoDownloadAnime.NA_FILA,
                EstadoDownloadAnime.AGUARDANDO_WIFI,
                EstadoDownloadAnime.AGUARDANDO_HORARIO,
                -> atualizarLocked(app, id, salvar = true) {
""",
    ),
    (
        MOTOR,
        """            when (registro.item.estado) {
                EstadoDownloadAnime.PAUSADO,
                EstadoDownloadAnime.ERRO,
                EstadoDownloadAnime.AGUARDANDO_WIFI,
                -> atualizarLocked(app, id, salvar = true) {
""",
        """            when (registro.item.estado) {
                EstadoDownloadAnime.PAUSADO,
                EstadoDownloadAnime.ERRO,
                EstadoDownloadAnime.AGUARDANDO_WIFI,
                EstadoDownloadAnime.AGUARDANDO_HORARIO,
                -> atualizarLocked(app, id, salvar = true) {
""",
    ),
    # Preferencias e janela, junto das outras opcoes.
    (
        MOTOR,
        """    fun podeBaixarAutomaticoAgora(context: Context): Boolean {
        return !somenteWifi(context) || emWifiOuCabo(context)
    }
""",
        """    fun podeBaixarAutomaticoAgora(context: Context): Boolean {
        return !somenteWifi(context) || emWifiOuCabo(context)
    }

    // INKVERSE pacote 158 (item 37 do PDF): agendar
    // downloads pra madrugada. Nasce desligado; ligado,
    // a fila so baixa dentro da janela configurada
    // (padrao 2h-7h, janela que cruza a meia-noite vale
    // igual) e fora dela aguarda sem perder o lugar.
    fun agendarMadrugada(context: Context): Boolean {
        return prefs(context)
            .getBoolean("agendar_madrugada", false)
    }

    fun janelaInicioHora(context: Context): Int {
        return prefs(context)
            .getInt("janela_inicio_hora", 2).coerceIn(0, 23)
    }

    fun janelaFimHora(context: Context): Int {
        return prefs(context)
            .getInt("janela_fim_hora", 7).coerceIn(0, 23)
    }

    fun definirAgendarMadrugada(
        context: Context,
        valor: Boolean,
    ) {
        val app = context.applicationContext
        inicializar(app)
        prefs(app).edit()
            .putBoolean("agendar_madrugada", valor)
            .apply()
        reaplicarJanela(app)
    }

    fun definirJanelaMadrugada(
        context: Context,
        inicioHora: Int,
        fimHora: Int,
    ) {
        val app = context.applicationContext
        inicializar(app)
        prefs(app).edit()
            .putInt("janela_inicio_hora", inicioHora.coerceIn(0, 23))
            .putInt("janela_fim_hora", fimHora.coerceIn(0, 23))
            .apply()
        reaplicarJanela(app)
    }

    // Dentro da janela (ou agendamento desligado): pode
    // baixar. Inicio igual ao fim = janela o dia todo.
    fun dentroDaJanela(context: Context): Boolean {
        if (!agendarMadrugada(context)) return true
        val inicio = janelaInicioHora(context)
        val fim = janelaFimHora(context)
        if (inicio == fim) return true
        val hora = Calendar.getInstance()
            .get(Calendar.HOUR_OF_DAY)
        return if (inicio < fim) {
            hora in inicio until fim
        } else {
            hora >= inicio || hora < fim
        }
    }

    // Minutos ate a janela abrir de novo; 0 se ja esta
    // dentro dela ou o agendamento esta desligado.
    private fun minutosAteJanela(context: Context): Long {
        if (dentroDaJanela(context)) return 0L
        val agora = Calendar.getInstance()
        val minutosAgora = agora.get(Calendar.HOUR_OF_DAY) * 60 +
            agora.get(Calendar.MINUTE)
        val minutosInicio = janelaInicioHora(context) * 60
        val diferenca = (minutosInicio - minutosAgora + 1440) % 1440
        return if (diferenca == 0) 1440L else diferenca.toLong()
    }

    // Ligou/desligou ou mudou a janela: recoloca cada
    // item pendente no estado certo na hora, sem perder
    // fila nem parcial, e reagenda o worker.
    private fun reaplicarJanela(context: Context) {
        val app = context.applicationContext
        val dentro = dentroDaJanela(app)
        var interromperAtual = false
        synchronized(trava) {
            registros = registros.map { registro ->
                val item = registro.item
                val novoEstado = when {
                    !dentro &&
                        item.estado == EstadoDownloadAnime.NA_FILA ->
                        EstadoDownloadAnime.AGUARDANDO_HORARIO
                    !dentro &&
                        item.estado == EstadoDownloadAnime.BAIXANDO -> {
                        interromperAtual = item.id == idBaixando
                        EstadoDownloadAnime.AGUARDANDO_HORARIO
                    }
                    dentro &&
                        item.estado ==
                        EstadoDownloadAnime.AGUARDANDO_HORARIO ->
                        estadoAoEnfileirar(app)
                    else -> item.estado
                }
                if (novoEstado == item.estado) {
                    registro
                } else {
                    registro.copy(item = item.copy(estado = novoEstado))
                }
            }
            publicarLocked()
            salvarLocked(app)
        }
        if (interromperAtual) chamadaAtual?.cancel()
        agendar(app)
    }
""",
    ),
    # Worker: fora da janela, marca aguardando e para;
    # o reagendamento com atraso acorda na abertura.
    (
        MOTOR,
        """                    if (somenteWifi(app) && !emWifiOuCabo(app)) {
""",
        """                    if (!dentroDaJanela(app)) {
                        synchronized(trava) {
                            registros = registros.map { registro ->
                                if (pendente(registro.item)) {
                                    registro.copy(
                                        item = registro.item.copy(
                                            estado =
                                            EstadoDownloadAnime
                                                .AGUARDANDO_HORARIO,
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
                    if (somenteWifi(app) && !emWifiOuCabo(app)) {
""",
    ),
    (
        MOTOR,
        """            val baixandoOuNaFila = restantes.any {
                it.item.estado != EstadoDownloadAnime.AGUARDANDO_WIFI
            }
""",
        """            val baixandoOuNaFila = restantes.any {
                it.item.estado != EstadoDownloadAnime.AGUARDANDO_WIFI &&
                    it.item.estado !=
                    EstadoDownloadAnime.AGUARDANDO_HORARIO
            }
""",
    ),
    # Fim da janela no meio do download: pausa no estado
    # certo e retoma de onde parou na proxima janela.
    (
        MOTOR,
        """        if (somenteWifi(context) && !emWifiOuCabo(context)) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(estado = EstadoDownloadAnime.AGUARDANDO_WIFI)
                }
            }
            throw ParadaDownloadException()
        }
    }
""",
        """        if (somenteWifi(context) && !emWifiOuCabo(context)) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(estado = EstadoDownloadAnime.AGUARDANDO_WIFI)
                }
            }
            throw ParadaDownloadException()
        }
        // INKVERSE pacote 158: janela fechou no meio do
        // download; aguarda a proxima sem perder o parcial.
        if (!dentroDaJanela(context)) {
            synchronized(trava) {
                atualizarLocked(context, id, salvar = true) {
                    it.copy(
                        estado =
                        EstadoDownloadAnime.AGUARDANDO_HORARIO,
                    )
                }
            }
            throw ParadaDownloadException()
        }
    }
""",
    ),
    # Agendamento com atraso ate a janela abrir: o
    # WorkManager guarda isso mesmo com o app fechado.
    (
        MOTOR,
        """        val pedido = OneTimeWorkRequestBuilder<AnimeDownloadWorker>()
            .setConstraints(restricoes)
            .addTag(NOME_TRABALHO)
            .build()
""",
        """        val pedido = OneTimeWorkRequestBuilder<AnimeDownloadWorker>()
            .setConstraints(restricoes)
            .setInitialDelay(
                minutosAteJanela(app),
                TimeUnit.MINUTES,
            )
            .addTag(NOME_TRABALHO)
            .build()
""",
    ),
    # Estado inicial e pendente respeitando a janela.
    (
        MOTOR,
        """    private fun estadoAoEnfileirar(context: Context): EstadoDownloadAnime {
        return if (somenteWifi(context) && !emWifiOuCabo(context)) {
            EstadoDownloadAnime.AGUARDANDO_WIFI
        } else {
            EstadoDownloadAnime.NA_FILA
        }
    }

    private fun pendente(item: DownloadAnimeItem): Boolean {
        return item.estado == EstadoDownloadAnime.NA_FILA ||
            item.estado == EstadoDownloadAnime.BAIXANDO ||
            item.estado == EstadoDownloadAnime.AGUARDANDO_WIFI
    }
""",
        """    private fun estadoAoEnfileirar(context: Context): EstadoDownloadAnime {
        return when {
            !dentroDaJanela(context) ->
                EstadoDownloadAnime.AGUARDANDO_HORARIO
            somenteWifi(context) && !emWifiOuCabo(context) ->
                EstadoDownloadAnime.AGUARDANDO_WIFI
            else -> EstadoDownloadAnime.NA_FILA
        }
    }

    private fun pendente(item: DownloadAnimeItem): Boolean {
        return item.estado == EstadoDownloadAnime.NA_FILA ||
            item.estado == EstadoDownloadAnime.BAIXANDO ||
            item.estado == EstadoDownloadAnime.AGUARDANDO_WIFI ||
            item.estado == EstadoDownloadAnime.AGUARDANDO_HORARIO
    }
""",
    ),
    # ---- Tela de Downloads: estado e opcoes ----
    (
        TELA,
        "    var baixarProximos3 by remember { mutableStateOf(false) }\n",
        "    var baixarProximos3 by remember { mutableStateOf(false) }\n"
        "    var agendarMadrugada by remember "
        "{ mutableStateOf(false) }\n"
        "    var janelaInicio by remember { mutableIntStateOf(2) }\n"
        "    var janelaFim by remember { mutableIntStateOf(7) }\n",
    ),
    (
        TELA,
        """        baixarProximos3 = runCatching {
            AnimeDownloads.baixarProximos3Automatico(context)
        }.getOrDefault(false)
""",
        """        baixarProximos3 = runCatching {
            AnimeDownloads.baixarProximos3Automatico(context)
        }.getOrDefault(false)
        agendarMadrugada = runCatching {
            AnimeDownloads.agendarMadrugada(context)
        }.getOrDefault(false)
        janelaInicio = runCatching {
            AnimeDownloads.janelaInicioHora(context)
        }.getOrDefault(2)
        janelaFim = runCatching {
            AnimeDownloads.janelaFimHora(context)
        }.getOrDefault(7)
""",
    ),
    (
        TELA,
        "            // INKVERSE pacote 80: apagar de uma vez os\n",
        """            LinhaOpcaoDownload(
                titulo = stringResource(
                    MR.strings.ink_agendar_downloads_madrugada,
                ),
                subtitulo = stringResource(
                    MR.strings.ink_a_fila_so_baixa_dentro,
                ),
                marcado = agendarMadrugada,
                onMudar = { valor ->
                    agendarMadrugada = valor
                    AnimeDownloads.definirAgendarMadrugada(
                        context,
                        valor,
                    )
                },
            )
            if (agendarMadrugada) {
                LinhaHoraJanela(
                    titulo = stringResource(
                        MR.strings.ink_janela_comeca,
                    ),
                    hora = janelaInicio,
                    onMudar = { hora ->
                        janelaInicio = hora
                        AnimeDownloads.definirJanelaMadrugada(
                            context,
                            hora,
                            janelaFim,
                        )
                    },
                )
                LinhaHoraJanela(
                    titulo = stringResource(
                        MR.strings.ink_janela_termina,
                    ),
                    hora = janelaFim,
                    onMudar = { hora ->
                        janelaFim = hora
                        AnimeDownloads.definirJanelaMadrugada(
                            context,
                            janelaInicio,
                            hora,
                        )
                    },
                )
            }
            // INKVERSE pacote 80: apagar de uma vez os
""",
    ),
    # Linha de hora da janela, no padrao das opcoes.
    (
        TELA,
        """@Composable
private fun LinhaDownloadAnime(
""",
        """// INKVERSE pacote 158 (item 37 do PDF): hora da
// janela de madrugada; tocar avanca uma hora, igual a
// linha do limite de velocidade.
@Composable
private fun LinhaHoraJanela(
    titulo: String,
    hora: Int,
    onMudar: (Int) -> Unit,
) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onMudar((hora + 1) % 24) }
            .padding(vertical = 4.dp),
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text(
                text = titulo + " " +
                    hora.toString().padStart(2, '0') + ":00",
                style = MaterialTheme.typography.bodyLarge,
            )
            Text(
                text = stringResource(
                    MR.strings.ink_toque_pra_mudar_hora,
                ),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }
}

@Composable
private fun LinhaDownloadAnime(
""",
    ),
    # Acoes, grupo e rotulo do estado novo na tela.
    (
        TELA,
        """                    EstadoDownloadAnime.BAIXANDO,
                    EstadoDownloadAnime.NA_FILA,
                    EstadoDownloadAnime.AGUARDANDO_WIFI,
                    -> {
""",
        """                    EstadoDownloadAnime.BAIXANDO,
                    EstadoDownloadAnime.NA_FILA,
                    EstadoDownloadAnime.AGUARDANDO_WIFI,
                    EstadoDownloadAnime.AGUARDANDO_HORARIO,
                    -> {
""",
    ),
    (
        TELA,
        '        EstadoDownloadAnime.AGUARDANDO_WIFI to "Aguardando Wi-Fi",\n',
        '        EstadoDownloadAnime.AGUARDANDO_WIFI to "Aguardando Wi-Fi",\n'
        "        EstadoDownloadAnime.AGUARDANDO_HORARIO to "
        '"Aguardando o horário",\n',
    ),
    (
        TELA,
        '        EstadoDownloadAnime.AGUARDANDO_WIFI -> "Aguardando Wi-Fi"\n',
        '        EstadoDownloadAnime.AGUARDANDO_WIFI -> "Aguardando Wi-Fi"\n'
        '        EstadoDownloadAnime.AGUARDANDO_HORARIO -> '
        '"Aguardando o horário"\n',
    ),
    # ---- Detalhes: rotulo e icone do estado novo ----
    (
        DETALHES,
        '        EstadoDownloadAnime.AGUARDANDO_WIFI -> "Aguardando Wi-Fi"\n',
        '        EstadoDownloadAnime.AGUARDANDO_WIFI -> "Aguardando Wi-Fi"\n'
        "        EstadoDownloadAnime.AGUARDANDO_HORARIO -> "
        '"Aguardando o horário"\n',
    ),
    (
        DETALHES,
        """            EstadoDownloadAnime.CONCLUIDO -> Icon(
                imageVector = MaterialSymbols.RoundedFilled.CheckCircle,
""",
        """            EstadoDownloadAnime.AGUARDANDO_HORARIO -> Icon(
                imageVector = MaterialSymbols.Rounded.Schedule,
                contentDescription = "Aguardando o horário pra baixar",
                tint = MaterialTheme.colorScheme.tertiary,
            )
            EstadoDownloadAnime.CONCLUIDO -> Icon(
                imageVector = MaterialSymbols.RoundedFilled.CheckCircle,
""",
    ),
    # Textos como recurso de idioma (pacote 75).
    (
        "i18n/src/commonMain/moko-resources/base/strings.xml",
        '    <string name="ink_baixar_proximos_3_automatico">'
        "Automatically download the next 3 episodes</string>\n",
        STRINGS_EN
        + '    <string name="ink_baixar_proximos_3_automatico">'
        "Automatically download the next 3 episodes</string>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt-rBR/strings.xml",
        '    <string name="ink_baixar_proximos_3_automatico">'
        "Baixar automaticamente os próximos 3 episódios"
        "</string>\n",
        STRINGS_PT
        + '    <string name="ink_baixar_proximos_3_automatico">'
        "Baixar automaticamente os próximos 3 episódios"
        "</string>\n",
    ),
    (
        "i18n/src/commonMain/moko-resources/pt/strings.xml",
        '    <string name="ink_baixar_proximos_3_automatico">'
        "Baixar automaticamente os próximos 3 episódios"
        "</string>\n",
        STRINGS_PT
        + '    <string name="ink_baixar_proximos_3_automatico">'
        "Baixar automaticamente os próximos 3 episódios"
        "</string>\n",
    ),
]

CHANGELOG = """
## INKVERSE pacote 158 — agendar downloads pra madrugada (item 37 do PDF)

- Nova opção "Agendar downloads pra madrugada" em Mais -> Downloads de anime, desligada por padrão, com janela de horário configurável (padrão das 2h às 7h, toque pra mudar a hora de começo e de fim). Ligada, a fila só baixa dentro da janela: fora dela os episódios ficam "Aguardando o horário" sem perder o lugar, o download em andamento pausa quando a janela fecha e continua de onde parou na próxima, e o agendamento acorda sozinho mesmo com o app fechado. O "baixar só no Wi-Fi", o limite de velocidade e os demais limites continuam valendo.
"""


def main() -> int:
    # Confere tudo antes de escrever: ancora faltando ou
    # repetida e pacote anterior faltando abortam sem
    # tocar em nada.
    changelog = RAIZ / "CHANGELOG.md"
    if not changelog.exists():
        print("ERRO: CHANGELOG.md nao encontrado")
        return 1
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "pacote 158" not in texto_changelog and (
        "pacote 157" not in texto_changelog
    ):
        print(
            "ERRO: pacote 157 ainda nao aplicado; "
            "suba o 158 depois dele"
        )
        return 1

    finais = {}
    por_arquivo = {}
    for caminho, antigo, novo_texto in EDICOES:
        por_arquivo.setdefault(caminho, []).append(
            (antigo, novo_texto),
        )
    for caminho, lista in por_arquivo.items():
        arquivo = RAIZ / caminho
        if not arquivo.exists():
            print(f"ERRO: arquivo nao encontrado: {caminho}")
            return 1
        texto = arquivo.read_text(encoding="utf-8")
        mudou = False
        for antigo, novo_texto in lista:
            if novo_texto in texto:
                print(f"ja aplicado: {caminho}")
                continue
            if texto.count(antigo) != 1:
                print(
                    f"ERRO: ancora aparece "
                    f"{texto.count(antigo)}x em {caminho}: "
                    f"{antigo[:60]!r}"
                )
                return 1
            texto = texto.replace(antigo, novo_texto, 1)
            mudou = True
        if mudou:
            finais[arquivo] = texto

    if "pacote 158" in texto_changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        finais[changelog] = (
            texto_changelog.rstrip("\n") + "\n" + CHANGELOG
        )

    for arquivo, conteudo in finais.items():
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(conteudo, encoding="utf-8")
        print(f"aplicado: {arquivo.relative_to(RAIZ)}")

    print(
        "Pacote 158 pronto: agendar downloads pra "
        "madrugada (item 37 do PDF)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
